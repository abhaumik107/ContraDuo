"""What every agent shares: user binding, retrieval, batching and concurrent model calls."""
import json, os, threading
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from functools import lru_cache
import retriever as store
from llm_config import ask_json, find_names, names_var
from retriever import Retriever

WORKERS = 3                                                  # concurrent LLM requests
BATCH = int(os.environ.get("CLAUSES_PER_CALL", 4))           # clauses assessed in one request
BATCH_CHARS = 12000                                          # keeps one request within small provider limits
review_slots = threading.BoundedSemaphore(int(os.environ.get("MAX_ACTIVE_REVIEWS", 3)))
retriever = lru_cache(1)(Retriever)

def bind(owner, doc_id):
    """Bind the reply cache to this user and tell Safe share which names this contract uses."""
    store.owner_var.set(owner)
    sections = store.sections(owner, doc_id)
    names_var.set(find_names("\n".join(sections)))
    return sections

def fan_out(prompts, schema):
    """Run independent prompts concurrently, in order. Finished replies are cached, so a retry skips them."""
    with ThreadPoolExecutor(WORKERS) as pool:
        jobs = [pool.submit(copy_context().run, ask_json, p, schema) for p in prompts]
    return [j.result() for j in jobs]

def batched(items):
    """Group clauses so that each request is not too big."""
    batches = []
    current = []
    size = 0
    for c in items:
        length = len(c["text"]) + len(json.dumps(c.get("evidence", []))) + len(c.get("counter_clause", ""))
        if current and (len(current) >= BATCH or size + length > BATCH_CHARS):
            batches.append(current)
            current = []
            size = 0
        current.append(c)
        size += length
    if current:
        batches.append(current)
    return batches

def evidence(c):
    keys = ("source_id", "authority_tier", "source_title", "standard_position", "red_flag_rules", "scope_and_limitations", "jurisdiction")
    return [{k: e[k] for k in keys if k in e} for e in c["evidence"]]
