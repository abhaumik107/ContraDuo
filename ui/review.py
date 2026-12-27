"""Clause review widgets."""
from html import escape
from ui.common import badge
from ui.common import html
from ui.styles import COLORS
import re
import streamlit as st

# Simple keyword list that draws the eye; it is not a risk assessment
WATCH = re.compile(r"\b(unlimited|without\s+notice|sole(?:ly)?|indirect|perpetual|irrevocabl[ey]|terminate|assigns?|indemnif\w*|penalt\w*)\b", re.I)

STAMPS = {"High": "Fix before signing", "Medium": "Worth negotiating", "Low": "Looks manageable"}

def original(c):
    html(badge(f"{c['level']} risk {c['score']}/10", COLORS[c["level"]]) + badge(f"Uncertainty {c['uncertainty']}"))
    color = COLORS[c["level"]]
    html(f'<div class="stamp" style="color:{color}">{STAMPS[c["level"]]}</div>')
    bars = "".join(f'<i style="background:{color};box-shadow:0 0 12px {color}"></i>' if n < c["score"] else "<i></i>" for n in range(10))
    html(f'<div class="meter" role="img" aria-label="Risk {c["score"]} of 10">{bars}</div>')
    marked = WATCH.sub(r"<mark>\1</mark>", escape(c["text"]))
    html(f'<div class="doc">{marked}</div>')
    if "<mark>" in marked:
        st.caption("Highlighted words are common watch terms, matched by keyword.")

def health(clauses):
    """Ring from the average risk score. It summarises the reviewed clauses only."""
    score = round(100 - 10 * sum(c["score"] for c in clauses) / len(clauses))
    color = COLORS["Low" if score >= 67 else "Medium" if score >= 40 else "High"]
    label = "Looks healthy" if score >= 67 else "Needs work" if score >= 40 else "Risky as written"
    html(f'<div class="health"><div class="ring" style="--v:{score};--ringc:{color}"><b>{score}</b></div>'
         f'<div><h3>{label}</h3><p class="mute">Health score out of 100, from the AI risk scores of the '
         f'{len(clauses)} reviewed clauses.</p></div></div>')

def journey(decided, total):
    pct = round(100 * decided / total)
    title = "All decided. Ready for final approval." if decided == total else (
        "Over halfway there." if pct >= 50 else "Decide each clause to unlock final approval.")
    html(f'<div class="journey"><div class="row"><span>{title}</span><b>{decided}/{total}</b></div>'
         f'<div class="bar"><i style="width:{pct}%"></i></div></div>')
