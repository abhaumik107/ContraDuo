import hashlib, hmac, io, json, os, re, secrets, sqlite3, time
from contextlib import closing
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path
import numpy as np
from pypdf import PdfReader
import performance

ROOT = Path(__file__).parent
DATA = Path(os.environ.get("CONTRACTIQ_DATA") or ROOT / "data")

MIN_SIMILARITY, SIMILARITY_MARGIN = 0.25, 0.25  # floor, and how far below the best match is still relevant

@lru_cache(1)
def model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def embed(texts):
    with performance.span("embedding", "embed"):
        return np.asarray(model().encode(texts, batch_size=32, normalize_embeddings=True), dtype=np.float32)

class Retriever:
    def __init__(self):
        DATA.mkdir(parents=True, exist_ok=True)
        raw = (ROOT / "playbook_data.json").read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        self.path = DATA / "kb.db"
        with closing(sqlite3.connect(self.path)) as db:
            self._load(db, raw, digest)
            self.rows = db.execute("select id, meta, vec from kb").fetchall()

    def _load(self, db, raw, digest):
        db.executescript("""create table if not exists kb(id text primary key, meta text, vec blob);
            create virtual table if not exists fts using fts5(id unindexed, body);
            create table if not exists info(hash text);""")
        if db.execute("select hash from info").fetchone() != (digest,):
            items = json.loads(raw)
            body = [" ".join(str(e[k]) for k in ("category", "source_title", "standard_position", "red_flag_rules")) for e in items]
            with db:
                for t in ("kb", "fts", "info"):
                    db.execute(f"delete from {t}")
                for e, b, v in zip(items, body, embed(body)):
                    db.execute("insert into kb values(?,?,?)", (e["source_id"], json.dumps(e), v.tobytes()))
                    db.execute("insert into fts values(?,?)", (e["source_id"], b))
                db.execute("insert into info values(?)", (digest,))

    def search_many(self, texts, k=5):
        out = []
        for text, vec in zip(texts, embed(texts)):
            with performance.span("retrieval", "search"):
                out.append(self.search(text, k, vec))
        return out

    def search(self, text, k=5, vec=None):
        vec = embed([text])[0] if vec is None else vec
        with closing(sqlite3.connect(self.path)) as db:
            rows = self.rows
            sims = np.stack([np.frombuffer(r[2], np.float32) for r in rows]) @ vec
            sim = {r[0]: float(s) for r, s in zip(rows, sims)}
            score = {i: 1 / (60 + n) for n, i in enumerate(sorted(sim, key=sim.get, reverse=True), 1)}
            words = set(re.findall(r"[a-z]{4,}", text.lower())) - {"shall", "this", "that", "with", "party", "agreement", "such", "will"}
            if words:
                q = " OR ".join(f'"{w}"' for w in words)
                for n, (i,) in enumerate(db.execute("select id from fts where fts match ? order by rank", (q,)), 1):
                    score[i] += 1 / (60 + n)
            meta = {r[0]: json.loads(r[1]) for r in rows}
            # drop weak matches before taking the top k, so they cannot crowd out relevant ones
            floor = max(MIN_SIMILARITY, max(sim.values()) - SIMILARITY_MARGIN)
            top = [i for i in sorted(score, key=score.get, reverse=True) if sim[i] >= floor][:k]
            return [meta[i] | {"similarity": round(sim[i], 2)} for i in top]

# ---- Saved users, documents, reviews and chat. Every query is filtered by owner ----
owner_var: ContextVar[str] = ContextVar("owner", default="")  # scopes the LLM cache

SCHEMA = """
pragma journal_mode=wal;
create table if not exists users(name text primary key, salt blob, hash blob, fails int default 0, locked real default 0);
create table if not exists docs(owner text, id text, name text, empty_pages int, created real, primary key(owner, id));
create table if not exists sections(owner text, doc text, n int, body text, primary key(owner, doc, n));
create table if not exists chunks(owner text, doc text, n int, section int, body text, vec blob, primary key(owner, doc, n));
create table if not exists reviews(tid text primary key, owner text, doc text, role text, stance text, created real);
create table if not exists chat(id integer primary key, owner text, doc text, role text, body text);
create table if not exists cache(owner text, key text, reply text, primary key(owner, key));
create table if not exists logins(hash text primary key, owner text, expires real);
"""

_ready = set()  # database files whose tables are already set up in this process

def _run(sql, args=(), many=False):
    path = DATA / "app.db"
    fresh = path not in _ready or not path.exists()
    if fresh:
        DATA.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=30)) as db:
        if fresh:  # schema setup is needed once, not before every query
            db.executescript(SCHEMA)
            _ready.add(path)
        with db:
            cur = db.executemany(sql, args) if many else db.execute(sql, args)
            return cur.fetchall()

# accounts
def _hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)

def register(name, password):
    name = name.strip().lower()
    if len(name) < 3 or len(password) < 10:
        return "Use a username of 3+ characters and a password of 10+ characters."
    salt = os.urandom(16)
    try:
        _run("insert into users(name, salt, hash) values(?,?,?)", (name, salt, _hash(password, salt)))
    except sqlite3.IntegrityError:
        return "That username is taken."
    return None

def login(name, password):
    name = name.strip().lower()
    rows = _run("select salt, hash, fails, locked from users where name=?", (name,))
    if not rows or rows[0][3] > time.time():
        return None
    salt, saved, fails, _ = rows[0]
    if hmac.compare_digest(saved, _hash(password, salt)):
        _run("update users set fails=0 where name=?", (name,))
        return name
    fails += 1  # five wrong passwords lock the account for five minutes
    _run("update users set fails=?, locked=? where name=?",
         (fails % 5, time.time() + 300 if fails >= 5 else 0, name))
    return None

# sign-in kept across page refreshes; only a hash of each token is stored
SESSION_DAYS = 7

def _digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def start_session(name):
    token = secrets.token_urlsafe(32)
    _run("delete from logins where expires < ?", (time.time(),))
    _run("insert into logins values(?,?,?)", (_digest(token), name, time.time() + SESSION_DAYS * 86400))
    return token

def session_user(token):
    rows = _run("select owner from logins where hash=? and expires>?", (_digest(token), time.time()))
    return rows[0][0] if rows else None

def end_session(token):
    _run("delete from logins where hash=?", (_digest(token),))

# documents
def has_doc(owner, doc):
    return bool(_run("select 1 from docs where owner=? and id=?", (owner, doc)))

def save_doc(owner, doc, name, sections, chunks, vecs, empty_pages):
    _run("insert or replace into sections values(?,?,?,?)", [(owner, doc, n, t) for n, t in enumerate(sections)], many=True)
    _run("insert or replace into chunks values(?,?,?,?,?,?)",
         [(owner, doc, n, s, t, v.tobytes()) for n, ((s, t), v) in enumerate(zip(chunks, vecs))], many=True)
    # written last: a half-saved document never shows up as saved
    _run("insert or replace into docs values(?,?,?,?,?)", (owner, doc, name, empty_pages, time.time()))

def docs(owner):
    return _run("select id, name, empty_pages from docs where owner=? order by created desc", (owner,))

def sections(owner, doc):
    return [r[0] for r in _run("select body from sections where owner=? and doc=? order by n", (owner, doc))]

def chunks(owner, doc):
    rows = _run("select section, body, vec from chunks where owner=? and doc=? order by n", (owner, doc))
    return [(s, t, np.frombuffer(v, np.float32)) for s, t, v in rows]

# reviews and chat
def add_review(tid, owner, doc, role, stance):
    _run("insert into reviews values(?,?,?,?,?,?)", (tid, owner, doc, role, stance, time.time()))

def find_review(owner, doc, role, stance):
    rows = _run("select tid from reviews where owner=? and doc=? and role=? and stance=? order by created desc limit 1",
                (owner, doc, role, stance))
    return rows[0][0] if rows else None

def owns(owner, tid):
    return bool(_run("select 1 from reviews where tid=? and owner=?", (tid, owner)))

def review_info(owner, tid):
    """(document, role, stance) of a saved review, or None."""
    rows = _run("select doc, role, stance from reviews where tid=? and owner=?", (tid, owner))
    return rows[0] if rows else None

def reviews(owner, limit=50):
    return [r[0] for r in _run("select tid from reviews where owner=? order by created desc limit ?", (owner, limit))]

def add_chat(owner, doc, role, body):
    _run("insert into chat(owner, doc, role, body) values(?,?,?,?)", (owner, doc, role, body))

def chat(owner, doc):
    return _run("select role, body from chat where owner=? and doc=? order by id", (owner, doc))

def delete_doc(owner, doc):
    """Remove the document and its chat. Returns review ids so the caller can delete their checkpoints."""
    tids = [r[0] for r in _run("select tid from reviews where owner=? and doc=?", (owner, doc))]
    for table, column in (("sections", "doc"), ("chunks", "doc"), ("chat", "doc"), ("reviews", "doc"), ("docs", "id")):
        _run(f"delete from {table} where owner=? and {column}=?", (owner, doc))
    _run("delete from cache where owner=?", (owner,))
    return tids

# LLM reply cache
def cache_get(key):
    rows = _run("select reply from cache where owner=? and key=?", (owner_var.get(), key))
    return rows[0][0] if rows else None

def cache_put(key, reply):
    _run("insert or replace into cache values(?,?,?)", (owner_var.get(), key, reply))

def cache_delete(key):
    _run("delete from cache where owner=? and key=?", (owner_var.get(), key))

# ---- PDF to sections and search chunks, processed once per user ----
MAX_PAGES, MAX_CHARS = 300, 600_000
SECTION_CHARS = 2500
CHUNK_CHARS, OVERLAP = 900, 150  # MiniLM truncates long input, so search pieces stay small
HEADING = re.compile(r"\n(?=\s*(?:\d{1,2}(?:\.\d{1,2})?\.?\s+[A-Z]|(?:ARTICLE|SECTION|CLAUSE|SCHEDULE|ANNEXURE)\s))")

def split_long(text, size):
    """Cut at a paragraph, line or sentence end where possible. Nothing is dropped."""
    pieces = []
    while len(text) > size:
        cut = size  # used when no good break point is found
        for separator in ("\n\n", "\n", ". ", " "):
            position = text.rfind(separator, size // 2, size - len(separator))
            if position != -1:
                cut = position + len(separator)
                break
        pieces.append(text[:cut].strip())
        text = text[cut:]
    pieces.append(text.strip())
    return [p for p in pieces if p]

def split_sections(text):
    return [piece for part in HEADING.split(text) if part.strip() for piece in split_long(part.strip(), SECTION_CHARS)]

def search_chunks(sections):
    step = CHUNK_CHARS - OVERLAP
    return [(n, s[i:i + CHUNK_CHARS]) for n, s in enumerate(sections) for i in range(0, max(len(s) - OVERLAP, 1), step)]

MAX_SCANNED = 40  # pages sent for OCR per document

def page_order(name):
    """Sort key that reads numbers as numbers, so page2 comes before page10."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", name)]

def from_uploads(files):
    """(name, pdf bytes, identity) from one PDF, or from photos that together make one contract."""
    if len(files) == 1 and files[0].name.lower().endswith(".pdf"):
        return files[0].name, files[0].getvalue(), None
    if any(f.name.lower().endswith(".pdf") for f in files):
        raise ValueError("Upload either one PDF, or photos of one contract, not both.")
    from PIL import Image, ImageOps
    files = sorted(files, key=lambda f: page_order(f.name))  # page order follows file names
    images = [ImageOps.exif_transpose(Image.open(f)).convert("RGB") for f in files]
    for image in images:
        image.thumbnail((2200, 2200))
    out = io.BytesIO()
    images[0].save(out, "PDF", save_all=True, append_images=images[1:])
    # identity comes from the photos, because the built PDF carries a timestamp
    return files[0].name, out.getvalue(), b"".join(hashlib.sha256(f.getvalue()).digest() for f in files)

def read_scans(owner, reader, pages):
    """Fill in pages that have no text layer. Returns how many were read."""
    blank = [i for i, t in enumerate(pages) if len(t) < 50]
    if not blank or not os.environ.get("GEMINI_API_KEY"):
        return 0
    if len(blank) > MAX_SCANNED:
        raise ValueError(f"More than {MAX_SCANNED} scanned pages. Split the contract and retry.")
    from concurrent.futures import ThreadPoolExecutor
    from contextvars import copy_context
    from pypdf import PdfWriter
    from llm_config import read_page  # imported here because llm_config imports this module
    def single(i):
        writer, out = PdfWriter(), io.BytesIO()
        writer.add_page(reader.pages[i])
        writer.write(out)
        return out.getvalue()
    owner_var.set(owner)
    parts = [single(i) for i in blank]
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(copy_context().run, read_page, p) for p in parts]
    read = 0
    for i, job in zip(blank, jobs):
        text = job.result().strip()
        if len(text) > len(pages[i]):
            pages[i], read = text, read + 1
    return read

def ingest(owner, name, pdf, identity=None):
    """Return the document id. A file this user already uploaded is not processed again."""
    doc = hashlib.sha256(identity or pdf).hexdigest()
    if has_doc(owner, doc):
        return doc
    reader = PdfReader(io.BytesIO(pdf))
    if len(reader.pages) > MAX_PAGES:
        raise ValueError(f"Contract exceeds {MAX_PAGES} pages. Split it and retry.")
    pages = [(p.extract_text() or "").strip() for p in reader.pages]
    if read_scans(owner, reader, pages):
        name += " (scanned, check figures)"
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", "\n".join(pages)).strip()
    if len(text) < 200:
        raise ValueError("No readable text found. Scans and photos need a working Gemini key, and a clear image.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"Contract exceeds {MAX_CHARS:,} characters. Split it and retry.")
    sections = split_sections(text)
    chunks = search_chunks(sections)
    save_doc(owner, doc, name, sections, chunks, embed([t for _, t in chunks]), sum(not p for p in pages))
    return doc