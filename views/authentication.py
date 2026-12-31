"""Sign-in screen and the cookie that keeps a user signed in."""
import os
import streamlit as st
import retriever as store
from ui import styles
from ui.effects import intro

COOKIE = "contraduo_session"

def require_user():
    """Return the signed-in user, or draw the sign-in screen and stop."""
    user = st.session_state.get("user")
    if not user and (token := st.context.cookies.get(COOKIE)) and (user := store.session_user(token)):
        st.session_state["user"], st.session_state["token"] = user, token  # still signed in after a refresh
    if not user:
        styles.apply()
        signup = os.environ.get("ALLOW_SIGNUP", "1") == "1"
        screen = st.empty()
        with screen.container(key="signin"):
            art, panel = st.columns([1.9, 1], gap="large", vertical_alignment="center")
            with art:
                st.markdown(
                    """
                    <style>
                    @media (min-width: 901px) {
                        /* Center the globe artwork, lift it up, and make it bigger on laptop */
                        .st-key-signin [data-testid="column"]:first-child > div {
                            display: flex !important;
                            flex-direction: column !important;
                            align-items: center !important;
                            justify-content: center !important;
                            margin-top: -45px !important;
                            overflow: visible !important;
                        }
                        .st-key-signin [data-testid="column"]:first-child svg,
                        .st-key-signin [data-testid="column"]:first-child img,
                        .st-key-signin [data-testid="column"]:first-child iframe {
                            margin-left: auto !important;
                            margin-right: auto !important;
                            transform: scale(1.22) !important;
                            transform-origin: center center !important;
                        }
                    }
                    </style>
                    """,
                    unsafe_allow_html=True,
                )
                styles.signin_art()
            with panel:
                with st.form("auth"):
                    st.markdown('<h3>Sign in to ContraDuo</h3><p class="mute">Your AI partner for contract intelligence.</p>', unsafe_allow_html=True)
                    name = st.text_input("Username", placeholder="Enter your username", icon=":material/person:", autocomplete="username")
                    password = st.text_input("Password", type="password", placeholder="Enter your password", icon=":material/lock:",
                                             autocomplete="current-password")
                    remember = st.checkbox("Remember me", value=True)
                    sign_in = st.form_submit_button("Sign in", type="primary", width="stretch")
                    st.markdown('<p class="mute si-new">New to ContraDuo? Enter a username and a password of 10+ characters above.</p>', unsafe_allow_html=True)
                    create = st.form_submit_button("Create account", disabled=not signup, width="stretch")
                if create:
                    if error := store.register(name, password):
                        st.error(error)
                    else:
                        st.success("Account created. Sign in.")
                if sign_in:
                    if found := store.login(name, password):
                        st.session_state["user"] = found
                        st.session_state["token"] = store.start_session(found)
                        st.session_state["remember"] = remember
                        st.session_state["intro"] = True  # play the intro on the next run
                        screen.empty()  # take the form off the page before the dashboard loads
                        st.rerun()
                    st.error("Wrong username or password, or the account is locked for a few minutes.")
        st.stop()
    return user

def keep_signed_in():
    if st.session_state.pop("intro", False):
        st.html(intro(), unsafe_allow_javascript=True)
    if (token := st.session_state.get("token")) and st.context.cookies.get(COOKIE) != token:
        # without "Remember me" the cookie has no Max-Age, so it ends with the browser session
        age = f"; Max-Age={store.SESSION_DAYS * 86400}" if st.session_state.get("remember", True) else ""
        st.html(f'<script>document.cookie="{COOKIE}={token}{age}; Path=/; SameSite=Strict"'
                '+(location.protocol==="https:"?"; Secure":"")</script>', unsafe_allow_javascript=True)
