"""Money map, Compliance, Ask your contract, Safe share and Performance."""
import base64
import os
import re
import streamlit as st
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
    deck(pipeline())
    st.caption("Short contracts are read in full. Long ones are searched first.")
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
    chat = store.chat(user, doc)
    for who, body in chat:
        st.chat_message(who).write(body)
    if chat:
        sections = store.sections(user, doc)
        cited = [int(x) for x in dict.fromkeys(re.findall(r"\bS(\d+)\b", chat[-1][1])) if int(x) < len(sections)]
        if cited:
            st.markdown("**Evidence and sources**")
        for i in cited:
            with st.expander(f"Section S{i}"):
                st.text(sections[i])

def money(user):
    head("Money Map", "Payment flows, obligations and money at risk in your contract")
    ui.html('<i class="fx-money" aria-hidden="true"></i>')
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract to see its money map.")
    else:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="money_doc")
        rows, unlimited = money_map(store.sections(user, doc))
        if unlimited:
            st.warning("No upper limit: this contract states unlimited liability. " + unlimited[0])
        if not rows:
            st.info("No rupee amounts (Rs., ₹ or INR) were found.")
        else:
            daily = sum(r["amount"] for r in rows if r["per_day"])
            days = st.slider("What if things run late by this many days?", 0, 180, 30) if daily else 0
            total = lambda kind: sum(r["amount"] for r in rows if r["kind"] == kind and not r["per_day"])
            payment = max((r["amount"] for r in rows if r["kind"] == "Payment"), default=0)
            exposure = daily * days + total("Penalty") + total("Damages") + total("Deposit")
            chart = {}
            for r in rows:
                chart[r["kind"]] = chart.get(r["kind"], 0) + r["amount"] * (days if r["per_day"] else 1)
            rs = lambda v: f"Rs. {v:,.0f}"
            flows = [(k, rs(v)) for k, v in chart.items()] + ([("Per day of delay", rs(daily))] if daily else [])
            deck(money_flow(flows, rs(sum(chart.values()))),
                 tiles([("Largest payment stated", rs(payment)), ("Figures found", len(rows)), ("Delay charges", rs(daily * days)),
                        ("Amount at risk" + (" (plus no limit)" if unlimited else ""), rs(exposure))]),
                 donut("Financial overview", chart, "Rs. "),
                 '<div class="box"><small>Money trail, in contract order</small>',
                 line([(r["kind"] + (" per day" if r["per_day"] else ""), rs(r["amount"])) for r in rows]), '</div>')
            st.caption("Worked out from the figures written in the contract. At risk adds delay charges, penalties, damages "
                       "and deposits. It does not know which side pays or detect caps, so read the lines below.")
            for r in rows:
                with st.expander(f"{r['kind']}: Rs. {r['amount']:,.0f}" + (" per day" if r["per_day"] else "")):
                    st.text(r["source"])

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

def performance_page(m, clauses=()):
    head("Performance", "Measured timings and model calls for this review")
    ui.html('<i class="fx-perf" aria-hidden="true"></i>')
    if not m["total"]:
        st.info("Timings appear after a review runs.")
        return
    success = f"{100 * (m['calls'] - m['failed']) / m['calls']:.0f}%" if m["calls"] else "–"
    stages = {ui.STAGES.get(k, k): v for k, v in m["nodes"].items()}
    deck(tiles([("Processing time", f"{m['total']:.1f}s"), ("Avg. LLM response", f"{m['avg_llm']:.2f}s"),
                ("LLM requests", m["calls"]), ("Requests succeeded", success)]),
         f'<div class="two">{risk_gauge(clauses)}{trend(stages)}</div>',
         f'<div class="two"><div class="box">{meters(stages)}</div>{donut("Requests by provider", m["providers"], "") if m["providers"] else ""}</div>',
         hub([("Embedding", f"{m['embedding']:.2f}s"), ("Retrieval", f"{m['retrieval']:.3f}s"), ("Retries", m["retries"]),
              ("Failed calls", m["failed"])], "Pipeline", f"{len(stages)} steps"))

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

def constellation_view(user, doc, clauses, links):
    head("Constellation", "How clauses, risks and payments connect")
    rows = [c for c in clauses if "score" in c]
    avg = sum(c["score"] for c in rows) / len(rows) if rows else 0
    count = lambda kind: sum(x["kind"] == kind for x in links)
    deck(network([("Clauses", len(clauses)), ("Payments", len(money_map(store.sections(user, doc))[0])),
                  ("Dependencies", count("depends")), ("High risk", sum(c["level"] == "High" for c in rows)),
                  ("Conflicts", count("conflicts")), ("Shared topics", count("topic"))], f"{avg:.1f}/10 risk"),
         line([("Links found", len(links)), ("Linked clauses", len({x[k] for x in links for k in "ab"})),
               ("Overall risk", "High" if avg >= 7 else "Moderate" if avg >= 4 else "Low")]))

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
    n = lambda level: sum(c["level"] == level for c in rows)
    deck(line([("📄 Read contract", "Done"), ("🔍 Analyse clauses", len(rows)), ("⚖️ Critique", "Done"), ("✏️ Suggest fixes", len(rows))]),
         f'<div class="two">{gauge(health, 100, "Contract health", "Needs attention" if health < 70 else "Looks fair")}',
         tiles([("High risk", n("High")), ("Medium risk", n("Medium")), ("Low risk", n("Low")),
                ("Drafts rejected", sum(not c.get("approved") for c in rows))]) + '</div>')
    pick = st.radio("Key findings", ["All", "High", "Medium", "Low"], horizontal=True, key="crit_level")
    deck(*(finding(c) for c in sorted(rows, key=lambda c: -c["score"]) if pick in ("All", c["level"])))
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

def money_flow(flows, total):
    h = max(360, 90 * len(flows))
    body = ""
    for i, (name, value) in enumerate(flows):
        y = h * (i + .5) / len(flows)
        body += curve(f"M350 {h / 2} C500 {h / 2} 500 {y} 655 {y}", C[i % 6]) + pill(750, y, name, value, C[i % 6])
    body += curve(f"M150 {h / 2} L270 {h / 2}", C[3]) + pill(95, h / 2, "Source", "Contract text", C[3], 150)
    return svg(860, h, body + orb(300, h / 2, "Total of figures", total))

def network(items, value):
    spots = ((450, 55), (750, 140), (750, 340), (450, 430), (150, 340), (150, 140))
    body = '<ellipse cx="450" cy="240" rx="330" ry="150" fill="none" stroke="#b26bff" opacity=".35" class="f"/>'
    for i, ((x, y), _) in enumerate(zip(spots, items)):
        nx, ny = spots[(i + 1) % 6]
        body += f'<path d="M{x} {y} Q450 240 {nx} {ny}" fill="none" stroke="#4f8cff" opacity=".3"/>'
        body += curve(f"M450 240 Q{(x + 450) / 2 + 60} {(y + 240) / 2 - 40} {x} {y}", C[i])
    body += orb(450, 225, "Contract", value)
    return svg(900, 510, body + "".join(pill(x, y, n, v, C[i]) for i, ((x, y), (n, v)) in enumerate(zip(spots, items))))

def trend(stages):
    total, run = sum(stages.values()) or 1, 0
    pts = []
    for i, (name, v) in enumerate(stages.items()):
        run += v
        pts.append((70 + i * 460 / max(len(stages) - 1, 1), 230 - 170 * run / total, name, run))
    d = f"M{pts[0][0]} {pts[0][1]}" + "".join(f" C{(a[0] + b[0]) / 2} {a[1]} {(a[0] + b[0]) / 2} {b[1]} {b[0]} {b[1]}" for a, b in zip(pts, pts[1:]))
    body = f'<path d="{d} L{pts[-1][0]} 240 L{pts[0][0]} 240Z" fill="#2ee6f0" opacity=".12"/>' + curve(d, C[0], len(pts) > 1)
    for x, y, name, run in pts:
        body += f'<circle cx="{x}" cy="{y}" r="6" fill="#fff"/><text x="{x}" y="{y - 14}" fill="#fff" font-size="13">{run:.1f}s</text><text x="{x}" y="262" fill="#b9c8df" font-size="11">{escape(name[:16])}</text>'
    return svg(600, 280, body + '<text x="300" y="24" fill="#fff" font-size="16">Time built up across steps</text>')

def gauge(value, top, title, label):
    ends = ("#ff5c8a", "#2ef2a0") if top == 100 else ("#2ef2a0", "#ff5c8a")
    arc = "M60 190 A140 140 0 0 1 340 190"
    return svg(400, 250, '<defs><linearGradient id="g"><stop stop-color="' + ends[0] + '"/><stop offset=".5" stop-color="#ffc83d"/><stop offset="1" stop-color="' + ends[1] + '"/></linearGradient></defs>'
               f'<path d="{arc}" fill="none" stroke="#ffffff18" stroke-width="24"/>'
               f'<path d="{arc}" fill="none" stroke="url(#g)" stroke-width="24" pathLength="100" stroke-dasharray="{100 * value / top} 100"/>'
               f'<text x="200" y="165" fill="#fff" font-size="44" font-weight="bold">{value:g}</text><text x="200" y="190" fill="#b9c8df">out of {top}</text>'
               f'<text x="200" y="30" fill="#fff" font-size="18">{title}</text><text x="200" y="232" fill="#ffc83d" font-size="18">{label}</text>')

def pipeline():
    body = "".join(curve(d, c) for d, c in (("M150 140 C200 140 190 70 250 70", C[0]), ("M150 140 C200 140 190 210 250 210", C[1]),
           ("M390 70 C440 70 420 140 470 140", C[0]), ("M390 210 C440 210 420 140 470 140", C[1]),
           ("M590 140 L640 140", C[2]), ("M760 140 L800 140", C[3])))
    for x, y, n, v, c, w in ((90, 140, "Your", "Query", C[5], 120), (320, 70, "Search", "Keywords", C[0], 140), (320, 210, "Search", "Meaning", C[1], 140),
                             (530, 140, "Fuse", "RRF", C[2], 120), (700, 140, "Reason", "LLM", C[3], 120), (860, 140, "Cited", "Answer", C[4], 120)):
        body += pill(x, y, n, v, c, w)
    return svg(930, 280, body)

def finding(c):
    colour = {"High": "#ff5c8a", "Medium": "#ffc83d", "Low": "#2ef2a0"}[c["level"]]
    verdict = "✔ Passed critic" if c.get("approved") else "✖ Not passed"
    return (f'<div class="box" style="--c:{colour};border-left-width:6px"><b>{escape(c["title"])}</b>'
            f'<small>{c["level"]} risk, {c["score"]}/10. {verdict}</small>'
            f'<div class="meter2"><i style="--w:{c["score"] * 10}%;background:{colour}"></i></div>'
            f'<p>{escape(c["explanation"])}</p><small>Suggested fix</small><p>{escape(c["counter_clause"])}</p>'
            f'<small>Critic: {escape(c.get("feedback", "No verdict yet."))}</small></div>')

def risk_gauge(clauses):
    rows = [c["score"] for c in clauses if "score" in c]
    avg = round(sum(rows) / len(rows), 1) if rows else 0
    label = "Not scored" if not rows else "High" if avg >= 7 else "Moderate" if avg >= 4 else "Low"
    return gauge(avg, 10, "Overall risk", label)
