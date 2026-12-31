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
    # Artwork is embedded directly in this file; no separate asset is required.
    st.markdown(CSS, unsafe_allow_html=True)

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
