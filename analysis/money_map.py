"""Rupee figures in the contract, found locally with no model call."""
import re

# ---- Money map: every rupee figure in the contract, found locally with no model call ----
AMOUNT = re.compile(r"(?:\bRs\.?|₹|\bINR)\s?(\d[\d,]*(?:\.\d+)?)(?:\s?(lakh|crore)s?\b)?", re.I)
KINDS = [("Deposit", r"deposit"), ("Penalty", r"penalt|late fee|(per|every|each) day"), ("Damages", r"damages"),
         ("Liability cap", r"liabilit|shall not exceed|capped"), ("Payment", r"\bfees?\b|pay|price|salary|\brent\b|consideration")]

def money_map(sections):
    rows, unlimited = [], []
    for section in sections:
        for line in re.split(r"(?<=[.;])\s+(?=[A-Z][a-z])", " ".join(section.split())):
            if re.search(r"liabilit.{0,120}unlimited|unlimited.{0,40}liabilit", line, re.I):
                unlimited.append(line)
            for m in AMOUNT.finditer(line):
                value = float(m[1].replace(",", "")) * {"lakh": 1e5, "crore": 1e7}.get((m[2] or "").lower(), 1)
                kind = next((k for k, p in KINDS if re.search(p, line, re.I)), "Other")
                rows.append({"kind": kind, "amount": value, "per_day": bool(re.search(r"(per|every|each) day", line, re.I)),
                             "source": line})
    return rows, unlimited
