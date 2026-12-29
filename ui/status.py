"""Read-only system status checks."""
from importlib.util import find_spec
from llm_config import check_providers
from retriever import ROOT
from ui.common import html
import hashlib
import retriever as store
import sqlite3

OK, WAIT, BAD = "#2ef2d0", "#e8bd63", "#ff5c74"

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

def embedding_status():
    """Looks only at memory and the local cache. Never downloads or loads the model."""
    if store.model.cache_info().currsize:
        return "Loaded", OK
    # find_spec checks that the package is installed without importing it (the import loads PyTorch and is slow)
    if find_spec("sentence_transformers") is None:
        return "Not installed", BAD
    try:
        from huggingface_hub import try_to_load_from_cache
        found = isinstance(try_to_load_from_cache(EMBED_MODEL, "model.safetensors"), str)
    except ImportError:
        return "Not installed", BAD
    return ("Downloaded", OK) if found else ("Not cached", WAIT)

def rag_status():
    """Read-only check of the playbook index. It does not build it."""
    try:
        with sqlite3.connect(":memory:") as db:
            db.execute("create virtual table t using fts5(x)")
        raw = (ROOT / "playbook_data.json").read_bytes()
    except (sqlite3.Error, OSError):
        return "Unavailable", BAD
    path = (store.DATA / "kb.db").resolve()
    if not path.exists():
        return "Not built", WAIT
    try:
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            saved = db.execute("select hash from info").fetchone()
            count = db.execute("select count(*) from fts").fetchone()[0]
        finally:
            db.close()
    except sqlite3.Error:
        return "Unreadable", BAD
    if saved != (hashlib.sha256(raw).hexdigest(),) or not count:
        return "Needs rebuild", WAIT
    return "Indexed", OK

def database_status():
    try:
        store._run("select count(*) from users")
        return "Connected", OK
    except (sqlite3.Error, OSError):
        return "Unavailable", BAD

def statuses(past):
    providers = [n for n, v in check_providers().items() if v == "configured"]
    llm = ("Configured", OK) if providers else ("Keys missing", BAD)
    embed, rag, database = embedding_status(), rag_status(), database_status()
    if BAD in (embed[1], rag[1]):
        hybrid = ("Unavailable", BAD)
    elif embed[1] == rag[1] == OK:
        hybrid = ("Ready", OK)
    else:
        hybrid = ("On first use", WAIT)
    waiting = sum(bool(v.get("clauses")) and not v.get("docx") for _, v, _ in past)
    human = (f"{waiting} open", WAIT) if waiting else ("Ready", OK)
    return {"hybrid": hybrid, "llm": llm, "human": human, "embed": embed, "rag": rag, "db": database}

def system_mini(past):
    now = statuses(past)
    rows = "".join(
        f'<div class="sysrow" style="--s:{now[k][1]}"><i>{icon}</i><div><b>{name}</b><small>{role}</small></div><em>{now[k][0]}</em></div>'
        for name, role, icon, k in (("LLM", "Gemini / Groq", "✦", "llm"), ("Embeddings", "SBERT", "◈", "embed"),
                                    ("RAG", "FTS5 + Embeddings", "⌕", "rag"), ("Database", "SQLite", "▤", "db")))
    html(f'<div class="sysbox"><h4>System Intelligence</h4>{rows}</div>')
