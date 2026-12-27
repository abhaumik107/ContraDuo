"""Independent Critic: judges each draft without taking instructions from the drafter."""
from pydantic import BaseModel
from agents import prompts
from agents.common import batched, bind, evidence, fan_out

class Critique(BaseModel):
    id: str
    approved: bool
    feedback: str
class Critiques(BaseModel):
    items: list[Critique]

def _data(c):
    return {"id": c["id"], "text": c["text"], "counter_clause": c["counter_clause"], "evidence": evidence(c),
            "writer_claims": {"explanation": c["explanation"], "problems": c["problems"]}}

def critic(s):
    bind(s["owner"], s["doc_id"])
    # a re-check after user edits judges only the edited clauses
    todo = [c for c in s["clauses"] if (c.get("recheck") if s.get("recheck") else not c.get("approved"))]
    asks = [prompts.critic(s["role"], s["stance"], [_data(c) for c in b]) for b in batched(todo)]
    got = {r.id: r for reply in fan_out(asks, Critiques) for r in reply.items}
    new = {c["id"]: c | {"recheck": False} | ({"approved": got[c["id"]].approved, "feedback": got[c["id"]].feedback}
           if c["id"] in got else {"approved": False, "feedback": "The critic did not return a verdict."}) for c in todo}
    return {"clauses": [new.get(c["id"], c) for c in s["clauses"]], "round": s["round"] + 1}
