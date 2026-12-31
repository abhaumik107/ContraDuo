"""The ? help popover: a mini tour, then the full guide."""
from ui.common import go, html
import streamlit as st

# (icon, title, what to do, accent colour, page to open)
TOUR = (
    ("📤", "Add your contract", "Upload a PDF or page photos, or pick a sample to try it out.", "#38c8ff", "New contract"),
    ("⚙️", "Run the review", "Choose your role and stance, then press <b>Run Contract Review</b>.", "#c77dff", "New contract"),
    ("🔍", "Check the risky clauses", "Read why each was flagged, then edit, approve or reject the suggested wording.", "#ff4fa8", "Clause review"),
    ("📥", "Export your report", "Download the PDF report with a visual redline, and the audit file.", "#2ee6c8", "Export"),
)

def step_to(n):
    st.session_state["tour_step"] = n

@st.fragment  # Next and Back redraw only the tour, not the whole page
def tour():
    n = st.session_state.get("tour_step", 0)
    icon, title, text, colour, page = TOUR[n]
    dots = "".join(f'<i style="background:{colour if k <= n else "#ffffff2b"}"></i>' for k in range(len(TOUR)))
    html(f'<div class="tour" style="--c:{colour}"><div class="bar">{dots}</div><div class="ic">{icon}</div>'
         f'<small>Step {n + 1} of {len(TOUR)}</small><h4>{title}</h4><p>{text}</p></div>')
    back, ahead = st.columns(2)
    back.button("← Back", key="tour_back", on_click=step_to, args=(n - 1,), disabled=n == 0, width="stretch")
    last = n == len(TOUR) - 1
    ahead.button("Start again" if last else "Next →", key="tour_next", on_click=step_to,
                 args=(0 if last else n + 1,), type="primary", width="stretch")
    if st.button(f"Open {page}", key="tour_open", on_click=go, args=(page,), width="stretch"):
        st.rerun()

def help_panel(helper):
    with helper.popover("?", help="Help"):
        html('''<style>[data-testid="stPopoverBody"]:has(.tour){width:min(27rem,92vw)!important;max-width:92vw!important;max-height:80vh;overflow-y:auto}
.helpbox li{margin-bottom:.45rem;line-height:1.45}
.tour{text-align:center;padding:.8rem 1rem;border:1.5px solid var(--c);border-radius:14px;background:linear-gradient(160deg,#171458,#2a1266)}
.tour .bar{display:flex;gap:6px}.tour .bar i{flex:1;height:5px;border-radius:9px}
.tour .ic{font-size:2.6rem;margin:.5rem 0 .2rem}.tour small{color:var(--c);font-weight:700}
.tour h4{margin:0;padding:.2rem 0;color:#fff}.tour p{margin:0;min-height:3.2rem;color:#e8ecff}</style>''')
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
