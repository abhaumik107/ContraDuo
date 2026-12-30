"""Money map, Compliance, Ask your contract, Safe share and Performance."""
import base64
import json
import math
import os
import re
import streamlit as st
import streamlit.components.v1 as components
import retriever as store
import ui
from analysis.checklist import TYPES, check
from analysis.money_map import money_map
from llm_config import find_names, mask
from rag.qa import answer
from views import legal_compliance

from html import escape

DECK_CSS = """<style>
.deck{display:grid;gap:.7rem;margin:.4rem 0 .8rem;min-width:0}
.deck h3{margin:0;padding:0;font-size:clamp(1.5rem,4vw,2.1rem);width:fit-content;background:linear-gradient(90deg,#ff9933,#ffc078 30%,#fff 55%,#a8f0b8);-webkit-background-clip:text;background-clip:text;color:transparent}
.tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.6rem}.two{display:grid;grid-template-columns:1fr 1.6fr;gap:.6rem}
.box{min-width:0;padding:.8rem;border:1px solid var(--c,#2ee6f0);border-radius:14px;background:linear-gradient(150deg,color-mix(in srgb,var(--c,#2ee6f0) 18%,#071326),#050d1c);box-shadow:0 0 12px color-mix(in srgb,var(--c,#2ee6f0) 35%,transparent);overflow-wrap:anywhere}
.box>b{display:block;font-size:clamp(1rem,2.6vw,1.6rem);color:#fff}.box small{color:#b9c8df}
.trail{display:flex;gap:.5rem;overflow-x:auto;padding:1.1rem .2rem .3rem;background:linear-gradient(90deg,#8a662a,#ffd57a,#8a662a) 0 .5rem/100% 4px no-repeat}
.trail div{flex:1 0 6.5rem;text-align:center;padding:.45rem;border:1px solid #e8bd63;border-radius:10px;background:#0b1730}.trail b{display:block;color:#ffe2a1}
.donut2{display:flex;align-items:center;gap:1rem;flex-wrap:wrap;margin-top:.5rem}.donut2 i{width:7.5rem;height:7.5rem;flex:none;border-radius:50%;-webkit-mask:radial-gradient(transparent 55%,#000 56%);mask:radial-gradient(transparent 55%,#000 56%)}
.key span{display:block;font-size:.85rem}.key span::before{content:"● ";color:var(--c)}
.meter2{margin:.45rem 0;font-size:.85rem}.meter2 i{display:block;height:8px;border-radius:8px;width:var(--w);background:linear-gradient(90deg,#2ee6f0,#9d6bff)}
.ring2{width:6.2rem;aspect-ratio:1;margin:0 auto .3rem;border-radius:50%;display:grid;place-items:center;background:radial-gradient(#071326 58%,transparent 60%),conic-gradient(var(--c) var(--v),#ffffff1c 0);font-weight:800;color:#fff}
.brain{text-align:center;font-size:3rem;padding:.3rem;filter:drop-shadow(0 0 18px #2ee6f0);animation:brain 3s ease-in-out infinite alternate}
@keyframes brain{to{scale:1.12;filter:drop-shadow(0 0 28px #9d6bff)}}
@media(max-width:1024px){.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:700px){.two{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.brain{animation:none}}
.head p{margin:0;color:#b9c8df}.hub{display:grid;grid-template-columns:1fr auto 1fr;gap:1.6rem;align-items:center;padding:1.2rem;border:1px solid #2ee6f044;border-radius:18px;background:radial-gradient(circle,#123b7a88,#050d1c 65%)}
.side{display:grid;gap:1rem}.node{position:relative;padding:.6rem .9rem;border:1.5px solid var(--c);border-radius:16px;background:#0a1630;box-shadow:0 0 14px color-mix(in srgb,var(--c) 45%,transparent)}.node b{display:block;color:#fff}
.side .node::after{content:"";position:absolute;top:50%;width:1.6rem;height:2px;background:var(--c);box-shadow:0 0 8px var(--c)}.side:first-child .node::after{left:100%}.side:last-child .node::after{right:100%}
.orb{width:11rem;aspect-ratio:1;border-radius:50%;display:grid;place-content:center;text-align:center;border:2px solid #7aa8ff;background:radial-gradient(circle at 35% 30%,#2b63c9,#0a1433 70%);box-shadow:0 0 38px #4f8cff99,0 0 0 14px #4f8cff14}.orb b{display:block;font-size:1.5rem;color:#fff}
.line{display:flex;gap:.5rem;flex-wrap:wrap}.line>div{flex:1 1 8rem;text-align:center;padding:.7rem;border-top:4px solid var(--c);border-radius:10px;background:#0a1630}.line b{display:block;color:#fff}
@media(max-width:700px){.hub{grid-template-columns:1fr}.orb{margin:auto}.side .node::after{display:none}}
</style>"""

COLOURS = ("#2ee6f0", "#ff4fd8", "#e8bd63", "#9d6bff", "#2ef2a0", "#ff7a6b")

def donut(title, data, unit):
    total, at, stops, keys = sum(data.values()) or 1, 0, [], ""
    for colour, (name, value) in zip(COLOURS, data.items()):
        end = at + 100 * value / total
        stops.append(f"{colour} {at:.1f}% {end:.1f}%")
        keys += f'<span style="--c:{colour}">{escape(str(name))}: {unit}{value:,.0f} ({100 * value / total:.0f}%)</span>'
        at = end
    return f'<div class="box"><small>{title}</small><div class="donut2"><i style="background:conic-gradient({",".join(stops)})"></i><div class="key">{keys}</div></div></div>'

def meters(data):
    top = max(data.values(), default=0) or 1
    return "".join(f'<div class="meter2">{escape(str(k))}: {v:.2f}s<i style="--w:{100 * v / top:.0f}%"></i></div>' for k, v in data.items())

def ask(user):
    head("Hybrid RAG", "Retrieve, fuse, reason, answer. Answers cite sections of your contract.")
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract and run a review first.")
        return
    doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="ask_doc")
    rag_scene(store.chat(user, doc), store.sections(user, doc))
    with st.form("ask", clear_on_submit=True):
        question = st.text_input("Ask anything about this contract")
        sent = st.form_submit_button("Ask", type="primary")
    for i, (col, q) in enumerate(zip(st.columns(3), ("What are the termination conditions?", "List payment obligations", "Is there an indemnity clause?"))):
        if col.button(q, key=f"try{i}", width="stretch"):
            question, sent = q, True
    if sent and question.strip():
        try:
            with ui.working("Searching your contract…"), st.spinner("Searching your contract…"):
                answer(user, doc, question.strip())
            st.rerun()
        except Exception as e:
            st.error(str(e))
    with st.expander("Chat history"):
        for who, body in store.chat(user, doc):
            st.chat_message(who).write(body)

def money(user):
    title, pick, late = st.columns([2, 1.2, 1.2])
    with title:
        head("Money Map", "Payment flows and exposure")
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract to see its money map.")
    else:
        doc = pick.selectbox("Contract", list(mine), format_func=mine.get, key="money_doc")
        rows, unlimited = money_map(store.sections(user, doc))
        if unlimited:
            st.warning("No upper limit: this contract states unlimited liability. " + unlimited[0])
        if not rows:
            st.info("No rupee amounts (Rs., ₹ or INR) were found.")
        else:
            daily = sum(r["amount"] for r in rows if r["per_day"])
            days = late.slider("What if things run late by this many days?", 0, 180, 30) if daily else 0
            total = lambda kind: sum(r["amount"] for r in rows if r["kind"] == kind and not r["per_day"])
            payment = max((r["amount"] for r in rows if r["kind"] == "Payment"), default=0)
            exposure = daily * days + total("Penalty") + total("Damages") + total("Deposit")
            chart = {}
            for r in rows:
                chart[r["kind"]] = chart.get(r["kind"], 0) + r["amount"] * (days if r["per_day"] else 1)
            rs = lambda v: f"Rs. {v:,.0f}"
            flows = [(k, rs(v)) for k, v in chart.items()] + ([("Per day of delay", rs(daily))] if daily else [])
            money_scene(store.sections(user, doc), rows, chart, days, [("Largest payment", payment), ("Deposits", total("Deposit")),
                        ("Delay charges", daily * days), ("Amount at risk" + (" + no limit" if unlimited else ""), exposure)])
            with st.expander("All figures and their wording"):
                st.caption("At risk adds delay charges, penalties, damages and deposits. It does not know which side pays or detect caps.")
                for r in rows:
                    st.text(f"{r['kind']}: Rs. {r['amount']:,.0f}" + (" per day" if r["per_day"] else "") + f"\n{r['source']}")

def compliance(user):
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract to check it against the checklist.")
    else:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="compliance_doc")
        kind = st.selectbox("Type of contract", TYPES, key="compliance_type")
        rows = check(store.sections(user, doc), kind)
        missing = [r for r in rows if not r["hits"]]
        ui.cards([("Items checked", str(len(rows))), ("Wording found", str(len(rows) - len(missing))),
                  ("Not detected", str(len(missing)))])
        st.caption("This is a keyword search of the whole contract, with no AI call. Found wording can still be weak or "
                   "unfavourable, and different wording can be missed. It is not a legal compliance certificate.")
        for r in missing:
            st.warning(f"{r['name']}: not detected. Please check the contract.")
        for r in rows:
            if r["hits"]:
                with st.expander(f"{r['name']}: found in {len(r['hits'])} section(s)"):
                    for n, line in r["hits"][:3]:
                        st.caption(f"Section S{n}")
                        st.text(line)
        legal_compliance.render(user, doc, kind)

def safe_share(user):
    sharing = os.environ.get("SAFE_SHARE", "1") == "1"
    mine = {d: n for d, n, _ in store.docs(user)}
    st.write("Names, emails, phone numbers, PAN, Aadhaar, GSTIN, IFSC and account numbers are replaced with "
             "placeholders before text is sent to Gemini or Groq, then restored on your screen.")
    st.warning("Automatic masking can miss names, addresses and unusual formats. Scanned pages and photos are sent "
               "as images and are not masked.")
    if mine:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="safe_doc")
        text = "\n".join(store.sections(user, doc))
        safe, table = mask(text, find_names(text))
        ui.cards([("Details hidden", len(table)), ("Safe share", "On" if sharing else "Off")])
        left, right = st.columns(2)
        left.caption("Hidden on the way out")
        left.table({"Placeholder": list(table), "Your text": list(table.values())}) if table else left.info("Nothing detected.")
        right.caption("What the model receives (start of contract)")
        right.text(safe[:2500])

def performance_page(m, clauses=(), runs=()):
    if not m["total"]:
        head("Performance", "Track contract quality, system speed and agent effectiveness")
        st.info("Timings appear after a review runs.")
        return
    performance_scene(m, clauses, runs)

C = ("#2ee6f0", "#b26bff", "#ffc83d", "#2ef2a0", "#ff5c8a", "#4f8cff")

def head(title, sub):
    ui.html(DECK_CSS)
    ui.html(f'<div class="deck head"><h3>{title}</h3><p>{sub}</p></div>')

def node(name, value, c):
    return f'<div class="node" style="--c:{c}">{escape(str(name))}<b>{escape(str(value))}</b></div>'

def hub(items, label, value):
    half = (len(items) + 1) // 2
    side = lambda part, start: '<div class="side">' + "".join(node(n, v, C[(start + i) % 6]) for i, (n, v) in enumerate(part)) + '</div>'
    return f'<div class="hub">{side(items[:half], 0)}<div class="orb">📄<small>{label}</small><b>{value}</b></div>{side(items[half:], half)}</div>'

def tiles(items):
    return '<div class="tiles">' + "".join(f'<div class="box" style="--c:{C[i % 6]}"><b>{escape(str(v))}</b><small>{n}</small></div>' for i, (n, v) in enumerate(items)) + '</div>'

def line(items):
    return '<div class="line">' + "".join(f'<div style="--c:{C[i % 6]}">{escape(str(n))}<b>{escape(str(v))}</b></div>' for i, (n, v) in enumerate(items)) + '</div>'

def deck(*parts):
    ui.html('<div class="deck">' + "".join(parts) + '</div>')

def scored(clauses):
    rows = [c for c in clauses if "score" in c]
    if not rows:
        st.info("Run or open a review first.")
    return rows, sum(c["score"] for c in rows) / len(rows) if rows else 0

def negotiation_page(clauses):
    head("Negotiation Agent", "Counter-clauses drafted for the open review")
    rows, avg = scored(clauses)
    if not rows:
        return
    passed = sum(bool(c.get("approved")) for c in rows)
    deck(tiles([("Average risk", f"{avg:.1f}/10"), ("Counter-clauses", len(rows)), ("Passed critic", passed),
                ("High risk", sum(c["level"] == "High" for c in rows))]),
         line([("📄 Current offer", f"{len(rows)} clauses"), ("🤝 Counterproposal", "Drafted"),
               ("⚖️ Critic check", f"{passed} passed"), ("🚩 Your approval", "In Clause review")]))
    c = st.selectbox("Clause", sorted(rows, key=lambda c: -c["score"]), format_func=lambda c: f"{c['title']} ({c['level']})", key="neg_pick")
    left, right = st.columns(2)
    left.markdown("**Current offer**")
    left.info(c["text"])
    right.markdown("**Your proposal**")
    right.success(c["counter_clause"])
    st.chat_message("assistant").write(c["explanation"])
    st.button("Edit and approve", key="neg_go", type="primary", on_click=ui.go, args=("Clause review",))

def critic_page(clauses):
    head("Independent Critic", "A second agent that checks every draft")
    rows, avg = scored(clauses)
    if not rows:
        return
    health = round(100 - (avg - 1) * 100 / 9)
    col = {"High": "#ff5c8a", "Medium": "#ffc83d", "Low": "#2ef2a0"}
    rows = sorted(rows, key=lambda c: -c["score"])
    data = [{"t": c["title"], "l": c["level"], "s": c["score"], "x": c["text"][:220], "e": c["explanation"], "fix": c["counter_clause"],
             "v": ("Passed. " if c.get("approved") else "Not passed. ") + c.get("feedback", "")} for c in rows]
    steps = "".join(box(f'<b>{i}</b> <small>{n}</small>', C[k]) for k, (i, n) in enumerate((("📄", "Contract read"), ("🔍", f"{len(rows)} clauses analysed"), ("⚖️", "Drafts criticised"), ("✏️", "Fixes suggested"))))
    doc = "".join(f'<div class="ln n" data-i="{i}" style="--c:{col[c["level"]]}"><b>{escape(c["title"])}</b><div>{escape(c["text"][:90])}…</div></div>' for i, c in enumerate(rows))
    ring = (f'<svg viewBox="0 0 200 200" style="--h:190px"><circle class="f spin" cx="100" cy="100" r="94" fill="none" stroke="#b26bff"/>'
            f'<circle cx="100" cy="100" r="74" fill="none" stroke="#ffffff18" stroke-width="18"/><circle class="pulse" color="#2ee6f0" cx="100" cy="100" r="74" fill="none" stroke="#2ee6f0" stroke-width="18" pathLength="100" stroke-dasharray="{health} 100" transform="rotate(-90 100 100)"/>'
            f'<text x="100" y="108" fill="#fff" font-size="44" font-weight="bold">{health}</text><text x="100" y="132" fill="#aebbd8" font-size="13">health / 100</text></svg>')
    for level, c in col.items():
        n = sum(r["level"] == level for r in rows)
        ring += f'<small>{level} risk: {n}</small><div class="bar" style="--c:{c};--w:{100 * n / len(rows)}%"><i></i></div>'
    scene('<style>.ln{border-left:5px solid var(--c);background:color-mix(in srgb,var(--c) 14%,transparent);border-radius:8px;padding:8px;margin-bottom:7px;font-size:12px;color:#c5d2ee}.ln b{color:#fff;font-size:13px}.ln.on{box-shadow:0 0 14px var(--c);opacity:1}.tall{height:430px;overflow:auto}.w{grid-template-columns:1.1fr .8fr 1.3fr}@media(max-width:700px){.w{grid-template-columns:1fr}}</style>'
          + f'<div class="g k">{steps}</div><div class="g w">' + box(f'<div class="tall">{doc}</div>', "#4f8cff", "Flagged clauses (click one)") + box(f'<div class="tall">{ring}</div>', "#b26bff", "Contract health")
          + box('<div class="tall" id="d"></div>', "#2ee6f0", "Inspection") + "</div>"
          + f'<script>const D={js(data)};' + """const q=[...document.querySelectorAll('.ln')];function pick(i){const c=D[i],d=document.getElementById('d');d.textContent='';q.forEach((e,k)=>e.classList.toggle('on',k==i));
for(const [h,x,col] of [[c.t+' ('+c.l+', '+c.s+'/10)',c.x,'#4f8cff'],['Problem',c.e,'#ff5c8a'],['Suggested fix',c.fix,'#2ef2a0'],['Critic verdict',c.v,'#ffc83d']]){const b=document.createElement('div');b.className='ln';b.style.setProperty('--c',col);const s=document.createElement('b'),p=document.createElement('div');s.textContent=h;p.textContent=x;b.append(s,p);d.append(b)}}
q.forEach(e=>e.onclick=()=>pick(+e.dataset.i));pick(0)</script>""", 560)
    st.button("Apply in Clause review", key="crit_go", type="primary", on_click=ui.go, args=("Clause review",))

def svg(w, h, body):
    """Drawn as an image, so curves and animation are not stripped from the page."""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="sans-serif" text-anchor="middle">'
         '<style>.f{stroke-dasharray:10 8;animation:f 1s linear infinite}@keyframes f{to{stroke-dashoffset:-18}}'
         '@media(prefers-reduced-motion:reduce){.f{animation:none}}</style>' + body + '</svg>')
    return f'<img alt="diagram" style="width:100%;border:1px solid #2ee6f044;border-radius:18px;background:#06102a" src="data:image/svg+xml;base64,{base64.b64encode(s.encode()).decode()}">'

def curve(d, c, dot=True):
    move = f'<circle r="5" fill="#fff"><animateMotion dur="2.4s" repeatCount="indefinite" path="{d}"/></circle>' if dot else ""
    return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="10" opacity=".18"/>'
            f'<path class="f" d="{d}" fill="none" stroke="{c}" stroke-width="2.5"/>{move}')

def pill(x, y, name, value, c, w=190):
    return (f'<rect x="{x - w / 2}" y="{y - 30}" width="{w}" height="60" rx="18" fill="#0a1630" stroke="{c}" stroke-width="2"/>'
            f'<text x="{x}" y="{y - 6}" fill="#b9c8df" font-size="14">{escape(str(name))}</text>'
            f'<text x="{x}" y="{y + 18}" fill="#fff" font-size="18" font-weight="bold">{escape(str(value))}</text>')

def orb(x, y, label, value):
    rings = "".join(f'<ellipse cx="{x}" cy="{y + 82}" rx="{r}" ry="{r / 4}" fill="none" stroke="#4f8cff" opacity="{o}"/>' for r, o in ((80, .8), (115, .45), (150, .2)))
    return (rings + f'<circle cx="{x}" cy="{y}" r="78" fill="#12306b" stroke="#8fb8ff" stroke-width="3"/>'
            f'<circle cx="{x}" cy="{y}" r="90" class="f" fill="none" stroke="#b26bff"/>'
            f'<text x="{x}" y="{y - 10}" fill="#b9c8df" font-size="15">{label}</text>'
            f'<text x="{x}" y="{y + 20}" fill="#fff" font-size="23" font-weight="bold">{escape(str(value))}</text>')

def gauge(value, top, title, label):
    ends = ("#ff5c8a", "#2ef2a0") if top == 100 else ("#2ef2a0", "#ff5c8a")
    arc = "M60 190 A140 140 0 0 1 340 190"
    return svg(400, 250, '<defs><linearGradient id="g"><stop stop-color="' + ends[0] + '"/><stop offset=".5" stop-color="#ffc83d"/><stop offset="1" stop-color="' + ends[1] + '"/></linearGradient></defs>'
               f'<path d="{arc}" fill="none" stroke="#ffffff18" stroke-width="24"/>'
               f'<path d="{arc}" fill="none" stroke="url(#g)" stroke-width="24" pathLength="100" stroke-dasharray="{100 * value / top} 100"/>'
               f'<text x="200" y="165" fill="#fff" font-size="44" font-weight="bold">{value:g}</text><text x="200" y="190" fill="#b9c8df">out of {top}</text>'
               f'<text x="200" y="30" fill="#fff" font-size="18">{title}</text><text x="200" y="232" fill="#ffc83d" font-size="18">{label}</text>')

def finding(c):
    colour = {"High": "#ff5c8a", "Medium": "#ffc83d", "Low": "#2ef2a0"}[c["level"]]
    verdict = "✔ Passed critic" if c.get("approved") else "✖ Not passed"
    return (f'<div class="box" style="--c:{colour};border-left-width:6px"><b>{escape(c["title"])}</b>'
            f'<small>{c["level"]} risk, {c["score"]}/10. {verdict}</small>'
            f'<div class="meter2"><i style="--w:{c["score"] * 10}%;background:{colour}"></i></div>'
            f'<p>{escape(c["explanation"])}</p><small>Suggested fix</small><p>{escape(c["counter_clause"])}</p>'
            f'<small>Critic: {escape(c.get("feedback", "No verdict yet."))}</small></div>')

CSS = """<style>
*{box-sizing:border-box}body{margin:0;padding:6px;font-family:system-ui,sans-serif;color:#eaf2ff;background:#050a1c radial-gradient(circle at 50% 0,#22185a,transparent 60%)}
body::before{content:"";position:fixed;inset:0;pointer-events:none;background:linear-gradient(#4f8cff12 1px,transparent 1px),linear-gradient(90deg,#4f8cff12 1px,transparent 1px);background-size:34px 34px}
.g{display:grid;gap:8px;margin-bottom:8px;position:relative}.k{grid-template-columns:repeat(4,1fr)}.m{grid-template-columns:2.3fr 1fr}.t{grid-template-columns:repeat(3,1fr)}@media(min-width:701px){.g.t[style*="--x"]{grid-template-columns:1.8fr 1fr 1fr}}
.p{min-width:0;padding:8px 10px;border-radius:14px;border:1px solid var(--c,#4f8cff);background:linear-gradient(150deg,color-mix(in srgb,var(--c,#4f8cff) 17%,#0a1433cc),#060c22dd);box-shadow:0 0 14px color-mix(in srgb,var(--c,#4f8cff) 35%,transparent),inset 0 1px #fff2;transition:transform .2s}
.p:hover{transform:translateY(-2px)}h4{margin:0 0 4px;font-size:14px}.sc{max-height:150px;overflow:auto}small{color:#aebbd8}.big{display:block;font-size:20px;font-weight:800}svg{width:100%;height:auto;max-height:var(--h,none);display:block;text-anchor:middle}
.f{stroke-dasharray:9 9;animation:f 1s linear infinite}@keyframes f{to{stroke-dashoffset:-18}}
.spin{transform-box:fill-box;transform-origin:center;animation:s 40s linear infinite}@keyframes s{to{stroke-dashoffset:-600}}
.pulse{animation:u 2.4s ease-in-out infinite alternate}@keyframes u{to{filter:drop-shadow(0 0 14px currentColor)}}
.n{cursor:pointer;transition:opacity .3s}.dim{opacity:.55}.r{display:flex;justify-content:space-between;gap:8px;padding:4px 2px;border-bottom:1px solid #ffffff14;font-size:13px;cursor:pointer}
.bar{height:8px;border-radius:9px;background:#ffffff14;margin:4px 0 10px;overflow:hidden}.bar i{display:block;height:100%;background:var(--c);width:var(--w);animation:w 1.2s ease-out}@keyframes w{from{width:0}}
.wave{height:18px;margin:-4px 0 2px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='34'%3E%3Cpath d='M0 17Q50-8 100 17T200 17' fill='none' stroke='%232ee6f0' opacity='.7'/%3E%3Cpath d='M0 17Q50 40 100 17T200 17' fill='none' stroke='%23b26bff'/%3E%3C/svg%3E");animation:v 5s linear infinite}@keyframes v{to{background-position:200px 0}}
@media(max-width:700px){.k{grid-template-columns:1fr 1fr}.m,.t{grid-template-columns:1fr}.big{font-size:18px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""
# the frame grows to fit its content, so stacked phone layouts are not cut off
# shrink on desktop so a whole page fits the window; phones stack and scroll
FIT = """<script>const fit=()=>{try{const b=document.body;b.style.zoom=1;const h=b.offsetHeight;if(!h)return;
const z=parent.innerWidth>700?Math.max(.65,Math.min(1,(parent.innerHeight-90)/(h+16))):1;b.style.zoom=z;frameElement.style.height=Math.ceil((h+16)*z)+'px'}catch(e){}};
addEventListener('resize',fit);addEventListener('load',fit);setTimeout(fit,300)</script>"""

def scene(body, height):
    components.html(CSS + body + FIT, height=height, scrolling=True)

def box(inner, c="#4f8cff", title=""):
    return f'<div class="p" style="--c:{c}">' + (f"<h4>{title}</h4>" if title else "") + inner + "</div>"

def kpis(items):
    return '<div class="g k">' + "".join(box(f'<span class="big">{escape(str(v))}</span><small>{n}</small>', C[i % 6]) for i, (n, v) in enumerate(items)) + "</div>"

def flow(d, c):
    return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="9" opacity=".16"/><path class="f" d="{d}" fill="none" stroke="{c}" stroke-width="2.5"/>'
            f'<circle r="4.5" fill="#fff"><animateMotion dur="2.6s" repeatCount="indefinite" path="{d}"/></circle>')

def platform(x, y):
    return "".join(f'<ellipse class="f spin" cx="{x}" cy="{y}" rx="{r}" ry="{r / 4}" fill="none" stroke="{c}"/>' for r, c in ((75, C[0]), (110, C[5]), (145, C[1])))

def js(data):
    return json.dumps(data).replace("<", "\\u003c")

def constellation_view(user, doc, clauses, links):
    total, items, pos = len(clauses), [], {}
    for i, c in enumerate(clauses):
        angle = 2 * math.pi * i / max(total, 1) - math.pi / 2
        ring = 1 if total <= 10 or i % 2 == 0 else .66
        pos[c["id"]] = (450 + 370 * ring * math.cos(angle), 230 + 178 * ring * math.sin(angle))
        items.append({"id": c["id"], "title": c["title"], "level": c.get("level", "Low"), "text": c.get("explanation") or c["text"][:400]})
    colour = {"High": "#ff5c8a", "Medium": "#ffc83d", "Low": "#2ef2a0"}
    icons = (("terminat", "⛔"), ("pay|fee|rent", "💰"), ("liabil|indemn", "🛡️"), ("confidential", "🔒"), ("disput|arbitrat|law", "⚖️"), ("property", "©️"))
    body = platform(450, 350) + '<circle class="f spin" cx="450" cy="230" r="135" fill="none" stroke="#b26bff" opacity=".5"/>'
    body += "".join(f'<circle class="pulse" cx="{(i * 137) % 900}" cy="{(i * 89) % 490}" r="2" fill="{C[i % 6]}" color="{C[i % 6]}"/>' for i in range(40))
    for x, y in pos.values():
        body += f'<path d="M450 230L{x:.0f} {y:.0f}" stroke="#4f8cff" opacity=".25"/>'
    for l in links:
        (x1, y1), (x2, y2) = pos[l["a"]], pos[l["b"]]
        body += f'<g class="e" data-a="{escape(l["a"])}" data-b="{escape(l["b"])}">' + flow(f"M{x1:.0f} {y1:.0f}Q450 230 {x2:.0f} {y2:.0f}", "#ff5c8a" if l["kind"] == "conflicts" else "#2ee6f0") + "</g>"
    body += '<g class="pulse" color="#4f8cff"><circle cx="450" cy="230" r="88" fill="#14307a" stroke="#9cc0ff" stroke-width="3"/><text x="450" y="256" font-size="76">📄</text></g>'
    for c in clauses:
        x, y = pos[c["id"]]
        col = colour[c.get("level", "Low")]
        icon = next((i for p, i in icons if re.search(p, c["title"], re.I)), "🧩")
        body += (f'<g class="n" data-id="{escape(c["id"])}" color="{col}" transform="translate({x:.0f} {y:.0f})"><g class="pulse"><circle r="50" fill="#0b1535" stroke="{col}" stroke-width="3"/>'
                 f'<text y="3" font-size="24">{icon}</text><text y="70" fill="#fff" font-size="18" font-weight="bold">{escape(c["title"][:22])}</text></g></g>')
    share = {k: sum(c.get("level") == k for c in clauses) * 100 / max(total, 1) for k in colour}
    bar = '<div class="bar" style="height:16px;display:flex">' + "".join(f'<b style="width:{v}%;background:{colour[k]}"></b>' for k, v in share.items()) + "</div>"
    bar += " ".join(f'<small>● {k} {v:.0f}%</small>' for k, v in share.items())
    scene(f'<div class="g m">{box(f"<svg style=\'--h:390px\' viewBox=\'0 0 900 500\'>{body}</svg>", "#b26bff")}<div>{box("<div id=d class=sc></div>", "#4f8cff", "Clause details")}<div style=height:8px></div>{box("<div id=rel class=sc></div>", "#b26bff", "Related clauses")}</div></div>'
          + '<div class="g m">' + box('<div class="g t" style="margin:0;text-align:center">' + "".join(f'<div><span class="big" style="font-size:32px;color:{C[i]}">{v}</span><small>{n}</small></div>' for i, (n, v) in enumerate((("Clauses", total), ("Relationships", len(links)), ("Conflicts", sum(l["kind"] == "conflicts" for l in links))))) + "</div>", "#2ee6f0", "Graph insights")
          + box(bar, "#ffc83d", "Risk distribution") + "</div>"
          + f'<script>const N={js(items)},L={js(links)},$=s=>document.querySelectorAll(s);'
          + """const el=(t,x,p)=>{const e=document.createElement(t);e.textContent=x;p.append(e);return e};
function pick(id){const n=N.find(x=>x.id==id),rel=L.filter(l=>l.a==id||l.b==id),near=new Set(rel.flatMap(l=>[l.a,l.b])).add(id);
$('.n').forEach(g=>g.classList.toggle('dim',!near.has(g.dataset.id)));$('.e').forEach(g=>g.classList.toggle('dim',g.dataset.a!=id&&g.dataset.b!=id));
const d=document.getElementById('d'),r=document.getElementById('rel');d.textContent='';r.textContent='';
el('b',n.title,d);el('p',n.level+' risk. '+rel.length+' linked',d);el('small',n.text,d);
rel.forEach(l=>{const o=l.a==id?l.b:l.a,row=el('div','',r);row.className='r';el('span',N.find(x=>x.id==o).title+': '+l.reason,row);el('b','›',row);row.onclick=()=>pick(o)});
if(!rel.length)el('small','No links found for this clause.',r)}
$('.n').forEach(g=>g.onclick=()=>pick(g.dataset.id));if(N.length)pick(N[0].id)</script>""", 540)

def money_scene(sections, rows, chart, days, cards):
    rs = lambda v: f"Rs. {v:,.0f}"
    parties = ("Licensor", "Licensee") if re.search("licensor", " ".join(sections), re.I) else ("First party", "Second party")
    colours = dict(zip(chart, (C[3], C[1], C[2], C[0], C[4], C[5])))
    total = sum(chart.values()) or 1
    def card(x, y, title, sub, c, key=""):
        return (f'<g class="n pulse" color="{c}" data-k="{key}"><rect x="{x}" y="{y - 34}" width="210" height="68" rx="16" fill="#0b1535" stroke="{c}" stroke-width="2.5"/>'
                f'<text x="{x + 105}" y="{y - 6}" fill="#fff" font-size="18" font-weight="bold">{title}</text><text x="{x + 105}" y="{y + 19}" fill="{c}" font-size="17">{sub}</text></g>')
    body = platform(450, 330) + flow("M230 110C300 110 300 200 385 200", C[0]) + flow("M230 290C300 290 300 220 385 220", C[5])
    body += card(20, 110, parties[0], "👤 party", C[0]) + card(20, 290, parties[1], "👤 party", C[5])
    for i, (kind, value) in enumerate(chart.items()):
        y = 400 * (i + .5) / len(chart)
        body += flow(f"M515 210C600 210 590 {y:.0f} 670 {y:.0f}", colours[kind]) + card(670, y, kind, f"{rs(value)} ({100 * value / total:.0f}%)", colours[kind], kind)
    body += ('<g class="pulse" color="#4f8cff" transform="rotate(8 450 200)"><rect x="385" y="110" width="130" height="180" rx="12" fill="#14307a" stroke="#9cc0ff" stroke-width="3"/>'
             '<text x="450" y="140" fill="#fff" font-weight="bold">CONTRACT</text>' + "".join(f'<path d="M405 {y}h90" stroke="#9cc0ff" stroke-width="4"/>' for y in range(165, 270, 22)) + "</g>")
    steps = "".join(f'<div class="p n" data-k="{r["kind"]}" style="--c:{colours[r["kind"]]};flex:1 0 120px;text-align:center"><small>Step {i + 1}: {r["kind"]}</small><span class="big">{rs(r["amount"])}</span><small>{"per day" if r["per_day"] else ""}</small></div>' for i, r in enumerate(rows))
    at, stops, keys = 0, [], ""
    for kind, value in chart.items():
        stops.append(f"{colours[kind]} {at}% {at + 100 * value / total}%")
        at += 100 * value / total
        keys += f'<small>{kind}: {rs(value)}</small><div class="bar" style="--c:{colours[kind]};--w:{100 * value / total}%"><i></i></div>'
    ring = f'<div style="width:120px;height:120px;flex:none;border-radius:50%;background:radial-gradient(#08102b 58%,transparent 60%),conic-gradient({",".join(stops)});display:grid;place-items:center"><b>{rs(total)}</b></div>'
    src = [{"k": r["kind"], "s": r["source"]} for r in rows]
    scene(kpis([(n, rs(v)) for n, v in cards]) + '<div class="g">' + box(f"<svg style='--h:370px' viewBox='0 0 900 400'>{body}</svg>", "#2ee6f0")
          + "</div>"
          + '<div class="g m">' + box(f'<div style="display:flex;gap:8px;overflow-x:auto">{steps}</div><div class="sc" style="max-height:54px"><small id="src">Contract order, not due dates. Click a figure to see its wording.</small></div>', "#4f8cff", "Payment timeline")
          + box(f'<div style="display:flex;gap:10px;align-items:center">{ring}<div style="flex:1">{keys}</div></div>', "#b26bff", f"Breakdown ({days} days late)") + "</div>"
          + f'<script>const S={js(src)};document.querySelectorAll("[data-k]").forEach(e=>e.onclick=()=>{{const k=e.dataset.k;if(!k)return;document.getElementById("src").textContent=S.filter(x=>x.k==k).map(x=>x.s).join("  |  ");'
          + 'document.querySelectorAll("[data-k]").forEach(o=>o.classList.toggle("dim",o.dataset.k!=k&&o.dataset.k!=""))})</script>', 600)

def health_of(clauses):
    scores = [c["score"] for c in clauses if "score" in c]
    return round(100 - (sum(scores) / len(scores) - 1) * 100 / 9) if scores else None

def performance_scene(m, clauses, runs):
    ui.html(DECK_CSS)
    ui.html('<div class="deck"><h3>Performance</h3></div>')
    health = health_of(clauses)
    success = f"{100 * (m['calls'] - m['failed']) / m['calls']:.0f}%" if m["calls"] else "–"
    past = []
    for _, s, _ in sorted(runs, key=lambda r: r[2]):
        score = health_of(s.get("clauses", []))
        if score is not None:
            past.append((s.get("name", "contract"), score, sum(r["s"] for r in s.get("perf", []) if r["kind"] == "node")))
    past = past[-5:]
    pts = [(60 + i * 480 / max(len(past) - 1, 1), 220 - 1.8 * p[1], p[1]) for i, p in enumerate(past)]
    line = "".join(f'<path d="M40 {220 - 1.8 * v}H560" stroke="#ffffff18"/><text x="18" y="{224 - 1.8 * v}" fill="#aebbd8" font-size="12">{v}</text>' for v in (0, 25, 50, 75, 100))
    if pts:
        d = f"M{pts[0][0]} {pts[0][1]}" + "".join(f"C{(a[0] + b[0]) / 2} {a[1]} {(a[0] + b[0]) / 2} {b[1]} {b[0]} {b[1]}" for a, b in zip(pts, pts[1:]))
        line += f'<path d="{d}L{pts[-1][0]} 220H{pts[0][0]}Z" fill="#b26bff" opacity=".2"/>' + (flow(d, C[0]) if len(pts) > 1 else "")
        line += "".join(f'<g class="pulse" color="#2ee6f0"><circle cx="{x}" cy="{y}" r="6" fill="#fff"/></g><text x="{x}" y="{y - 13}" fill="#fff">{v}</text><text x="{x}" y="244" fill="#aebbd8" font-size="12">Run {i + 1}</text>' for i, (x, y, v) in enumerate(pts))
    stages = {ui.STAGES.get(k, k): v for k, v in m["nodes"].items()}
    total, at, stops, keys, shares = m["total"] or 1, 0, [], "", ""
    for i, (name, v) in enumerate(stages.items()):
        share = 100 * v / total
        stops.append(f"{C[i % 6]} {at}% {at + share}%")
        at += share
        keys += f'<div class="r"><span style="color:{C[i % 6]}">● {escape(name)}</span><b>{share:.0f}%</b></div>'
        shares += f'<small>{escape(name)}: {v:.1f}s</small><div class="bar" style="--c:{C[i % 6]};--w:{share}%"><i></i></div>'
    ring = f'<div style="width:105px;height:105px;margin:0 auto;border-radius:50%;background:radial-gradient(#08102b 58%,transparent 60%),conic-gradient({",".join(stops)});display:grid;place-items:center;text-align:center"><b>{m["calls"]}<br>requests</b></div>'
    rated = [c for c in clauses if "score" in c]
    notes = [f"{sum(c['level'] == 'High' for c in rated)} of {len(rated)} clauses are high risk",
             f"Critic passed {sum(bool(c.get('approved')) for c in rated)} of {len(rated)} drafts", f"{m['failed']} failed calls, {m['retries']} retries"]
    if len(past) > 1:
        notes.append(f"Health score is {past[-1][1] - past[-2][1]:+d} points against the previous run")
    recent = "".join(f'<div class="r"><span>✅ Run {i + 1}: {escape(n)}</span><b>{h} | {s:.0f}s</b></div>' for i, (n, h, s) in reversed(list(enumerate(past))))
    res = "".join(f'<div class="r"><span>{n}</span><b>{v}</b></div>' for n, v in (("⚡ Embedding", f"{m['embedding']:.2f}s"), ("🔎 Retrieval", f"{m['retrieval']:.3f}s")))
    res += "".join(f'<div class="r"><span>🛰️ {escape(str(k))}</span><b>{v} calls</b></div>' for k, v in m["providers"].items())
    scene('<div class="wave"></div>' + kpis([("Contract health score", health if health is not None else "–"), ("Processing time", f"{m['total']:.1f}s"),
          ("Avg. LLM response", f"{m['avg_llm']:.2f}s"), ("Requests succeeded", success)])
          + '<div class="g t" style="--x:1">' + box(f"<svg style='--h:230px' viewBox='0 0 580 255'>{line}</svg>", "#2ee6f0", "Health score trend") + box(ring + f'<div class="sc" style="max-height:80px">{keys}</div>', "#b26bff", "Time by task")
          + box(f'<div class="sc" style="max-height:190px">{shares}</div>', "#ffc83d", "Agent time") + "</div>" + '<div class="g t">' + box("".join(f'<div class="r">✅ {n}</div>' for n in notes), "#b26bff", "Quality insights")
          + box(res, "#2ee6f0", "System activity") + box(f'<div class="sc" style="max-height:120px">{recent or "No scored runs yet."}</div>', "#4f8cff", "Recent runs") + "</div>", 900)

def rag_scene(chat, sections):
    question = next((b for r, b in reversed(chat) if r == "user"), "")
    reply = chat[-1][1] if chat else "Ask a question below. The answer and its sources appear here."
    cited = [int(x) for x in dict.fromkeys(re.findall(r"\bS(\d+)\b", reply)) if int(x) < len(sections)] if chat else []
    words = set(re.findall(r"\w{4,}", question.lower()))
    body = platform(560, 290)
    for d, c in (("M190 190C240 190 230 80 280 80", C[0]), ("M190 190C240 190 230 300 280 300", C[1]), ("M430 80C480 80 440 190 480 190", C[0]),
                 ("M430 300C480 300 440 190 480 190", C[1]), ("M640 190H730", C[3])):
        body += flow(d, c)
    for x, y, n, v, c in ((105, 190, "📄 Source", "Your contract", C[5]), (355, 80, "🔤 Path 1", "Keyword match", C[0]),
                          (355, 300, "🧠 Path 2", "Meaning search", C[1]), (810, 190, "✨ LLM", "Cited answer", C[3])):
        body += (f'<g class="pulse" color="{c}"><rect x="{x - 80}" y="{y - 40}" width="160" height="80" rx="18" fill="#0b1535" stroke="{c}" stroke-width="3"/>'
                 f'<text x="{x}" y="{y - 8}" fill="#aebbd8" font-size="15">{n}</text><text x="{x}" y="{y + 18}" fill="#fff" font-size="17" font-weight="bold">{v}</text></g>')
    body += ('<circle class="f spin" cx="560" cy="185" r="100" fill="none" stroke="#2ee6f0"/><g class="pulse" color="#b26bff"><circle cx="560" cy="185" r="80" fill="#1b2470" stroke="#b9a0ff" stroke-width="3"/>'
             '<text x="560" y="178" fill="#fff" font-size="21" font-weight="bold">Hybrid RAG</text><text x="560" y="205" fill="#aebbd8" font-size="14">RRF fusion</text></g>')
    evidence = ""
    for i in cited:
        share = 100 * len(words & set(re.findall(r"\w{4,}", sections[i].lower()))) / max(len(words), 1)
        evidence += (f'<div class="p" style="--c:{C[i % 6]};margin-bottom:6px"><b>Section S{i}</b><br><small>{escape(sections[i][:150])}</small>'
                     f'<div class="bar" style="--c:{C[i % 6]};--w:{share}%"><i></i></div><small>{share:.0f}% of question words found</small></div>')
    scene(box(f"<svg style='--h:300px' viewBox='0 0 910 370'>{body}</svg>", "#2ee6f0") + '<div style="height:8px"></div><div class="g m">'
          + box(f'<div style="height:200px;overflow:auto;white-space:pre-wrap">{escape(reply)}</div>', "#b26bff", escape(question) or "Answer")
          + box(f'<div style="height:200px;overflow:auto">{evidence or "<small>No cited sections yet.</small>"}</div>', "#4f8cff", "Evidence")
          + "</div><small>Short contracts are read in full. Long ones use both search paths.</small>", 600)
