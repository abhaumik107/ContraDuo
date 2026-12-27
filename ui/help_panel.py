"""The ? help popover."""
from ui.common import html
import streamlit as st

def help_panel(helper):
    with helper.popover("?", help="Help"):
        html('''<style>[data-testid="stPopoverBody"]:has(.helpbox){width:min(34rem,92vw)!important;max-width:92vw!important;max-height:75vh;overflow-y:auto}
.helpbox li{margin-bottom:.45rem;line-height:1.45}</style>'''
             '<div class="helpbox"><h4>How ContraDuo works</h4><ol>'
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
