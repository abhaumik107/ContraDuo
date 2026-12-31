"""Visible, responsive ContraDuo sidebar navigation.

The old sidebar used a full-height artwork with menu labels baked into the image
and transparent Streamlit buttons positioned over those labels. That made the
navigation dependent on the artwork and prevented new destinations from appearing.
This version uses real, visible buttons over a decorative background.
"""
from pathlib import Path

import streamlit as st

from llm_config import check_providers
from ui.common import nav

# (internal tab name, visible label)
GROUPS = (
    ("START", (
        ("Overview", "Overview"),
        ("New contract", "Agreements"),
    )),
    ("UNDERSTAND YOUR AGREEMENT", (
        ("Your Deal, Decoded", "Your Deal, Decoded"),
        ("Fine Print Detector", "Fine Print Detector"),
        ("Fairness Check", "Fairness Check"),
        ("Constellation", "Contract Universe"),
    )),
    ("MONEY & DECISIONS", (
        ("Financial Simulator", "Financial Simulator"),
        ("Negotiation Agent", "Negotiation Agent"),
    )),
    ("AI WORKSPACE", (
        ("Clause review", "Clause Review"),
        ("Independent Critic", "Independent Critic"),
        ("Ask your contract", "Ask your contract"),
        ("Compliance", "Compliance"),
    )),
    ("MANAGE", (
        ("Performance", "Reports & Performance"),
        ("Safe share", "Safe Share"),
        ("Export", "Export"),
    )),
)

CSS = r"""
<style>
section[data-testid="stSidebar"] {
  min-width: min(292px, 86vw) !important;
  width: min(292px, 86vw) !important;
  max-width: min(292px, 86vw) !important;
  background-color: #070820 !important;
  background-image:
    linear-gradient(180deg, rgba(4,7,28,.20), rgba(4,7,28,.58) 22%, rgba(4,7,28,.72) 78%, rgba(4,7,28,.18)),
    url("data:image/png;base64,__SIDEBAR_ART__") !important;
  background-position: center center !important;
  background-size: 100% 100% !important;
  background-repeat: no-repeat !important;
  border-right: 1px solid rgba(64,220,255,.42) !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
  background: transparent !important;
  overflow-y: auto !important;
  padding: 12px 13px 18px !important;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
  margin-bottom: 0 !important;
}
section[data-testid="stSidebar"] .sb-brand {
  padding: 8px 8px 5px;
  margin: 0 0 9px;
  color: #f5eaff;
  font-weight: 850;
  font-size: 22px;
  letter-spacing: -.5px;
  text-shadow: 0 0 14px #b34cff;
}
section[data-testid="stSidebar"] .sb-brand span {
  color: #d88cff;
}
section[data-testid="stSidebar"] .sb-sub {
  color: #8feeff;
  font-size: 9px;
  letter-spacing: 2.1px;
  padding: 0 9px 8px;
}
section[data-testid="stSidebar"] .sb-group {
  color: #65dcf7;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 1.55px;
  padding: 12px 7px 5px;
  text-shadow: 0 0 9px #13bde8;
}
section[data-testid="stSidebar"] .stButton {
  margin: 0 !important;
  padding: 0 !important;
}
section[data-testid="stSidebar"] .stButton > button {
  width: 100% !important;
  min-height: 37px !important;
  height: auto !important;
  padding: 7px 10px !important;
  margin: 2px 0 !important;
  border-radius: 10px !important;
  border: 1px solid rgba(112,145,220,.25) !important;
  background: rgba(8,13,43,.78) !important;
  color: #f3f1ff !important;
  box-shadow: inset 0 0 12px rgba(74,65,150,.10) !important;
  text-align: left !important;
  transition: border-color .2s ease, background .2s ease, box-shadow .2s ease, transform .2s ease !important;
}
section[data-testid="stSidebar"] .stButton > button p,
section[data-testid="stSidebar"] .stButton > button span {
  color: inherit !important;
  opacity: 1 !important;
  font-size: 12px !important;
  font-weight: 600 !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
  border-color: #42dcff !important;
  background: linear-gradient(100deg, rgba(24,112,165,.42), rgba(105,43,161,.40)) !important;
  box-shadow: 0 0 13px rgba(35,209,255,.25), inset 0 0 12px rgba(181,72,255,.15) !important;
  transform: translateX(2px);
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"],
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
  border: 1px solid #ec74ff !important;
  background: linear-gradient(100deg, rgba(104,39,199,.88), rgba(19,93,157,.82)) !important;
  color: #fff !important;
  box-shadow: 0 0 15px rgba(201,66,255,.55), inset 0 0 13px rgba(75,221,255,.15) !important;
}
section[data-testid="stSidebar"] .sb-foot {
  color: rgba(190,207,255,.72);
  font-size: 9px;
  padding: 14px 8px 4px;
  letter-spacing: .3px;
}
@media (max-width: 768px) {
  section[data-testid="stSidebar"] { width: min(300px, 88vw) !important; }
  section[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding: 10px 12px 16px !important; }
  section[data-testid="stSidebar"] .stButton > button { min-height: 40px !important; }
}
@media (prefers-reduced-motion: reduce) {
  section[data-testid="stSidebar"] .stButton > button { transition: none !important; }
}
</style>
"""

def sidebar():
    art_path = Path(__file__).resolve().parent.parent / "assets" / "sidebar_frame.png"
    art_b64 = ""
    if art_path.exists():
        art_b64 = __import__("base64").b64encode(art_path.read_bytes()).decode("ascii")
    st.markdown(CSS.replace("__SIDEBAR_ART__", art_b64), unsafe_allow_html=True)

    with st.sidebar:
        st.markdown(
            '<div class="sb-brand">◈ Contra<span>Duo</span></div>'
            '<div class="sb-sub">AI CONTRACT INTELLIGENCE</div>',
            unsafe_allow_html=True,
        )
        for heading, items in GROUPS:
            st.markdown(f'<div class="sb-group">{heading}</div>', unsafe_allow_html=True)
            for target, label in items:
                nav(target, f"sidebar_{target.lower().replace(' ', '_')}", label=label)

        try:
            providers = check_providers()
            if not all(value == "configured" for value in providers.values()):
                st.markdown('<div class="sb-foot">● Some model providers need configuration</div>', unsafe_allow_html=True)
        except Exception:
            pass
