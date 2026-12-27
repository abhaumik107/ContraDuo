"""The review workflow: extract, research, negotiate, critic, human review, export."""
import operator, os, sqlite3
from typing import Annotated, TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langgraph.checkpoint.sqlite import SqliteSaver
import performance
import retriever as store
from agents import prompts
from agents.common import bind, fan_out, retriever, review_slots
from agents.critic import critic
from agents.negotiation import negotiate
from llm_config import forget

class Clause(BaseModel):
    section: int = Field(description="id of the <section> tag, NOT the number printed in the contract")
    title: str
    category: str
    importance: int = Field(ge=1, le=10, description="how risky or consequential the clause is")
    obligations: list[str]
    ambiguities: list[str]
class Clauses(BaseModel):
    clauses: list[Clause] = Field(max_length=10)

class State(TypedDict, total=False):  # ids only: the PDF and its text are not copied into every checkpoint
    owner: str
    doc_id: str
    name: str
    role: str
    stance: str
    clauses: list[dict]
    round: int
    decisions: dict
    docx: str
    recheck: bool  # user-edited wording is going back to the critic
    perf: Annotated[list, operator.add]

WINDOW = int(os.environ.get("EXTRACT_WINDOW_CHARS", 12000))  # contract text per extraction request
MAX_CLAUSES = int(os.environ.get("MAX_CLAUSES", 15))
MAX_ROUNDS = 2                                               # first pass plus one revision

def windows(sections):
    """Group the sections into parts that are small enough for one request."""
    parts = []
    current = []
    size = 0
    for i, text in enumerate(sections):
        if current and size + len(text) > WINDOW:
            parts.append("\n".join(current))
            current = []
            size = 0
        current.append(f"<section id={i}>\n{text}\n</section>")
        size += len(text)
    parts.append("\n".join(current))
    return parts

def extract(s):
    sections = bind(s["owner"], s["doc_id"])
    if not sections:
        raise ValueError("Saved document not found. Upload it again.")
    asks = [prompts.extraction(s["role"], w) for w in windows(sections)]
    replies = fan_out(asks, Clauses)
    best = {}
    for c in (c for r in replies for c in r.clauses):
        if 0 <= c.section < len(sections) and (c.section not in best or c.importance > best[c.section].importance):
            best[c.section] = c
    if not best:
        for p in asks:  # an empty result must not be replayed from the cache on retry
            forget(p, Clauses)
        raise RuntimeError("No operative clauses were identified.")
    top = sorted(sorted(best.values(), key=lambda c: -c.importance)[:MAX_CLAUSES], key=lambda c: c.section)
    return {"clauses": [c.model_dump() | {"id": f"C{n}", "text": sections[c.section]} for n, c in enumerate(top, 1)], "round": 0}

def research(s):
    found = retriever().search_many([f"{c['category']} {c['title']} {c['text']}" for c in s["clauses"]])
    return {"clauses": [c | {"evidence": e} for c, e in zip(s["clauses"], found)]}

def _words(text):
    return " ".join(text.split())

def human(s):
    decisions = interrupt("review")
    edited = {c["id"] for c in s["clauses"] if decisions[c["id"]]["approve"]
              and _words(decisions[c["id"]]["text"]) != _words(c["counter_clause"])}
    if not edited:
        return {"decisions": decisions, "recheck": False}
    # approved wording that the user changed has not been reviewed: send it to the critic, then ask again
    clauses = [c | {"counter_clause": decisions[c["id"]]["text"], "approved": False, "recheck": True,
                    "edits": c.get("edits", 0) + 1} if c["id"] in edited else c for c in s["clauses"]]
    return {"clauses": clauses, "recheck": True}

def finalise(s):
    from docx_exporter import export
    clauses = [c | {"decision": s["decisions"][c["id"]]} for c in s["clauses"]]
    return {"clauses": clauses, "docx": export(s["name"], clauses, store.sections(s["owner"], s["doc_id"]))}

def after_critic(s):
    if s.get("recheck"):
        return "human"  # never let the drafter overwrite the user's wording
    return "negotiate" if s["round"] < MAX_ROUNDS and not all(c["approved"] for c in s["clauses"]) else "human"

def after_human(s):
    return "critic" if s.get("recheck") else "finalise"

def build_graph():
    g = StateGraph(State)
    for f in [extract, research, negotiate, critic, human, finalise]:
        g.add_node(f.__name__, f if f is human else performance.timed(f))
    g.add_edge(START, "extract")
    for a, b in [("extract", "research"), ("research", "negotiate"), ("negotiate", "critic"), ("finalise", END)]:
        g.add_edge(a, b)
    g.add_conditional_edges("critic", after_critic, ["negotiate", "human"])
    g.add_conditional_edges("human", after_human, ["critic", "finalise"])
    store.DATA.mkdir(parents=True, exist_ok=True)
    return g.compile(checkpointer=SqliteSaver(sqlite3.connect(store.DATA / "checkpoints.db", check_same_thread=False, timeout=30)))
