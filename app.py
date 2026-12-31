"""ContraDuo entry point: page setup, sign-in, navigation and the tabs."""
import importlib
import os
import time
from pathlib import Path
import streamlit as st
import performance
import retriever as store
import ui
import ui.theme
from agents.graph import build_graph
from views import authentication, new_contract, review as review_view, tools

# show every date and time in IST (the server runs on UTC; Windows keeps its own clock)
if hasattr(time, "tzset"):
    os.environ["TZ"] = "IST-05:30"
    time.tzset()

st.set_page_config("ContraDuo", "⚖️", layout="wide", initial_sidebar_state="auto")
graph = st.cache_resource(build_graph)()
# lighter tiranga bands for the ContraDuo name, on the sign-in page too
st.markdown("<style>html body .stApp .tri.tri.tri,html body .stApp .tri.tri.tri span{background:linear-gradient(90deg,"
            "#ff9f40 8%,#ffbe7d 32%,#fff 50%,#9be8b4 68%,#4cc77e 92%)!important;"
            "-webkit-background-clip:text!important;background-clip:text!important}</style>", unsafe_allow_html=True)
user = authentication.require_user()

if "goto" in st.session_state:
    st.session_state["nav"] = st.session_state.pop("goto")
if "notice" in st.session_state:
    st.toast(st.session_state.pop("notice"))

authentication.keep_signed_in()
# Streamlit keeps the old sign-in form on screen, faded, until the new page finishes loading. Hide it.
st.markdown("<style>.st-key-signin{display:none!important}</style>", unsafe_allow_html=True)
saved_reviews = ui.shell(graph, user)
# Re-read the phone styles from disk, so a redeploy can't keep serving an old cached copy
@st.cache_resource(max_entries=1)
def phone_css(changed):
    return importlib.reload(ui.theme).MOBILE


st.markdown(phone_css(Path(ui.theme.__file__).stat().st_mtime), unsafe_allow_html=True)

# Live app.py override: dark scrim on hero banner + vivid neon-nebula styling on Overview & cards
st.markdown("""<style>
html body .stApp .stMain :is([data-testid="stMarkdownContainer"]:has(h1,h2), .hero, .hero-banner, .banner, .portal-card) {
  position: relative;
  overflow: hidden;
  border-radius: 16px;
}
html body .stApp .stMain :is([data-testid="stMarkdownContainer"]:has(h1,h2), .hero, .hero-banner, .banner, .portal-card)::before {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgba(6,9,28,0.92) 0%, rgba(16,13,48,0.72) 55%, rgba(20,24,64,0.22) 100%);
  pointer-events: none;
  z-index: 1;
}
html body .stApp .stMain :is(h1,h2,.hero-title,.banner-title) {
  position: relative;
  z-index: 2;
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  text-shadow: 0 2px 18px rgba(4,7,24,0.96), 0 0 24px rgba(46,230,240,0.45) !important;
}
html body .stApp .stMain :is(.panel,.st-key-activity,.section,.sysbox) h4,
html body .stApp .stMain .mctitle {
  background: linear-gradient(90deg,#2ee6f0 0%,#a855f7 38%,#ff6ec7 72%,#ffd166 100%) !important;
  -webkit-background-clip: text !important;
  background-clip: text !important;
  color: transparent !important;
  -webkit-text-fill-color: transparent !important;
}
html body .stApp .stMain :is(.panel,.section,.sysbox,[data-testid="stMetric"]) {
  background:
    radial-gradient(circle at 12% 0%, rgba(46,230,240,0.16), transparent 48%),
    radial-gradient(circle at 92% 100%, rgba(168,85,247,0.18), transparent 52%),
    linear-gradient(145deg, rgba(11,17,46,0.94), rgba(29,15,64,0.92)) !important;
  border: 1px solid rgba(110,231,255,0.34) !important;
  box-shadow: 0 10px 28px rgba(4,7,24,0.55), inset 0 0 18px rgba(124,58,237,0.14) !important;
}
html body .stApp .stMain .kpi {
  background: linear-gradient(135deg, rgba(14,24,58,0.95), rgba(34,16,68,0.92)) !important;
  border: 1px solid color-mix(in srgb, var(--c, #2ee6f0) 58%, rgba(255,255,255,0.22)) !important;
  box-shadow: 0 0 16px color-mix(in srgb, var(--c, #2ee6f0) 24%, transparent) !important;
}
html body .stApp .stMain .kpi b {
  background: linear-gradient(90deg, #ffffff 0%, var(--c, #7ce8ff) 100%) !important;
  -webkit-background-clip: text !important;
  background-clip: text !important;
  color: transparent !important;
  -webkit-text-fill-color: transparent !important;
}
html body .stApp .stMain .insight {
  background:
    radial-gradient(circle at 100% 0%, rgba(255,110,199,0.22), transparent 52%),
    linear-gradient(135deg, rgba(15,20,54,0.95), rgba(45,18,78,0.92)) !important;
  border: 1px solid rgba(244,114,182,0.42) !important;
}
</style>""", unsafe_allow_html=True)
overview, new, review, sky_tab, money_tab, compliance_tab, ask_tab, safe_tab, perf_tab, export_tab, neg_tab, critic_tab = st.tabs(
    ui.TABS, key="nav", on_change="rerun")

# Ensure nav is always a valid tab label, defaulting to Overview
active_nav = st.session_state.get("nav") or ui.TABS[0]
if active_nav not in ui.TABS:
    active_nav = ui.TABS[0]
    st.session_state["nav"] = active_nav

(t_overview, t_new, t_review, t_sky, t_money, t_compliance,
 t_ask, t_safe, t_perf, t_export, t_neg, t_critic) = ui.TABS

# review id in the URL lets a refresh reopen it, but only for its owner
tid = st.query_params.get("review")
if tid and not store.owns(user, tid):
    tid = None

# drawn first, so Overview shows up without waiting for the other tabs
with overview:
    if active_nav == t_overview:
        pass  # the Overview is drawn by ui.shell
with new:
    tid = new_contract.render(graph, user, tid)
with ask_tab:
    if active_nav == t_ask:
        tools.ask(user)
with money_tab:
    if active_nav == t_money:
        tools.money(user)
with compliance_tab:
    if active_nav == t_compliance:
        tools.compliance(user)
with safe_tab:
    if active_nav == t_safe:
        tools.safe_share(user)

with review:
    tid = new_contract.run_pending(graph, user) or tid

config = {"configurable": {"thread_id": tid}}
snap = graph.get_state(config) if tid else None
s = snap.values if snap else {}
m = performance.summary(s.get("perf", []))
with neg_tab:
    if active_nav == t_neg:
        tools.negotiation_page(s.get("clauses", []))
with critic_tab:
    if active_nav == t_critic:
        tools.critic_page(s.get("clauses", []))
with perf_tab:
    if active_nav == t_perf:
        tools.performance_page(m, s.get("clauses", []), saved_reviews)
if active_nav in (t_review, t_sky, t_export):
    review_view.render(graph, user, tid, config, snap, s, m, review, sky_tab, export_tab)
