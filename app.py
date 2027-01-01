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
from ui.shell import hide_cloud_badges
from ui.dashboard import discover_page, insights_section, library_page
from agents.graph import build_graph
from views import authentication, new_contract, review as review_view, tools
from views.common import busy, settle, watch

# show every date and time in IST (the server runs on UTC; Windows keeps its own clock)
if hasattr(time, "tzset"):
    os.environ["TZ"] = "IST-05:30"
    time.tzset()

st.set_page_config("ContraDuo", "⚖️", layout="wide", initial_sidebar_state="expanded")
hide_cloud_badges()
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

settle(graph, user)  # a background review may have finished
authentication.keep_signed_in()
# Streamlit keeps the old sign-in form on screen, faded, until the new page finishes loading. Hide it.
st.markdown("<style>.st-key-signin{display:none!important}</style>", unsafe_allow_html=True)
saved_reviews = ui.shell(graph, user)
# Re-read the phone styles from disk, so a redeploy can't keep serving an old cached copy
@st.cache_resource(max_entries=1)
def phone_css(changed):
    return importlib.reload(ui.theme).MOBILE


st.markdown(phone_css(Path(ui.theme.__file__).stat().st_mtime), unsafe_allow_html=True)
overview, new, review, sky_tab, money_tab, compliance_tab, ask_tab, safe_tab, perf_tab, export_tab, neg_tab, critic_tab, library_tab, discover_tab, *deal_tabs = st.tabs(
    ui.TABS, key="nav", on_change="rerun")

# Ensure nav is always a valid tab label, defaulting to Overview
active_nav = st.session_state.get("nav") or ui.TABS[0]
if active_nav not in ui.TABS:
    active_nav = ui.TABS[0]
    st.session_state["nav"] = active_nav

(t_overview, t_new, t_review, t_sky, t_money, t_compliance,
 t_ask, t_safe, t_perf, t_export, t_neg, t_critic, t_library, t_discover, *t_deal) = ui.TABS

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

for name, tab in zip(t_deal, deal_tabs):
    with tab:
        if active_nav == name:
            tools.deal_page(user, name, tid)

with review:
    new_contract.run_pending(graph, user)
    watch(user)

config = {"configurable": {"thread_id": tid}}
snap = graph.get_state(config) if tid else None
s = snap.values if snap else {}
m = performance.summary(s.get("perf", []))
with library_tab:
    if active_nav == t_library:
        library_page(user, saved_reviews)
with discover_tab:
    if active_nav == t_discover:
        discover_page(saved_reviews)
with neg_tab:
    if active_nav == t_neg:
        tools.negotiation_page(s.get("clauses", []))
with critic_tab:
    if active_nav == t_critic:
        tools.critic_page(s.get("clauses", []))
with perf_tab:
    if active_nav == t_perf:
        # phone only: laptops keep the Performance page as it was
        st.html('<style>@media(min-width:761px){.st-key-phoneinsights,[data-testid="stLayoutWrapper"]:has(>.st-key-phoneinsights){display:none!important}}</style>')
        with st.container(key="phoneinsights"):
            insights_section(saved_reviews)
        tools.performance_page(m, s.get("clauses", []), saved_reviews)
if active_nav in (t_review, t_sky, t_export):
    if busy(user):  # the half-built review is not shown until the agents finish
        for tab in (sky_tab, export_tab):
            with tab:
                st.info("The review is still running. Follow it in Clause review.")
    else:
        review_view.render(graph, user, tid, config, snap, s, m, review, sky_tab, export_tab)
