"""The ? help popover: a mini tour, then the full guide."""
from ui.common import go, html
import streamlit as st

# Sidebar sections and their accent colours
START, UNDERSTAND, MONEY, AI, MANAGE = (("Start", "#38c8ff"), ("Understand your agreement", "#2ee6c8"),
                                        ("Money & decisions", "#ffd23f"), ("AI workspace", "#c77dff"), ("Manage", "#ff6fb8"))

# (section, icon, name as shown in the sidebar, what it does, page to open). Same order as the sidebar.
TOUR = (
    (START, "👋", "Welcome", "New here? Add a contract, run the review, check the flagged clauses, then export. "
     "Press <b>Next</b> to see what each tool does.", None),
    (START, "📄", "Agreements", "<b>Begin here.</b> Upload a PDF or page photos, or pick a sample, then run the review.", "New contract"),
    (UNDERSTAND, "🗒️", "Your Deal, Decoded", "A plain-language summary: payments, duration, deposit and who has to do what.", "Your Deal, Decoded"),
    (UNDERSTAND, "🔍", "Fine Print Detector", "Finds easy-to-miss terms, such as automatic renewal or an early exit penalty.", "Fine Print Detector"),
    (UNDERSTAND, "⚖️", "Fairness Check", "A quick estimate of how balanced the agreement is for both sides.", "Fairness Check"),
    (UNDERSTAND, "🕸️", "Contract Universe", "A map of how clauses depend on, or conflict with, each other.", "Constellation"),
    (MONEY, "🧮", "Financial Simulator", "Shows the total cost and what happens if you leave early.", "Financial Simulator"),
    (MONEY, "🤝", "Negotiation Agent", "Drafts fairer wording you can propose to the other side.", "Negotiation Agent"),
    (AI, "✅", "Clause Review", "See why each clause was flagged, then edit, approve or reject the new wording.", "Clause review"),
    (AI, "🧐", "Independent Critic", "A second AI agent that checks every draft.", "Independent Critic"),
    (AI, "💬", "Ask your contract", "Type a question. The answer points to the sections it came from.", "Ask your contract"),
    (AI, "📋", "Compliance", "A checklist of expected terms, plus an optional AI compliance check.", "Compliance"),
    (MANAGE, "📈", "Reports & Performance", "How long reviews took and how the AI agents performed.", "Performance"),
    (MANAGE, "🛡️", "Safe Share", "Shows which personal details are hidden before text goes to the AI. It can miss some.", "Safe share"),
    (MANAGE, "📥", "Export", "After final approval, download a redlined PDF report and an audit file.", "Export"),
)

def step_to(n):
    st.session_state["tour_step"] = n

@st.fragment  # Next and Back redraw only the tour, not the whole page
def tour():
    n = st.selectbox("Jump to a tool", range(len(TOUR)), key="tour_step",
                     format_func=lambda k: f"{TOUR[k][1]}  {TOUR[k][2]}")
    (section, colour), icon, name, text, page = TOUR[n]
    html(f'<div class="tour" style="--c:{colour}"><div class="bar"><i style="width:{(n + 1) / len(TOUR):.0%}"></i></div>'
         f'<small>{section} · {n + 1} of {len(TOUR)}</small><div class="ic">{icon}</div><h4>{name}</h4><p>{text}</p></div>')
    back, ahead = st.columns(2)
    back.button("← Back", key="tour_back", on_click=step_to, args=(n - 1,), disabled=n == 0, width="stretch")
    last = n == len(TOUR) - 1
    ahead.button("Start again" if last else "Next →", key="tour_next", on_click=step_to,
                 args=(0 if last else n + 1,), type="primary", width="stretch")
    if page and st.button(f"Open {name}", key="tour_open", on_click=go, args=(page,), width="stretch"):
        st.rerun()

def help_panel(helper):
    with helper.popover("?", help="Help"):
        html('''<style>[data-testid="stPopoverBody"]:has(.tour) {width:min(44rem,94vw)!important;max-width:94vw!important;max-height:85vh;overflow-y:auto;padding:1.4rem!important}
[data-testid="stPopoverBody"]:has(.tour) h4{font-size:1.7rem!important}
[data-testid="stPopoverBody"]:has(.tour) button{min-height:3.4rem}
[data-testid="stPopoverBody"]:has(.tour) button p{font-size:1.25rem!important;font-weight:700!important}
[data-testid="stPopoverBody"]:has(.tour) [data-testid="stSelectbox"] :is(p,input,[data-baseweb="select"]){font-size:1.15rem!important}
[data-testid="stPopoverBody"]:has(.tour) summary p{font-size:1.2rem!important}
[data-testid="stPopoverBody"]:has(.tour) [data-testid="stCaptionContainer"] p{font-size:1rem!important}
[data-testid="stPopoverBody"]:has(.tour) .helpbox li{margin-bottom:.6rem;line-height:1.55;font-size:1.15rem}
.tour{text-align:center;padding:1.3rem 1.5rem;border:2px solid var(--c);border-radius:18px;background:linear-gradient(160deg,#171458,#2a1266)}
.tour .bar{height:8px;border-radius:9px;background:#ffffff2b}.tour .bar i{display:block;height:100%;border-radius:9px;background:var(--c)}
.tour .ic{font-size:3.4rem;margin:.2rem 0 0;line-height:1.2}
[data-testid="stPopoverBody"]:has(.tour) .tour small{display:block;margin-top:.6rem;color:var(--c);font-weight:800;font-size:1.15rem}
[data-testid="stPopoverBody"]:has(.tour) .tour h4{margin:0;padding:.4rem 0;color:#fff;font-size:2rem!important}
[data-testid="stPopoverBody"]:has(.tour) .tour p{margin:0;min-height:4.2rem;color:#fff;font-size:1.35rem!important;line-height:1.5}</style>''')
        st.markdown("#### 👋 Quick tour")
        tour()
        with st.expander("Full guide"):
            html('<div class="helpbox"><h4>How ContraDuo works</h4><ol>'
                 '<li><b>Upload Contract</b> — Upload one PDF, or JPG/PNG photos of a contract’s pages. DOCX upload is not supported.</li>'
                 '<li><b>Hybrid RAG Analysis</b> — Retrieve relevant clauses and generate context-grounded answers.</li>'
                 '<li><b>Risk Detection</b> — Identify potentially problematic clauses, classify risks and explain their implications.</li>'
                 '<li><b>AI Agent Collaboration</b> — Use Hybrid RAG, Negotiation Agent and Independent Critic for complementary analysis.</li>'
                 '<li><b>Clause Review</b> — Examine flagged provisions, compare suggested alternatives and inspect proposed revisions.</li>'
                 '<li><b>Human-in-the-Loop</b> — Edit, approve or reject AI-generated recommendations. Approved wording that you edit is checked again by the critic before export.</li>'
                 '<li><b>Financial &amp; Compliance Analysis</b> — Money map lists rupee amounts; Compliance offers a keyword checklist and an on-demand Legal Compliance Agent.</li>'
                 '<li><b>Export &amp; Insights</b> — Download a PDF report with a visual redline and a JSON audit file. Your original file is not edited, and it is not Word Track Changes.</li>'
                 '<li><b>Dashboard Overview</b> — Track submitted contracts, completed reviews, high-risk clauses, risk distribution and recent review activity.</li>'
                 '<li><b>Risk Intelligence</b> — Explore risk categories, severity levels, flagged clauses and the reasoning behind AI-generated risk assessments.</li>'
                 '<li><b>Platform Monitoring</b> — Check system intelligence, model configuration, embedding availability and review performance.</li>'
                 '</ol></div>')
        st.caption("AI-generated findings are decision-support tools, not legal advice.")
