"""How clauses connect."""
import json, re
from typing import Literal
from pydantic import BaseModel, Field
from agents.common import bind
from agents.prompts import RULES
from llm_config import ask_json

# ---- Clause Constellation: how clauses connect ----
class Link(BaseModel):
    a: str
    b: str
    kind: Literal["depends", "conflicts"]
    reason: str
class Links(BaseModel):
    links: list[Link] = Field(max_length=30)

TOPICS = {"money at stake": r"liabilit|indemnif|penalt|damages", "payment": r"\bpay|invoice|\bfees?\b",
          "ending the deal": r"terminat|notice period", "ownership": r"intellectual property|ownership",
          "secrecy": r"confidential", "disputes": r"arbitrat|jurisdiction|dispute"}

def local_links(clauses):
    """Free links found without a model: explicit cross-references, then shared topics."""
    found = {}
    number = {m[1]: c["id"] for c in clauses if (m := re.match(r"\s*(\d{1,2})\.", c["text"]))}
    for c in clauses:
        for n in re.findall(r"\b(?:clause|section)s?\s+(\d{1,2})\b", c["text"], re.I):
            other = number.get(n)
            if other and other != c["id"]:
                found[frozenset((c["id"], other))] = {"a": c["id"], "b": other, "kind": "depends", "reason": f"Refers to clause {n}."}
    for topic, pattern in TOPICS.items():
        ids = [c["id"] for c in clauses if re.search(pattern, c["text"], re.I)]
        for a, b in zip(ids, ids[1:]):
            found.setdefault(frozenset((a, b)), {"a": a, "b": b, "kind": "topic", "reason": f"Both deal with {topic}."})
    return list(found.values())

def ai_links(owner, doc_id, clauses):
    """One model call, made only when asked. The reply is cached like every other structured reply."""
    bind(owner, doc_id)
    data = [{"id": c["id"], "title": c["title"], "text": c["text"][:800]} for c in clauses]
    reply = ask_json(RULES + "Find pairs of these clauses where one DEPENDS on another (it changes what the other means or "
                     "triggers it) or where they CONFLICT. Only report links you can justify from the wording, each with a "
                     "one sentence reason. Return none if there are none.\n" + json.dumps(data), Links)
    ids = {c["id"] for c in clauses}
    return [x.model_dump() for x in reply.links if x.a in ids and x.b in ids and x.a != x.b]
