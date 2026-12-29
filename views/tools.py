"""Money map, Compliance, Ask your contract, Safe share and Performance."""
import os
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
    st.subheader("Ask your contract")
    st.caption("This is where the Hybrid RAG shortcut leads. Answers cite sections of your contract. "
               "Long contracts are searched by keyword and meaning first; short ones are read in full.")
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract and run a review first.")
    else:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="ask_doc")
        for who, body in store.chat(user, doc):
            st.chat_message(who).write(body)
        with st.form("ask", clear_on_submit=True):
            question = st.text_input("Question about this contract")
            sent = st.form_submit_button("Ask")
        if sent and question.strip():
            try:
                with ui.working("Searching your contract…"), st.spinner("Searching your contract…"):
                    answer(user, doc, question.strip())
                st.rerun()
            except Exception as e:
                st.error(str(e))

def money(user):
    ui.html(DECK_CSS)
    ui.html('<i class="fx-money" aria-hidden="true"></i><div class="deck"><h3>Money Map</h3></div>')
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
            tiles = "".join(f'<div class="box" style="--c:{c}"><b>{v}</b><small>{n}</small></div>' for n, v, c in (
                ("Largest payment stated", f"Rs. {payment:,.0f}", "#e8bd63"), ("Figures found", len(rows), "#2ee6f0"),
                ("Delay charges", f"Rs. {daily * days:,.0f}", "#ff4fd8"),
                ("Amount at risk" + (" (plus no limit)" if unlimited else ""), f"Rs. {exposure:,.0f}", "#2ef2a0")))
            trail = "".join(f'<div><b>Rs. {r["amount"]:,.0f}</b><small>{r["kind"]}{" per day" if r["per_day"] else ""}</small></div>' for r in rows)
            chart = {}
            for r in rows:
                chart[r["kind"]] = chart.get(r["kind"], 0) + r["amount"] * (days if r["per_day"] else 1)
            ui.html(f'<div class="deck"><div class="tiles">{tiles}</div><div class="box" style="--c:#e8bd63"><small>Money trail, in contract order (swipe for more)</small>'
                    f'<div class="trail">{trail}</div></div>{donut("Breakdown by type", chart, "Rs. ")}</div>')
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

def performance_page(m):
    ui.html(DECK_CSS)
    ui.html('<i class="fx-perf" aria-hidden="true"></i><div class="deck"><h3>Performance</h3></div>')
    if not m["total"]:
        st.info("Timings appear after a review runs.")
        return
    success = 100 * (m["calls"] - m["failed"]) / m["calls"] if m["calls"] else 0
    rings = "".join(f'<div class="box" style="--c:{c};text-align:center"><div class="ring2" style="--v:{fill}%">{v}</div><small>{n}</small></div>' for n, v, c, fill in (
        ("Processing time", f"{m['total']:.1f}s", "#2ee6f0", 100), ("Average LLM response", f"{m['avg_llm']:.2f}s", "#9d6bff", 100),
        ("LLM requests", m["calls"], "#e8bd63", 100), ("Requests succeeded", f"{success:.0f}%" if m["calls"] else "–", "#2ef2a0", round(success))))
    stages = {ui.STAGES.get(k, k): v for k, v in m["nodes"].items()}
    extra = f"Embedding {m['embedding']:.2f}s, retrieval {m['retrieval']:.3f}s, {m['retries']} retries"
    ui.html(f'<div class="deck"><div class="tiles">{rings}</div><div class="two"><div class="box" style="--c:#9d6bff;text-align:center"><div class="brain">🧠</div><small>{extra}</small></div>'
            f'<div class="box">{meters(stages)}</div></div>{donut("Requests by provider", m["providers"], "") if m["providers"] else ""}</div>')
