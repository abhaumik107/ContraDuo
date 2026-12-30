"""Sidebar navigation."""
from llm_config import check_providers
from ui.common import TABS
from ui.common import go
from ui.common import html
from ui.common import nav
import streamlit as st

def sidebar():
    with st.sidebar:
        html('<div class="logo">🔗 <b class="tri">ContraDuo</b></div>')
        for t in TABS[:3]:
            nav(t, f"s{t}")
        with st.expander("Intelligence", expanded=True):
            for t in ("Constellation", "Money map", "Compliance", "Performance"):
                nav(t, f"s{t}")
        with st.expander("Agents", expanded=True):
            for n, (label, t) in enumerate([("Negotiation Agent", "Negotiation Agent"), ("Independent Critic", "Independent Critic"), ("Hybrid RAG", "Ask your contract")]):
                st.button(label, key=f"ag{n}", icon=f":material/{('handshake','balance','layers')[n]}:", on_click=go, args=(t,), width="stretch")
        with st.expander("Tools", expanded=True):
            for t in ("Ask your contract", "Safe share", "Export"):
                nav(t, f"t{t}")
        ready = all(v == "configured" for v in check_providers().values())
        html(f'<div class="status"><b style="color:{"#2ef2d0" if ready else "#ffb14a"}">●</b> <b>System Status</b><br>'
             f'{"Models configured" if ready else "Check model keys"}<div>RAG + Agents + HITL →</div></div>')
        # on phones the drawer covers the page, so close it once a destination is picked
        st.html("""<script>
if(!window.contraduoDrawer){window.contraduoDrawer=true;document.addEventListener("click",e=>{
if(window.innerWidth<=768&&e.target.closest('[data-testid="stSidebar"] .stButton button'))
setTimeout(()=>document.querySelector('[data-testid="stSidebarCollapseButton"] button')?.click(),120);},true);}
</script>""", unsafe_allow_javascript=True)
