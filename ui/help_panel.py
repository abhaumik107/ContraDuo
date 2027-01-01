"""The ? help popover: a short tour of every tool, then a short guide."""
from ui.common import go, html
import streamlit as st

# Sidebar sections and their accent colours
START, UNDERSTAND, MONEY, AI, MANAGE = SECTIONS = (("Start", "#38c8ff"), ("Understand", "#2ee6c8"),
                                                   ("Money", "#ffd23f"), ("AI workspace", "#c77dff"), ("Manage", "#ff6fb8"))

# (section, icon, name as shown in the sidebar, summary, three things you can do, good to know, page to open).
# Same order as the sidebar.
TOUR = (
    (START, "👋", "Welcome", "Your contract, explained in a few steps.",
     ("Add a contract in Agreements", "Check the flagged clauses", "Approve changes and export"),
     "Tap a section above to jump straight to it.", None),
    (START, "📄", "Agreements", "Begin here: every other tool works from your contract.",
     ("Upload a PDF, or photos of the pages", "Or pick a sample to try it out", "Choose your role, then run the review"),
     "DOCX files are not supported.", "New contract"),
    (UNDERSTAND, "🗒️", "Your Deal, Decoded", "Your agreement in plain language.",
     ("See the monthly payment, duration and deposit", "Compare your duties with the other side's", "Check the overall risk level"),
     "Figures show only if the wording states them clearly.", "Your Deal, Decoded"),
    (UNDERSTAND, "🔍", "Fine Print Detector", "Catches terms that are easy to miss.",
     ("Spot automatic renewal or early exit penalties", "See how serious each one is", "Open a finding to read the wording"),
     "It looks for common patterns, so still read the full contract.", "Fine Print Detector"),
    (UNDERSTAND, "⚖️", "Fairness Check", "Is the deal balanced for both sides?",
     ("Get a fairness score", "See what works in your favour", "Find what could be more balanced"),
     "A quick rule-based estimate, not a legal opinion.", "Fairness Check"),
    (UNDERSTAND, "🕸️", "Contract Universe", "A visual map of how clauses connect.",
     ("See which clauses depend on each other", "Spot possible conflicts", "Explore groups of related clauses"),
     "Run a review first.", "Constellation"),
    (MONEY, "🧮", "Financial Simulator", "See what the contract could cost you.",
     ("View the total commitment and payment timeline", "Break down the costs", "Try leaving early or staying the full term"),
     "Needs a monthly ₹ amount and a duration in the contract.", "Financial Simulator"),
    (MONEY, "🤝", "Negotiation Agent", "Fairer wording you can propose.",
     ("Pick any reviewed clause", "Compare the current wording with the proposal", "See which drafts passed the critic"),
     "Run a review first.", "Negotiation Agent"),
    (AI, "✅", "Clause Review", "You have the final say on every change.",
     ("Read why each clause was flagged", "Approve, edit or reject the new wording", "Decide one by one, or all at once"),
     "Wording you edit is checked again before export.", "Clause review"),
    (AI, "🧐", "Independent Critic", "A second AI agent that checks every draft.",
     ("See a health score out of 100", "Read the verdict on each draft", "Focus on the riskiest clauses first"),
     "It does not take instructions from the drafting agent.", "Independent Critic"),
    (AI, "💬", "Ask your contract", "Ask in your own words.",
     ("Choose a contract", "Type your question", "Check the sections the answer cites"),
     "AI can be wrong, so confirm against the wording.", "Ask your contract"),
    (AI, "📋", "Compliance", "Check for terms you would expect to see.",
     ("Choose the contract type", "See what was found and what was not", "Run the optional AI compliance check"),
     "The checklist is a keyword search and can miss wording.", "Compliance"),
    (MANAGE, "📈", "Reports & Performance", "How your reviews are going.",
     ("See how long reviews took", "Compare the AI agents' work", "Track contract quality"),
     "Figures appear after a review runs.", "Performance"),
    (MANAGE, "🛡️", "Safe Share", "See what is hidden before text goes to the AI.",
     ("View the personal details replaced", "Preview what the AI model receives", "Names are restored on your screen"),
     "It can miss details. Scanned pages and photos are not masked.", "Safe share"),
    (MANAGE, "📥", "Export", "Take your results with you.",
     ("Download a redlined PDF report", "Download the audit file", "Your original file stays unchanged"),
     "Available after final approval in Clause Review.", "Export"),
)

GUIDE = ('<div class="steps">' + "".join(f'<div><b>{n}</b><p><strong>{t}</strong> {d}</p></div>' for n, (t, d) in enumerate((
    ("Add", "a PDF, or JPG/PNG photos of the pages (no DOCX)."),
    ("AI reviews it:", "finds key clauses, flags risks and drafts fairer wording, which a second agent checks."),
    ("You decide:", "approve, edit or reject. Edited wording is checked again."),
    ("Explore", "money, fairness and compliance, or ask a question."),
    ("Export", "a redlined PDF and an audit file. Your original is not edited.")), 1)) + "</div>")

CSS = """<style>
@ {width:min(44rem,94vw)!important;max-width:94vw!important;max-height:85vh;overflow-y:auto;padding:1.2rem!important}
@ button{min-height:2.8rem}
@ button p{font-size:1.1rem!important;font-weight:700!important}
@ summary p{font-size:1.15rem!important}
@ [data-testid="stCaptionContainer"] p{font-size:.95rem!important}
.st-key-tour_section button{border-radius:30px!important}
.tour{text-align:center;padding:1rem 1.4rem 1.1rem;border-radius:22px;border:2px solid var(--c);
 background:radial-gradient(ellipse at 50% 0,color-mix(in srgb,var(--c) 45%,transparent),transparent 65%),linear-gradient(160deg,#171458,#2a1266);
 box-shadow:0 0 22px color-mix(in srgb,var(--c) 40%,transparent);animation:pagefade .2s ease both}
.tour .ic{width:5.2rem;height:5.2rem;margin:0 auto;border-radius:50%;display:grid;place-items:center;font-size:2.8rem;
 background:#0b0f33;border:3px solid var(--c);box-shadow:0 0 18px var(--c)}
@ .tour small{display:block;margin-top:.6rem;color:var(--c);font-weight:800;font-size:.95rem;letter-spacing:.06em;text-transform:uppercase}
@ .tour h4{margin:0;padding:.15rem 0;color:#fff;font-size:1.9rem!important}
@ .tour p{margin:0;color:#e8ecff;font-size:1.2rem!important;line-height:1.4}
.tour ul{list-style:none;margin:.8rem 0 .6rem!important;padding:0;text-align:left}
@ .tour li{display:flex;gap:.7rem;align-items:center;margin:.35rem 0!important;padding:.45rem .7rem;border-radius:12px;color:#fff;
 font-size:1.1rem!important;background:#ffffff12;border:1px solid #ffffff1f;transition:transform .15s,border-color .15s}
.tour li:hover{transform:translateX(6px);border-color:var(--c)!important}
.tour li b{flex:none;width:1.7rem;height:1.7rem;border-radius:50%;display:grid;place-items:center;font-size:.95rem;background:var(--c);color:#0b0f33}
.tour .tip{border-top:1px dashed #ffffff33;padding-top:.6rem;font-size:1rem;color:#fff}
.dots{display:flex;gap:4px}.dots i{flex:1;height:7px;border-radius:9px;background:#ffffff26}
@ .steps>div{display:flex;gap:.8rem;align-items:center;margin:.4rem 0}
.steps b{flex:none;width:2rem;height:2rem;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#38c8ff,#c77dff);color:#0b0f33}
@ .steps p{margin:0;font-size:1.05rem!important;line-height:1.4}
</style>""".replace("@", '[data-testid="stPopoverBody"]:has(.tour)')

# Phones: the same content, sized so the whole tour fits on one screen
PHONE_CSS = """<style>@media(max-width:760px){
@{height:auto!important;max-height:92dvh!important;padding:.6rem!important}
@ [data-testid="stVerticalBlock"]{gap:.35rem!important}
@ [data-testid="stVerticalBlock"]>*{flex-shrink:0!important;height:auto!important}
@ [data-testid="stMarkdownContainer"]{margin-bottom:0!important}
@ h4{font-size:1.05rem!important;padding:0!important}
@ button{min-height:2.1rem!important;padding:.15rem .4rem!important}
@ button p{font-size:.85rem!important}
@ .st-key-tour_section button{min-height:1.7rem!important}
@ .st-key-tour_section button p{font-size:.75rem!important}
@ .tour{padding:.5rem .6rem!important}
@ .tour .ic{width:2.4rem;height:2.4rem;font-size:1.3rem;border-width:2px}
@ .tour small{margin-top:.2rem;font-size:.7rem}
@ .tour h4{font-size:1.15rem!important}
@ .tour p{font-size:.85rem!important;line-height:1.3}
@ .tour ul{margin:.35rem 0!important}
@ .tour li{margin:.2rem 0!important;padding:.25rem .45rem;gap:.45rem;font-size:.8rem!important;line-height:1.25}
@ .tour li b{width:1.25rem;height:1.25rem;font-size:.7rem}
@ .tour .tip{padding-top:.3rem;font-size:.75rem;line-height:1.3}
@ [data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:nowrap!important;gap:.35rem!important}
@ [data-testid="stColumn"]{min-width:0!important;width:auto!important;flex:1 1 0!important}
@ [data-testid="stColumn"] button p{white-space:normal!important;overflow:visible!important;line-height:1.15;font-size:.75rem!important}
@ summary{padding:.3rem .6rem!important}
@ summary p{font-size:.85rem!important}
@ [data-testid="stCaptionContainer"] p{font-size:.7rem!important}
}</style>""".replace("@ ", 'html body [data-testid="stPopoverBody"]:has(.tour) ').replace("@{", 'html body [data-testid="stPopoverBody"]:has(.tour){')

# The popover has no close button of its own: this one presses the ? button again
CLOSE = """<style>.tour-x{position:absolute;right:0;top:-30px;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;
cursor:pointer;color:#fff;font:800 18px system-ui;background:#ff4f6d;border:2px solid #fff;box-shadow:0 0 12px #ff4f6d;z-index:9}</style>
<div class="tour-x" role="button" tabindex="0" aria-label="Close">✕</div>"""
CLOSE_JS = r"""<script>
if (!window.__tourx) {
  window.__tourx = true;
  const shut = e => {
    if (!e.target.closest?.(".tour-x") || (e.type === "keydown" && e.key !== "Enter" && e.key !== " ")) return;
    e.preventDefault();
    document.querySelector('[data-testid="stPopover"] button[aria-expanded="true"]')?.click();
  };
  addEventListener("click", shut, true);
  addEventListener("keydown", shut, true);
}
</script>"""

def step_to(n):
    st.session_state["tour_step"] = n

def section_picked():
    name = st.session_state["tour_section"]
    if name:  # tapping the current section again clears the pill; stay where we are
        step_to(next(k for k, row in enumerate(TOUR) if row[0][0] == name))

@st.fragment  # the tour redraws on its own, not the whole page
def tour():
    n = st.session_state.get("tour_step", 0)
    (section, colour), icon, name, summary, points, tip, page = TOUR[n]
    st.session_state["tour_section"] = section  # keep the highlighted pill in step with Next and Back
    st.pills("Section", [x for x, _ in SECTIONS], key="tour_section", on_change=section_picked, label_visibility="collapsed")
    html('<div class="dots">' + "".join(f'<i style="background:{TOUR[k][0][1]}"></i>' if k <= n else "<i></i>"
                                        for k in range(len(TOUR))) + "</div>")
    rows = "".join(f"<li><b>{i}</b>{x}</li>" for i, x in enumerate(points, 1))
    html(f'<div class="tour" style="--c:{colour}"><div class="ic">{icon}</div><small>{section} · {n + 1} of {len(TOUR)}</small>'
         f'<h4>{name}</h4><p>{summary}</p><ul>{rows}</ul><div class="tip">💡 {tip}</div></div>')
    back, middle, ahead = st.columns([1, 2, 1])
    back.button("← Back", key="tour_back", on_click=step_to, args=(n - 1,), disabled=n == 0, width="stretch")
    if page and middle.button(f"Open {name}", key="tour_open", on_click=go, args=(page,), width="stretch"):
        st.rerun()
    last = n == len(TOUR) - 1
    ahead.button("Restart" if last else "Next →", key="tour_next", on_click=step_to,
                 args=(0 if last else n + 1,), type="primary", width="stretch")

def help_panel(helper):
    with helper.popover("?", help="Help"):
        html(CSS)
        html(PHONE_CSS)
        st.markdown("#### 👋 Quick tour")
        html(CLOSE)
        st.html(CLOSE_JS, unsafe_allow_javascript=True)
        tour()
        with st.expander("How ContraDuo works"):
            html(GUIDE)
        st.caption("AI-generated findings are decision-support tools, not legal advice.")
