"""Sidebar navigation."""
import streamlit as st

from llm_config import check_providers
from ui.common import html, nav

ITEMS = (("Overview", None), ("New contract", "Agreements"), ("Clause review", "Clause Review"),
         ("Constellation", None), ("Money map", "Money Map"), ("Ask your contract", "Hybrid RAG"),
         ("Negotiation Agent", None), ("Independent Critic", None), ("Compliance", None),
         ("Performance", None), ("Safe share", "Safe Share"), ("Export", None))

def sidebar():
    with st.sidebar:
        html('<div class="nlogo">🔗 Contra<b>Duo</b></div>')
        for tab, label in ITEMS:
            nav(tab, f"s{tab}", label)
        ready = all(v == "configured" for v in check_providers().values())
        st.caption("● Models configured" if ready else "● Check model keys")
        # on phones the drawer covers the page, so close it once a destination is picked
        st.html("""<script>
if(!window.contraduoDrawer){window.contraduoDrawer=true;document.addEventListener("click",e=>{
if(window.innerWidth<=768&&e.target.closest('[data-testid="stSidebar"] .stButton button'))
setTimeout(()=>document.querySelector('[data-testid="stSidebarCollapseButton"] button')?.click(),120);},true);}
</script>""", unsafe_allow_javascript=True)
