"""Sidebar navigation."""
import streamlit as st

from llm_config import check_providers
from ui.common import html, nav

ITEMS = (("Overview", None), ("New contract", "Agreements"), ("Clause review", "Clause Review"),
         ("Constellation", None), ("Money map", "Money Map"), ("Ask your contract", "Hybrid RAG"),
         ("Negotiation Agent", None), ("Independent Critic", None), ("Compliance", None),
         ("Performance", None), ("Safe share", "Safe Share"), ("Export", None))

from urllib.parse import quote

PATHS = ("M3 11l9-8 9 8M6 9v11h12V9M10 20v-6h4v6", "M6 3h9l4 4v14H6zM9 11h7M9 15h7", "M6 3h12v18H6zM9 8h6M9 12h6M9 16h4",
         "M12 4v6M12 10l-6 7M12 10l6 7M12 3h.1M5 19h.1M19 19h.1", "M3 9l9-6 9 6v11H3zM3 10l9 6 9-6", "M4 7c0-4 16-4 16 0s-16 4-16 0v10c0 4 16 4 16 0V7M4 12c0 4 16 4 16 0",
         "M4 4h16v12H9l-5 4zM8 9h8M8 12h5", "M4 5h16v11H9l-5 4zM9 10h.1M12 10h.1M15 10h.1", "M3 6h6l2 3h10v11H3zM9 14h6",
         "M3 12h4l3-7 4 14 3-7h4", "M20 12a8 8 0 1 1-8-8M9 12l3 3 8-9", "M12 3v12M7 10l5 5 5-5M5 20h14")

def svg(body, box="0 0 24 24"):
    return 'url("data:image/svg+xml,' + quote(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{box}'>{body}</svg>") + '")'

def style():
    side = 'html body .stApp.stApp.stApp.stApp.stApp.stApp [data-testid="stSidebar"]'
    doc = svg("<g fill='none'><ellipse cx='100' cy='140' rx='92' ry='24' stroke='#3fd2ff' stroke-width='3'/><ellipse cx='100' cy='134' rx='66' ry='16' fill='#5b2fe055' stroke='#c45cff' stroke-width='3'/>"
              "<path d='M76 22l60 8-14 96-60-10z' fill='#2450d8cc' stroke='#9fe0ff' stroke-width='2'/><path d='M82 46l40 6M80 60l40 6M77 76l40 6M75 92l28 4' stroke='#fff' stroke-width='3'/>"
              "<ellipse cx='100' cy='86' rx='82' ry='20' stroke='#ff4fd8' stroke-width='2' transform='rotate(-6 100 86)'/></g>", "0 0 200 170")
    css = [f"""{side}{{background:#0b0930!important;border-right:1px solid #7b4dff88}}
{side} [data-testid="stSidebarContent"]{{background:{doc} center bottom/92% auto no-repeat,radial-gradient(ellipse 120px 60px at 50% 135px,#2b6bffaa,#3a1a9a66 60%,transparent 75%),#0b0930!important;box-shadow:inset 0 0 0 2px #6d36ff88,inset 0 0 22px #6d36ff66;border-radius:18px}}
{side} [data-testid="stSidebarUserContent"]{{padding-bottom:170px}}
{side} .nlogo{{text-align:center;font:800 1.55rem Poppins,system-ui;color:#fff;padding-bottom:1.6rem}} {side} .nlogo b{{color:#d56bff}}
{side} .nlogo small{{display:block;font:600 .55rem system-ui;letter-spacing:.14em;color:#6fd8ff;margin-top:.5rem}}
{side} .st-key-navpanel{{border:1px solid #6d4dff77;border-radius:18px;padding:.5rem;gap:.2rem;background:#100c3a99}}
{side} .st-key-navpanel button{{width:100%;min-height:2.8rem;justify-content:flex-start;gap:.9rem;padding:.2rem .5rem;border:1px solid transparent!important;border-radius:14px!important;background:transparent!important;box-shadow:none!important}}
{side} .st-key-navpanel button>div{{justify-content:flex-start}}
{side} .st-key-navpanel button p{{font:600 .92rem Poppins,system-ui!important;color:#fff!important}}
{side} .st-key-navpanel button::before{{content:"";flex:none;width:2.1rem;height:2.1rem;border-radius:50%;border:1px solid #8a55ff;background:center/55% no-repeat,#241668;box-shadow:0 0 8px #7b4dff88}}
{side} .st-key-navpanel button[kind="primary"]{{border-color:#d9a0ff!important;background:linear-gradient(90deg,#5b1fd0,#a23cff)!important;box-shadow:0 0 16px #a24bff!important}}
{side} .st-key-navpanel button[kind="primary"]::after{{content:"»";margin-left:auto;color:#fff;font-size:1.5rem}}"""]
    for (tab, _), path in zip(ITEMS, PATHS):
        key = "".join(ch if ch.isalnum() else "-" for ch in f"s{tab}")
        icon = svg(f"<path d='{path}' fill='none' stroke='#e6dcff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/>")
        css.append(f'{side} .st-key-{key} button::before{{background-image:{icon}}}')
    html(f"<style>{''.join(css)}</style>")

def sidebar():
    with st.sidebar:
        style()
        html('<div class="nlogo">🔗 Contra<b>Duo</b><small>AI CONTRACT INTELLIGENCE PLATFORM</small></div>')
        with st.container(key="navpanel"):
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
