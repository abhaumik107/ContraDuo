"""Overview cards."""
from datetime import date
from datetime import datetime
from datetime import timedelta
from html import escape
from ui.charts import line_chart
from ui.charts import risk_radar
from ui.common import empty
from ui.common import html
from ui.common import go
from ui.status import system_mini
import streamlit as st

GUIDE = [("Unlimited liability", "There is no ceiling on what you could owe. Ask for a cap, such as the fees paid."),
         ("One-sided termination", "Only one side can walk away. Ask for equal notice and payment for work done."),
         ("IP assignment", "You may be giving away tools you already owned. Carve out pre-existing work."),
         ("Payment terms", "Long or conditional payment hurts cash flow. Ask for a fixed number of days.")]

# ---- Daily Insight: fixed local list, picked by date ----
INSIGHTS = (
    ("The danger of what isn't written.", 'Some of the biggest contractual risks arise not from what an agreement says, but from what it leaves undefined.', 'CONTRACT INTELLIGENCE'),
    ('Definitions do heavy lifting.', 'One broad definition can quietly widen every clause that uses it. Read definitions before obligations.', 'CONTRACT INTELLIGENCE'),
    ('"Reasonable efforts" needs a yardstick.', 'Vague effort standards invite disagreement. Say what must be done, by when and how it is measured.', 'CONTRACT INTELLIGENCE'),
    ('Check the way out first.', 'Termination terms show how hard it is to leave. Look at notice, fees and what survives.', 'CONTRACT INTELLIGENCE'),
    ('Auto-renewal keeps its own calendar.', 'A missed notice window can extend a deal for another term. Note the date when you sign.', 'CONTRACT INTELLIGENCE'),
    ('Mutual is not always equal.', 'A clause can bind both sides yet hurt only one. Ask who is likely to trigger it.', 'NEGOTIATION'),
    ('A cap has exceptions.', 'A liability limit means less if wide carve-outs sit beside it. Read both together.', 'CONTRACT INTELLIGENCE'),
    ('Indemnity is a promise to carry loss.', 'Check what triggers it, whether it is capped and who controls the defence.', 'CONTRACT INTELLIGENCE'),
    ('Payment starts with a trigger.', '"Within 30 days" is unclear until you know from when: invoice, delivery or acceptance.', 'CONTRACT INTELLIGENCE'),
    ('Silence should not mean yes.', 'Deemed acceptance can approve work nobody reviewed. Give a clear window and a way to reject.', 'NEGOTIATION'),
    ('Who owns the work?', 'Paying for work does not always transfer its rights. State ownership and licences clearly.', 'CONTRACT INTELLIGENCE'),
    ('Order of precedence matters.', 'When a schedule and the main body disagree, a precedence clause says which one wins.', 'CONTRACT INTELLIGENCE'),
    ('Ask for the reason.', 'Knowing why the other side wants a clause often reveals a safer way to meet the same need.', 'NEGOTIATION'),
    ("Trade, don't just refuse.", 'Offer a concession with each request. It keeps talks moving and protects what matters most.', 'NEGOTIATION'),
    ('Know your walk-away point.', 'Decide your limits before talks begin, so pressure does not decide them for you.', 'NEGOTIATION'),
    ('Survival clauses outlive the deal.', 'Confidentiality and liability may continue after termination. Check how long each lasts.', 'CONTRACT INTELLIGENCE'),
    ('Notice must actually arrive.', 'Confirm the address, method and timing. A correct message sent the wrong way may not count.', 'CONTRACT INTELLIGENCE'),
    ('AI can sound sure and be wrong.', 'Check any quoted law, figure or clause against the original before relying on it.', 'AI INSIGHT'),
    ('Retrieval narrows the guesswork.', 'Grounding answers in source text helps, but the sources still need a human check.', 'AI INSIGHT'),
    ('A second reviewer helps.', 'A separate critic step can catch gaps the first draft missed. It does not replace judgement.', 'AI INSIGHT'),
    ('Mind what you upload.', 'Contracts may hold personal and business secrets. Share only what you are permitted to share.', 'AI INSIGHT'),
    ('Humans make the final call.', 'AI can flag and draft, but accepting a risk is a decision for people.', 'AI INSIGHT'),
)

def daily_insight(day=None):
    """The same insight all day, the next one tomorrow. No network or model calls."""
    heading, text, category = INSIGHTS[(day or date.today()).toordinal() % len(INSIGHTS)]
    return (f'<div class="insight"><div class="tag"><i>✦</i> DAILY INSIGHT</div><b>{escape(heading)}</b>'
            f'<p>{escape(text)}</p><small>{category}</small></div>')

STATIONS = (("Intelligence", "insights", ("Constellation", "Money map", "Compliance", "Performance")),
            ("AI Agents", "smart_toy", (("Negotiation Agent", "Clause review"), ("Independent Critic", "Clause review"), ("Hybrid RAG", "Ask your contract"))),
            ("Tools", "construction", (("Ask Your Contract", "Ask your contract"), "Safe share", "Export")))

CONSOLE_CSS = """<style>
html body .stApp.stApp.stApp .stMain :is(.panel,.st-key-activity) h4,html body .stApp.stApp.stApp .stMain :is(.section h4,.sysbox h4),.mctitle{background:linear-gradient(90deg,#ff9933,#ffc078 30%,#fff 55%,#a8f0b8)!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important;-webkit-text-fill-color:transparent}
/* bottom row: nothing is cut off, the radar takes only the space left */
@media(min-width:901px){html body .stApp.stApp.stApp.stApp .stMain .panel{display:flex;flex-direction:column;overflow:hidden}
html body .stApp.stApp.stApp.stApp .stMain .panel .radarbox{flex:1 1 0;height:0;min-height:0;width:100%;object-fit:contain}
html body .stApp.stApp.stApp.stApp .stMain .panel .zones{flex:none}
html body .stApp.stApp.stApp.stApp .stMain .sysbox{height:auto!important}}
@media(max-width:1180px),(max-width:1366px) and (pointer:coarse){html body .stApp.stApp.stApp.stApp .stMain .panel{height:auto!important;overflow:visible}
html body .stApp.stApp.stApp.stApp .stMain .panel .radarbox{height:auto;flex:none}}
/* mission control */
html body .stApp.stApp.stApp .stMain .st-key-recent{--e:#2ee6f0;position:relative;overflow:hidden!important;min-height:250px!important;padding:.55rem!important}
.st-key-recent :is([data-testid="stElementContainer"],[data-testid="stVerticalBlock"],[data-testid="stColumn"],[data-testid="stHorizontalBlock"],[data-testid="stLayoutWrapper"]){position:static!important}
.st-key-recent [data-testid="stVerticalBlock"]{gap:0!important}
.st-key-recent [data-testid="stHorizontalBlock"]{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;gap:.35rem!important}
.st-key-recent [data-testid="stColumn"]{flex:1 1 0!important;width:0!important;min-width:0!important}
.mc{height:84px;position:relative;text-align:center;overflow:hidden}
.mctitle{font-size:.72rem;font-weight:800;letter-spacing:.12em;white-space:nowrap}
.mc .core{position:absolute;left:50%;top:50px;width:22px;height:22px;margin:-11px;border-radius:50%;background:radial-gradient(circle,#fff,#2ee6f0 40%,#7a4dff);box-shadow:0 0 16px #2ee6f0;animation:mcpulse 3s ease-in-out infinite}
.mc u{position:absolute;left:50%;top:50px;width:78px;height:30px;margin:-15px -39px;border:1px solid #9d6bff99;border-radius:50%;animation:mcorbit 8s linear infinite}
.mc u+u{border-color:#e8bd6388;animation-direction:reverse;animation-duration:11s}
.mc u::after{content:"";position:absolute;width:4px;height:4px;left:50%;top:-2px;border-radius:50%;background:#ffe2a1;box-shadow:0 0 6px #ffe2a1}
.mc i{position:absolute;left:var(--x);bottom:0;width:3px;height:3px;border-radius:50%;background:#8ff8ff;animation:mcfloat 5s var(--d) linear infinite}
.mc s{position:absolute;left:8%;right:8%;bottom:2px;height:2px;background:linear-gradient(90deg,transparent,#2ee6f0,#9d6bff,#e8bd63,transparent) 0 0/50% 100% no-repeat,#2ee6f022;animation:mcrun 3s linear infinite}
@keyframes mcpulse{50%{scale:1.2;box-shadow:0 0 26px #9d6bff}}@keyframes mcorbit{from{transform:rotate(-12deg)}to{transform:rotate(348deg)}}
@keyframes mcfloat{from{opacity:0}30%{opacity:.8}to{opacity:0;translate:0 -60px}}@keyframes mcrun{from{background-position:-100% 0}to{background-position:200% 0}}
html body .stApp.stApp.stApp .stMain .st-key-recent button{width:100%;min-height:0!important;padding:.15rem .2rem!important;border:1px solid #2ee6f055!important;border-radius:9px!important;background:#08142a!important;transition:box-shadow .25s,border-color .25s,translate .25s}
html body .stApp.stApp.stApp .stMain .st-key-recent button p{font-size:11px!important;line-height:1.2;color:#eef6ff!important}
html body .stApp.stApp.stApp .stMain .st-key-recent button:is(:hover,:focus-visible,[kind="primary"]){border-color:#e8bd63!important;box-shadow:0 0 10px #9d6bffaa!important;translate:0 -1px}
html body .stApp.stApp.stApp .stMain .st-key-recent [class*="st-key-mcs"] button{height:56px!important}
.st-key-recent [class*="st-key-mcs"] button>div,.st-key-recent [class*="st-key-mcs"] button>div>span{display:flex!important;flex-direction:column;align-items:center;gap:2px}
.st-key-recent [class*="st-key-mcs"] [data-testid="stIconMaterial"]{color:#8ff8ff;margin:0!important}
.st-key-recent [class*="st-key-mcf"]{position:absolute!important;left:.55rem;right:.55rem;top:calc(.55rem + 140px);bottom:.4rem;width:auto!important;display:none!important;grid-template-columns:1fr 1fr;align-content:start;gap:.3rem!important;padding-top:.4rem;background:#071224;overflow:auto}
.st-key-recent [class*="st-key-mcf"] button{height:32px!important}
.st-key-recent [class*="st-key-mco"] [class*="st-key-mcf"]{display:grid!important;z-index:1}
.st-key-recent [class*="st-key-mc"]:is(:hover,:focus-within)>* [class*="st-key-mcf"],.st-key-recent [class*="st-key-mc"]:is(:hover,:focus-within)>[class*="st-key-mcf"]{display:grid!important;z-index:3;animation:mcin .25s ease-out}
@keyframes mcin{from{opacity:0;translate:0 6px}}
@media(prefers-reduced-motion:reduce){.mc *,.st-key-recent *{animation:none!important;transition:none!important}}
</style>"""

def mission_control():
    open_at = st.session_state.setdefault("mc", 0)
    dots = "".join(f'<i style="--x:{x}%;--d:-{x % 5}s"></i>' for x in (8, 19, 31, 68, 81, 93))
    html(f'<div class="mc"><div class="mctitle">CONTRADUO MISSION CONTROL</div>{dots}<u></u><u></u><div class="core"></div><s></s></div>')
    for n, (col, (name, icon, items)) in enumerate(zip(st.columns(3), STATIONS)):
        # "mco" marks the pinned station; hovering another one previews it
        with col.container(key=f"mco{n}" if n == open_at else f"mc{n}"):
            st.button(name, key=f"mcs{n}", icon=f":material/{icon}:", on_click=st.session_state.__setitem__, args=("mc", n),
                      type="primary" if n == open_at else "secondary", width="stretch")
            with st.container(key=f"mcf{n}"):
                for item in items:
                    label, tab = item if isinstance(item, tuple) else (item, item)
                    st.button(label, key=f"mcb{n}{label}", on_click=go, args=(tab,), width="stretch")

def overview(past, totals):
    clauses = [c for _, v, _ in past for c in v.get("clauses", []) if "level" in c]
    levels = [c["level"] for c in clauses]
    kpis = [("Contracts Submitted", len(past), "#2bc8e8", "▤"), ("Completed Reviews", sum(bool(v.get("docx")) for _, v, _ in past), "#2ef2d0", "✓"),
            ("High-Risk Clauses", levels.count("High"), "#e8bd63", "⚠"),
            ("Avg. Processing Time", f"{sum(totals) / len(totals):.1f}s" if totals else "No data", "#2bc8e8", "◷")]
    week = [sum(datetime.fromtimestamp(t).date() == date.today() - timedelta(n) for _, _, t in past) for n in range(6, -1, -1)]
    line = " ".join(f"{i * 16},{26 - 22 * n / (max(week) or 1):.0f}" for i, n in enumerate(week))
    spark = ('<div class="kpi spark" style="--c:#2bc8e8"><em>▥</em><div>Review Activity<small>Last 7 days</small></div>'
             f'<svg viewBox="-3 0 102 30"><polyline points="{line}" fill="none" stroke="#2ee6f0" stroke-width="2.5"/></svg></div>')
    html(CONSOLE_CSS)
    first, second, third, fourth = st.columns([1.05, 1.35, 1.35, 1.35])
    first.markdown('<div class="kpis">' + "".join(f'<div class="kpi" style="--c:{c}"><em>{i}</em><div>{n}<b>{v}</b></div></div>' for n, v, c, i in kpis) + spark + "</div>", unsafe_allow_html=True)
    second.markdown(risk_radar(levels, len(past)), unsafe_allow_html=True)
    with third.container(key="activity"):
        html("<h4>Review Activity</h4>")
        span = st.selectbox("Activity range", [7, 30], format_func=lambda d: f"Last {d} days", label_visibility="collapsed")
        days = [date.today() - timedelta(n) for n in range(span - 1, -1, -1)]
        made = [datetime.fromtimestamp(t).date() for _, _, t in past]
        counts = [made.count(d) for d in days]
        html(line_chart(days, counts) if any(counts) else empty("📈", "No review activity yet", "Run a review to see it here."))
    with third:
        html(daily_insight())
    with fourth.container(key="recent"):
        mission_control()
    with fourth:
        system_mini(past)
    st.caption("Figures cover the 50 most recent saved reviews.")
