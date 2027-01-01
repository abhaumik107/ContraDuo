"""Small shared presentation helpers. Dynamic text is HTML-escaped."""
from datetime import datetime
from html import escape
from ui.styles import COLORS
import retriever as store
import streamlit as st

STAGES = {"ingest": "PDF ingestion", "extract": "Clause extraction", "research": "Hybrid RAG",
          "negotiate": "Negotiation", "critic": "Critic", "human": "Human review", "finalise": "Export"}

def html(s):
    st.markdown(s, unsafe_allow_html=True)

ICONS = {"ingest": "📄", "extract": "✂️", "research": "🔎", "negotiate": "🤝", "critic": "🧐", "human": "🧑‍⚖️", "finalise": "📦"}

def cards(items):
    palette = ["#ffe27a", "#f7f4ec", "#f7f4ec", "#2dffb3"]
    for i, (col, (label, value)) in enumerate(zip(st.columns(len(items)), items)):
        color = COLORS.get(label.split()[0], palette[i % 4])  # risk cards keep their risk colour
        shown = f"<b>{escape(str(value))}</b>"
        if str(value).endswith("/10"):  # a risk score is drawn as a dial
            shown = f'<div class="gauge" style="--v:{int(str(value)[:-3]) * 10}">{shown}</div>'
        col.markdown(f'<div class="card" style="--c:{color}"><span class="mute">{escape(label)}</span>{shown}</div>', unsafe_allow_html=True)

def badge(text, color="#f7f4ec"):
    return f'<span class="badge" style="color:{color}">{escape(str(text))}</span>'

# ---- Dashboard shell and overview: display only ----
TABS = ["Overview", "New contract", "Clause review", "Constellation", "Money map",
        "Compliance", "Ask your contract", "Safe share", "Performance", "Export",
        "Negotiation Agent", "Independent Critic", "Library", "Discover",
        "Your Deal, Decoded", "Financial Simulator", "Fairness Check", "Fine Print Detector"]

NAV_ICONS = dict(zip(TABS, ["home", "description", "fact_check", "hub", "payments", "rule", "chat", "shield", "monitoring", "download", "handshake", "balance", "folder", "explore",
                           "description", "payments", "balance", "search"]))

def go(tab):
    st.session_state["nav"] = tab

def nav(tab, key, label=None):
    st.button(label or tab, key=key, icon=f":material/{NAV_ICONS[tab]}:", on_click=go, args=(tab,), width="stretch",
              type="primary" if st.session_state.get("nav", TABS[0]) == tab else "secondary")

@st.cache_resource
def _states():
    """Saved review states kept in memory: user -> {thread id: (version, values)}."""
    return {}

def _versions(graph, tids):
    """One cheap query telling which reviews changed. Empty if the checkpointer is not SQLite."""
    saver = getattr(graph, "checkpointer", None)
    if not tids or not hasattr(saver, "cursor"):
        return {}
    marks = ",".join("?" * len(tids))
    with saver.cursor(transaction=False) as cur:
        cur.execute(f"select thread_id, max(checkpoint_id) from checkpoints where checkpoint_ns='' and thread_id in ({marks}) group by thread_id", tids)
        latest = dict(cur.fetchall())
        cur.execute(f"select thread_id, count(*) from writes where checkpoint_ns='' and thread_id in ({marks}) group by thread_id", tids)
        writes = dict(cur.fetchall())
    return {t: (c, writes.get(t, 0)) for t, c in latest.items()}

def reviews(graph, user):
    created = dict(store._run("select tid, created from reviews where owner=?", (user,)))
    tids = store.reviews(user)
    cache, kept, versions, out = _states().get(user, {}), {}, _versions(graph, tids), []
    for i in tids:
        version, saved = versions.get(i), cache.get(i)
        if version is None or saved is None or saved[0] != version:  # new or changed: load it again
            saved = (version, graph.get_state({"configurable": {"thread_id": i}}).values)
        kept[i] = saved
        out.append((i, saved[1], created[i]))
    _states()[user] = kept  # deleted reviews are dropped from memory here
    return out

def open_review(tid):
    st.query_params["review"] = tid
    go("Clause review")

def empty(icon, title, text):
    return f'<div class="empty fill"><span>{icon}</span><b>{title}</b><br>{text}</div>'

def ago(t):
    m = max(0, int((datetime.now().timestamp() - t) // 60))
    return f"{m}m ago" if m < 60 else f"{m // 60}h ago" if m < 1440 else f"{m // 1440}d ago"
