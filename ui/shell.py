"""Page shell: styles, sidebar, top bar and overview header."""
from ui.dashboard import nebula_overview, theme
import ui.styles as styles
from ui.common import TABS
from ui.common import go
from ui.common import html
from ui.common import open_review
from ui.common import reviews
from ui.dashboard import GUIDE
from ui.effects import backdrop
from ui.effects import dissolve
from ui.effects import portal
from ui.effects import ticker
from ui.help_panel import help_panel
from ui.hero import hero_banner
from ui.sidebar import sidebar
from ui.theme import BG_FX
from ui.theme import COMPACT
from ui.theme import CYBER_CSS
from ui.theme import DASH_CSS
from ui.theme import DEPTH_CSS
from ui.theme import EXTRA
from ui.theme import FINAL
from ui.theme import GLASS_CSS
from ui.theme import HEAD_CSS
from ui.theme import HUD_CSS
from ui.theme import LAYOUT
from ui.theme import LUXE_CSS
from ui.theme import MOBILE
from ui.theme import ROWS_CSS
from ui.theme import SHOW_CSS
from ui.theme import TOPBAR_CSS
from ui.theme import VISUALS
from ui.theme import WOW_CSS
from ui.theme import WOW_JS
from ui.effects import FX_CSS, FX_JS, PORTAL_SECONDS, PORTAL_SKIP_JS, overview_portal
import retriever as store
import streamlit as st
import time

def shell(graph, user):
    tab = st.session_state.get("nav", TABS[0])
    changed = st.session_state.get("seen_tab", tab) != tab
    st.session_state["seen_tab"] = tab
    if changed:
        st.session_state["bursts"] = st.session_state.get("bursts", 0) + 1
        st.session_state["portal_at"] = time.time() if tab == "Overview" else 0
    # the portal goes first, so the dashboard is never seen before it
    with st.container(key="fxportal"):
        # kept through any quick rerun, so it is not cut off half way
        if tab == "Overview" and time.time() - st.session_state.get("portal_at", 0) < PORTAL_SECONDS:
            html(overview_portal(st.session_state["bursts"]))
            st.html(PORTAL_SKIP_JS, unsafe_allow_javascript=True)
    for css in (styles.CSS, EXTRA, DASH_CSS, styles.HOLO, LAYOUT, VISUALS, FINAL):
        html(css)
    html(backdrop())
    with st.container(key="fxlayer"):
        html(SHOW_CSS)
        html(WOW_CSS)
        st.html(WOW_JS, unsafe_allow_javascript=True)
        if changed:
            html(dissolve(st.session_state["bursts"]))
    past = reviews(graph, user)
    sidebar()
    with st.container(key="topbar"):
        brand, bell, me, helper = st.columns([9, .8, .8, .8], vertical_alignment="center")
    brand.markdown('<div class="mbrand"><b class="tri">ContraDuo</b></div>', unsafe_allow_html=True)
    open_items = [(i, v) for i, v, _ in past if not v.get("docx")]
    with bell.popover("🔔"):
        st.write("Unfinished reviews" if open_items else "Nothing waiting for you.")
        for i, v in open_items[:8]:
            st.button(v.get("name", "Unnamed"), key=f"bell{i}", on_click=open_review, args=(i,))
    with me.popover(user[:2].upper()):
        st.write(f"Signed in as **{user}**")
        if st.button("Sign out"):
            if token := st.session_state.get("token"):
                store.end_session(token)  # the old cookie stops working
            st.session_state.clear()
            st.query_params.clear()
            st.rerun()
    help_panel(helper)
    # Streamlit's invisible header lies over the top of the page and was swallowing clicks
    html('<style>header[data-testid="stHeader"],header[data-testid="stHeader"] *{pointer-events:none!important}'
         'header [data-testid="stExpandSidebarButton"],header [data-testid="stExpandSidebarButton"] *{pointer-events:auto!important}</style>')
    if st.session_state.get("nav", TABS[0]) == "Overview":
        # bell and profile sit on the banner's right edge, so the banner starts at the top
        html('<style>.stApp .stMain .block-container{padding-top:.4rem!important}'
             '[data-testid="stMain"] [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"]>style:first-child){position:absolute}'
             '@media(min-width:901px){.stApp .st-key-topbar{position:absolute;top:1.4rem;right:.3rem;width:46px!important;z-index:20}'
             '.stApp .stMain .st-key-banner{width:calc(100% - 50px)!important;margin-left:0!important;margin-right:auto!important;align-self:flex-start!important}'
             '.st-key-topbar [data-testid="stHorizontalBlock"]{flex-direction:column;gap:.5rem}'
             '.st-key-topbar [data-testid="stColumn"]{width:100%!important;min-width:0!important;flex:none!important}'
             '.st-key-topbar [data-testid="stColumn"]:first-child{display:none}}</style>')
    html(TOPBAR_CSS)
    if st.session_state.get("nav", TABS[0]) != "Overview":  # bell and profile belong to Overview only
        html('<style>.stApp .stMain .st-key-topbar{display:none!important}</style>')
    if open_items:  # count badge on the bell
        html('<style>.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(2) button::after{content:"%d";position:absolute;'
             'top:-6px;right:-6px;box-sizing:border-box;min-width:21px;height:21px;padding:0 4px;border-radius:999px;font:800 11px/1 system-ui;display:flex;align-items:center;justify-content:center;'
             'color:#fff;background:#ff4f6d;border:2px solid #07142b;box-shadow:0 0 10px #ff4f6d}</style>' % min(len(open_items), 99))
    top_area = st.container()
    theme()  # last, so it wins over the older layers
    if st.session_state.get("nav", TABS[0]) == "Overview":
        with top_area:
            nebula_overview(past)
    return past
