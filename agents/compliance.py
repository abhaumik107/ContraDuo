"""Legal Compliance Agent: screens contract sections against the configured rules.

Rules come only from playbook_data.json (through the existing hybrid search) and, for required
provisions, from the checklist in analysis/checklist.py. It never changes or approves a contract.
"""
import os, re
from typing import Literal
from pydantic import BaseModel
from agents import prompts
from agents.common import batched, bind, evidence, fan_out, retriever
from analysis.checklist import check
from llm_config import ask_json

MAX_SECTIONS = int(os.environ.get("MAX_COMPLIANCE_SECTIONS", 60))
FULL_CHARS = 16000  # longest contract sent whole to look for a missing provision
ORDER = {"Missing": 0, "Potential Concern": 1, "Requires Manual Review": 2, "Compliant": 3}

class Finding(BaseModel):
    section: int
    rule_id: str
    category: str
    status: Literal["Compliant", "Potential Concern", "Requires Manual Review", "Not Applicable"]
    severity: Literal["Low", "Medium", "High"]
    excerpt: str
    explanation: str
    suggested_correction: str
class Findings(BaseModel):
    items: list[Finding]
class Presence(BaseModel):
    name: str
    present: Literal["yes", "no", "unclear"]
    section: int
    excerpt: str
    explanation: str
    suggested_wording: str
class Presences(BaseModel):
    items: list[Presence]

# Acts, section numbers and case names in model text must already appear in the clause or the rule
CITATION = re.compile(r"\bAct,?\s+(?:of\s+)?\d{4}|(?:\b[Ss]ection|\b[Ss]ec\.|\b[Ss]\.|§)\s?\d+[A-Z]?|\b[A-Z][\w&]+\s+v(?:s)?\.\s+[A-Z]\w+")

def _words(text):
    return " ".join(text.split())

def _refs(text):
    found = (re.sub(r"[,.]|\bof\b", " ", m.lower()) for m in CITATION.findall(text))
    return {" ".join(re.sub(r"^\s*(section|sec|s|§)\s*(?=\d)", "s ", r).split()) for r in found}

def _finding(clause, category, status, severity, excerpt, rule_id, rule, explanation, support="", suggestion=""):
    return {"clause_id": clause, "category": category, "status": status, "severity": severity, "excerpt": excerpt,
            "rule_id": rule_id, "rule": rule, "explanation": explanation, "evidence": support, "suggestion": suggestion}

def _support(rule):
    return (f"{rule['source_title']} [{rule['authority_tier']}, {rule['jurisdiction']}] "
            f"{rule['source_url'] or '(no verified link)'}. Limits: {rule['scope_and_limitations']}")

def _judge(f, text, rule):
    """Turn one model item into a finding, trusting nothing that can be checked."""
    status, severity, explanation = f.status, f.severity, f.explanation
    excerpt, suggestion = f.excerpt.strip(), f.suggested_correction.strip()
    if not excerpt or _words(excerpt) not in _words(text):
        status, excerpt = "Requires Manual Review", text[:300]
        explanation += " (The model's quotation did not match the contract, so the start of the section is shown.)"
    allowed = _refs(" ".join([text, rule["source_title"], rule["standard_position"], rule["scope_and_limitations"]]))
    if _refs(f"{explanation} {suggestion} {f.category}") - allowed:
        status, suggestion = "Requires Manual Review", ""
        explanation = "The model cited a legal reference that is not in the configured rules, so its text is withheld."
    if status == "Compliant":
        severity, suggestion = "None", ""
    category = rule["category"].replace("_", " ").title()
    return _finding(f"S{f.section}", category, status, severity, excerpt, rule["source_id"],
                    rule["standard_position"], explanation, _support(rule), suggestion)

def _screen(sections, kind):
    selected = sections[:MAX_SECTIONS]
    found = retriever().search_many(selected)
    items = [{"id": n, "text": t, "evidence": [e for e in hits if e["authority_tier"] != "COMMERCIAL_FALLBACK"]}
             for n, (t, hits) in enumerate(zip(selected, found))]
    without_rule = [c["id"] for c in items if not c["evidence"]]
    batches = batched([c for c in items if c["evidence"]])
    asks = [prompts.compliance(kind, [{"id": c["id"], "text": c["text"], "configured_rules": evidence(c)} for c in b])
            for b in batches]
    findings, discarded = [], 0
    for batch, reply in zip(batches, fan_out(asks, Findings) if asks else []):
        by_id = {c["id"]: c for c in batch}
        answered = set()
        for f in reply.items:
            clause = by_id.get(f.section)
            rule = next((e for e in clause["evidence"] if e["source_id"] == f.rule_id), None) if clause else None
            if not rule:  # a section or rule the agent was never given
                discarded += 1
                continue
            answered.add(f.section)
            if f.status != "Not Applicable":
                findings.append(_judge(f, clause["text"], rule))
        for n in by_id.keys() - answered:
            findings.append(_finding(f"S{n}", "Unassessed", "Requires Manual Review", "Medium", by_id[n]["text"][:300],
                                     "-", "No valid rule assessment returned", "The model gave no usable result for this section."))
    return findings, len(selected) - len(without_rule), without_rule, discarded

def _missing(sections, kind):
    absent = [r["name"] for r in check(sections, kind) if not r["hits"]]
    if not absent:
        return []
    answers = {}
    whole = sum(map(len, sections)) <= FULL_CHARS
    if whole:
        contract = "\n".join(f"<section id={i}>\n{t}\n</section>" for i, t in enumerate(sections))
        answers = {a.name: a for a in ask_json(prompts.presence(kind, absent, contract), Presences).items}
    out = []
    for name in absent:
        a, clause, status, excerpt, suggestion = answers.get(name), "-", "Requires Manual Review", "", ""
        why = "Keyword search did not find it. "
        if not whole:
            why += "The contract is too long to confirm this with the model."
        elif not a:
            why += "The model gave no answer."
        elif a.present == "no":
            status, why = "Missing", why + "The model did not find it in the full text either."
            suggestion = "" if _refs(a.suggested_wording) else a.suggested_wording.strip()
        elif a.present == "yes" and 0 <= a.section < len(sections) and a.excerpt.strip() \
                and _words(a.excerpt) in _words(sections[a.section]):
            clause, excerpt = f"S{a.section}", a.excerpt.strip()
            why += "The model found related wording; check that it is adequate."
        else:
            why += "The model could not confirm whether it is present."
        out.append(_finding(clause, name, status, "Medium", excerpt, f"CHK:{name}",
                            f"The checklist for a {kind} contract expects: {name}", why,
                            "Configured checklist (a screening preference, not law)", suggestion))
    return out

def analyse(owner, doc_id, kind):
    """Read-only. Returns findings plus what was and was not covered."""
    sections = bind(owner, doc_id)
    findings, assessed, without_rule, discarded = _screen(sections, kind)
    findings += _missing(sections, kind)
    rank = {"High": 0, "Medium": 1, "Low": 2, "None": 3}
    return {"findings": sorted(findings, key=lambda f: (ORDER[f["status"]], rank[f["severity"]])),
            "sections": len(sections), "assessed": assessed, "without_rule": without_rule,
            "over_limit": max(0, len(sections) - MAX_SECTIONS), "discarded": discarded}
