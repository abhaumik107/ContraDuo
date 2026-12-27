"""Measured timings and counters. Records are stored in graph state, so they survive reruns."""
import time
from contextlib import contextmanager
from contextvars import ContextVar

_log: ContextVar[list | None] = ContextVar("perf_log", default=None)

def record(kind, name, s=0.0, ok=True):
    log = _log.get()
    if log is not None:
        log.append({"kind": kind, "name": name, "s": s, "ok": ok})

@contextmanager
def span(kind, name):
    t, ok = time.perf_counter(), False
    try:
        yield
        ok = True
    finally:
        record(kind, name, time.perf_counter() - t, ok)

def timed(fn):
    """Wrap a LangGraph node and append its measurements to state['perf']."""
    def node(state):
        log = []
        token = _log.set(log)
        try:
            with span("node", fn.__name__):
                out = fn(state)
        finally:
            _log.reset(token)
        return out | {"perf": log}
    return node

def summary(log):
    nodes = {}       # seconds spent in each step
    providers = {}   # number of requests sent to each provider
    llm_calls = []
    retries = 0
    embedding = 0
    retrieval = 0
    for r in log:
        if r["kind"] == "node":
            nodes[r["name"]] = nodes.get(r["name"], 0) + r["s"]
        elif r["kind"] == "llm":
            llm_calls.append(r)
            providers[r["name"]] = providers.get(r["name"], 0) + 1
        elif r["kind"] == "retry":
            retries += 1
        elif r["kind"] == "embedding":
            embedding += r["s"]
        elif r["kind"] == "retrieval":
            retrieval += r["s"]

    average = 0
    if llm_calls:
        average = sum(r["s"] for r in llm_calls) / len(llm_calls)

    return {"nodes": nodes, "total": sum(nodes.values()), "providers": providers, "calls": len(llm_calls),
            "avg_llm": average,
            "failed": sum(not r["ok"] for r in llm_calls), "retries": retries,
            "embedding": embedding, "retrieval": retrieval}