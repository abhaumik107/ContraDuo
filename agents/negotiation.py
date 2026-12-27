"""Negotiation Agent: scores clauses and drafts counter-clauses."""
from typing import Literal
from pydantic import BaseModel, Field
from agents import prompts
from agents.common import batched, bind, evidence, fan_out
from llm_config import ask_json, forget

class Assessment(BaseModel):
    id: str
    score: int = Field(ge=1, le=10)
    explanation: str
    problems: list[str]
    counter_clause: str
    uncertainty: Literal["Low", "Medium", "High"]
    source_ids: list[str]
class Assessments(BaseModel):
    items: list[Assessment]

def _data(c):
    d = {"id": c["id"], "clause": c["text"], "evidence": evidence(c), "critic_feedback": c.get("feedback", "none")}
    if c.get("feedback") and c.get("counter_clause"):  # a revision: show the draft that was rejected
        d["previous_rejected_counter_clause"] = c["counter_clause"]
    return d

def negotiate(s):
    bind(s["owner"], s["doc_id"])
    todo = [c for c in s["clauses"] if not c.get("approved")]
    def prompt(batch):
        return prompts.negotiation(s["role"], s["stance"], [_data(c) for c in batch])
    batches = batched(todo)
    got = {a.id: a for r in fan_out([prompt(b) for b in batches], Assessments) for a in r.items}
    for c in todo:  # ask again, one at a time, for any clause the model skipped
        if c["id"] not in got:
            got |= {c["id"]: a for a in ask_json(prompt([c]) + "\n", Assessments).items if a.id == c["id"]}
    if missing := [c["id"] for c in todo if c["id"] not in got]:
        for c in todo:  # drop the incomplete replies, or a retry would read them again and fail the same way
            if c["id"] in missing:
                forget(prompt([c]) + "\n", Assessments)
        for b in batches:
            if any(c["id"] in missing for c in b):
                forget(prompt(b), Assessments)
        raise RuntimeError(f"Model skipped clauses {', '.join(missing)}. Retry the review.")
    new = {}
    for c in todo:
        tiers = {e["source_id"]: e["authority_tier"] for e in c["evidence"]}
        a = got[c["id"]].model_dump()
        a["level"] = "High" if a["score"] >= 7 else "Medium" if a["score"] >= 4 else "Low"
        cited = list(dict.fromkeys(a["source_ids"]))
        a["source_ids"] = [i for i in cited if i in tiers]  # only evidence retrieved for this clause
        if len(a["source_ids"]) < len(cited) or not tiers:
            a["uncertainty"] = "High"
        new[c["id"]] = c | a | {"tiers": {i: tiers[i] for i in a["source_ids"]}}
    return {"clauses": [new.get(c["id"], c) for c in s["clauses"]]}
