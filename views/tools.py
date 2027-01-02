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

BUILD = "scifi-11"  # shown in the sidebar, so you can tell which copy is live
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
    ui.html(DECK_CSS)
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract and run a review first.")
        return
    doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="ask_doc")
    asked = {}
    def ask_box():
        with st.container(key="askbox"):
            with st.form("ask", clear_on_submit=True):
                asked["q"] = st.text_input("Ask anything about this contract")
                asked["sent"] = st.form_submit_button("Ask", type="primary")
            for i, (col, q) in enumerate(zip(st.columns(3), ("What are the termination conditions?", "List payment obligations", "Is there an indemnity clause?"))):
                if col.button(q, key=f"try{i}", width="stretch"):
                    asked.update(q=q, sent=True)
    rag_scene(store.chat(user, doc), store.sections(user, doc), ask_box)
    question, sent = asked["q"], asked["sent"]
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
    # money() runs on every rerun, so the one-file backdrop switch lives here
    if st.session_state.get("nav", "Overview") != "Overview":
        ui.html(cosmos_css())
    title, pick, late = st.columns([2, 1.2, 1.2])
    with title:
        ui.html(DECK_CSS)
        ui.html('<div class="deck head"><h3>💰 Money Map</h3><p>Visualise payment flows, deposits, penalties and financial exposure.</p></div>')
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

def cosmos_css():
    """Replaces the teal grid with the cosmic backdrop on Constellation, Money map and Performance."""
    uri = lambda b, extra="": ('url("data:image/svg+xml;base64,' + base64.b64encode((
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="none"{extra}>{b}</svg>').encode()).decode() + '")')
    waves = "".join(f'<path d="M-50 {150 + i * 9}C300 {20 + i * 17} 560 {330 - i * 6} 900 {150 + i * 5}S1400 {-20 + i * 14} 1660 {90 + i * 11}" '
                    f'stroke="url(#g)" stroke-opacity="{.5 - i * .03}" stroke-width="{2.2 if i % 5 == 0 else .8}" fill="none"/>' for i in range(14))
    low = "".join(f'<path d="M-50 {790 + i * 10}C350 {620 + i * 22} 700 {960 - i * 8} 1050 {780 + i * 6}S1450 {640 + i * 15} 1660 {730 + i * 9}" '
                  f'stroke="url(#g)" stroke-opacity="{.32 - i * .025}" fill="none"/>' for i in range(10))
    ribbons = "".join(f'<path d="{d}" stroke="url(#g)" stroke-width="{w}" stroke-opacity="{o}" fill="none" filter="url(#b)"/>'
                      for d in ("M-60 210C300 -40 620 390 980 140S1420 -30 1660 120", "M-60 800C380 560 720 1010 1100 760S1480 640 1660 700")
                      for w, o in ((90, .22), (30, .4), (6, .85)))
    waves = uri('<filter id="b" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter><defs><linearGradient id="g"><stop stop-color="#1668ff" stop-opacity="0"/><stop offset=".35" stop-color="#22b8ff"/>'
                '<stop offset=".7" stop-color="#8b4dff"/><stop offset="1" stop-color="#e14bd8"/></linearGradient></defs>' + f'<g transform="translate(0 -120)">{waves}</g><g transform="translate(0 110)">{low}</g>')
    stars = uri("".join(f'<circle cx="{(i * 263) % 1600}" cy="{(i * 151 + i * i * 7) % 900}" r="{2.2 if i % 11 == 0 else 1}" '
                        f'fill="{("#7fe9ff", "#b794ff", "#fff")[i % 3]}" opacity="{.3 + (i % 4) * .15}"/>' for i in range(160)))
    a = "html body .stApp.stApp.stApp"
    return (f'<style>{a}{{background:radial-gradient(55vw 40vw at 58% 42%,#2f55e033,transparent 70%),radial-gradient(45vw 35vw at 100% 10%,#a12ff033,transparent 70%),'
            f'radial-gradient(50vw 40vw at 15% 100%,#6a22c933,transparent 70%),linear-gradient(160deg,#01030d,#030515 55%,#050314)!important;background-attachment:fixed!important}}'
            f'{a} [data-testid="stAppViewContainer"],{a} [data-testid="stMain"],{a} header[data-testid="stHeader"]{{background:transparent!important}}'
            f'{a} .fx,{a} .bgfx{{display:none!important}}'
            f'{a}::before,{a}::after{{content:""!important;display:block!important;position:fixed!important;inset:-3%!important;pointer-events:none;mask:none!important;-webkit-mask:none!important;will-change:transform}}'
            f'{a}::before{{background:{stars} center/cover!important;animation:twinkle 7s ease-in-out infinite alternate!important}}'
            f'{a}::after{{background:{waves} center/100% 100% no-repeat!important;opacity:.4;animation:drift 18s ease-in-out infinite alternate!important}}'
            '@keyframes twinkle{from{opacity:.3}to{opacity:.7}}@keyframes drift{from{transform:translate3d(-1.5%,0,0)}to{transform:translate3d(1.5%,1%,0) scaleY(1.05)}}'
            f'{a} .deck.head h3{{font-size:34px!important}}{a} .deck.head p{{font-size:16px!important;color:#d3ddf5!important}}'
            f'{a} .deck .box,{a} .deck .node,{a} .deck.tiles .box,{a} .deck .tiles>div,{a} .deck .line>div,{a} [data-testid="stAlertContainer"],{a} [data-testid="stExpander"],{a} [data-testid="stForm"],{a} [data-baseweb="select"]>div,{a} [data-baseweb="input"],{a} [data-testid="stChatMessage"]{{background:#080d2b!important;border-color:#5668e0!important;box-shadow:0 0 12px #4f6dff40!important}}'
            f'{a} [data-testid="stMain"] .block-container{{padding-top:1rem!important;padding-bottom:.5rem!important}}'
            f'{a} [data-testid="stMain"] [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"]>style:only-child){{position:absolute}}'
            f'{a} [data-testid="stMain"] .block-container{{padding-top:0!important}}{a} [data-testid="stTabs"] [data-baseweb="tab-border"]{{display:none}}{a} [data-testid="stTabs"] [role="tabpanel"]{{padding-top:0!important}}'
            f'{a} .st-key-askbox{{background:#080d2b;border:1.5px solid #8b5cff;border-radius:16px;padding:12px;box-shadow:0 0 16px #8b5cff66}}{a} .st-key-askbox [data-testid="stForm"]{{border:0!important;box-shadow:none!important;padding:0}}'
            f'@media(max-width:700px){{{a} [data-testid="stMain"] .block-container{{padding-top:2.1rem!important;padding-left:.6rem!important;padding-right:.6rem!important;overflow-x:hidden!important}}}}'
            f'@media(prefers-reduced-motion:reduce){{{a}::before,{a}::after{{animation:none!important}}}}</style>')

# inside the iframes: no grid or fill, so the page backdrop shows through; glassy panels
GLASS = """<style>body{background:transparent}body::before{display:none}
.p{background:linear-gradient(150deg,color-mix(in srgb,var(--c,#4f8cff) 14%,#080f30d9),#050a24d9)}
.hero{background:radial-gradient(ellipse at 50% 52%,#3057e040,transparent 62%)}
.ttl{display:flex;align-items:center;gap:12px;margin:0 2px 8px}.ttl h2{margin:0;font-size:28px}.ttl i{font-style:normal;font-size:34px;filter:drop-shadow(0 0 10px #a97bff)}.ttl em{margin-left:auto;font-style:normal;font-size:13px;padding:8px 14px;border:1px solid #4f8cff88;border-radius:10px;background:#081033cc}
.kp{display:flex;align-items:center;gap:12px}.ic{width:42px;height:42px;flex:none;border-radius:50%;display:grid;place-items:center;font-size:20px;border:2px solid var(--c);box-shadow:0 0 12px var(--c)}
.row{display:flex;justify-content:space-between;gap:8px;font-size:13px;padding:3px 0}.tag{float:right;font-size:12px;padding:2px 9px;border-radius:20px;border:1px solid var(--t);color:var(--t)}
.donut{width:104px;height:104px;flex:none;border-radius:50%;display:grid;place-items:center;text-align:center;font-weight:800;font-size:14px}
.ic{background:radial-gradient(circle at 35% 28%,#fff9,var(--c) 22%,#0a1238 72%);box-shadow:0 6px 0 -1px #050920,0 0 18px var(--c),inset 0 -6px 10px #0008!important}
.tl{display:flex;overflow-x:auto;text-align:center}.tl>div{flex:1 0 105px;position:relative;cursor:pointer}.tl .ic{margin:2px auto 4px}.tl>div+div::before{content:"→";position:absolute;left:-9px;top:12px;color:#8fb8ff;font-size:20px}
.g.b3{grid-template-columns:1fr 1.1fr 1fr}
body{font-size:16px;-webkit-font-smoothing:antialiased;color:#fff}
.g{gap:14px;margin-bottom:14px}.p{padding:16px 18px;border-width:1.5px;background:linear-gradient(150deg,color-mix(in srgb,var(--c,#4f8cff) 12%,#070c28f5),#040820f5);box-shadow:0 0 14px color-mix(in srgb,var(--c,#4f8cff) 30%,transparent),inset 0 1px #fff1}
.p:hover{transform:none}h4{font-size:18px;margin-bottom:10px}small{font-size:14.5px!important;color:#d3ddf5}.big{font-size:28px}.row,.r{font-size:15.5px;padding:6px 2px}.sc p{font-size:15px!important}table{font-size:15px!important}td,th{padding:8px 6px!important}
.tag{font-size:13.5px}.ic{width:50px;height:50px;font-size:23px}.donut{width:132px;height:132px;font-size:17px}.tl .ic{width:50px}.sc{max-height:240px}button{font-size:15px}.ttl h2{font-size:34px}.ttl small{font-size:15.5px!important}
.pulse{animation:none!important;filter:none!important}
.g{gap:10px;margin-bottom:10px}.p{padding:11px 14px;background:#070c28;border-color:var(--c,#4f8cff);box-shadow:0 0 12px color-mix(in srgb,var(--c,#4f8cff) 55%,transparent),inset 0 0 18px color-mix(in srgb,var(--c,#4f8cff) 16%,transparent)}
h4{margin-bottom:6px}.ttl{margin-bottom:6px}.ttl h2{font-size:28px}.ic{width:42px;height:42px;font-size:20px}.donut{width:108px;height:108px;font-size:15px}.row,.r{padding:3px 2px}.sc{max-height:150px}
.g.s{grid-template-columns:3fr 1fr}.dim{opacity:.55}.off{opacity:.1;pointer-events:none}#net{cursor:grab;touch-action:pan-y;user-select:none}.n{transition:opacity .3s,filter .2s}.n:hover{filter:brightness(1.35) drop-shadow(0 0 12px currentColor)}.heat i{cursor:pointer;transition:transform .2s}.heat i:hover{transform:scale(1.15)}.heat i.sel{outline:3px solid #fff}.lg{align-items:center;margin-top:6px}.lg button{color:var(--t);opacity:.4}.lg button.on{opacity:1;background:#0b1545;box-shadow:0 0 8px var(--t)}.ch{display:flex;align-items:center;gap:8px;padding:4px 10px;border-radius:12px;background:#0d1650}.bar{margin:1px 0 4px}.g.b4 .p .p{padding:8px 4px;font-size:13px;min-width:0}.g.b4{grid-template-columns:1fr 1.2fr 1fr 1.2fr}.heat{display:grid;grid-template-columns:repeat(5,1fr);gap:4px}.heat i{height:24px;border-radius:5px;background:var(--c);box-shadow:0 0 8px var(--c)}
@media(max-width:900px){.g.s,.g.b4{grid-template-columns:1fr}}svg text{text-rendering:geometricPrecision}
::-webkit-scrollbar{width:8px;height:8px}::-webkit-scrollbar-track{background:transparent}::-webkit-scrollbar-thumb{background:#4a5bb8;border-radius:8px}
@media(max-width:700px){
  /* Clear floating hamburger button */
  .ttl{padding-top:8px;flex-wrap:wrap;align-items:flex-start}
  .ttl h2{font-size:22px}
  .ttl em{display:none}
  .g.b3{grid-template-columns:1fr}
  /* Let Constellation toolbars and legend wrap cleanly */
  .bt{flex-wrap:wrap!important;gap:6px!important}
  .bt span{display:none}
  .bt button{padding:5px 10px;font-size:13px}
  .bt.lg small{width:100%;margin-top:4px;line-height:1.35}
  /* Prevent KPI cards (e.g. Rs. 4,200,000 or Rs. 600,000) from clipping */
  .kp{gap:8px;min-width:0}
  .kp .ic{width:34px;height:34px;font-size:16px}
  .kp>div{min-width:0}
  .big{font-size:clamp(13px,4.1vw,17px)!important;overflow-wrap:anywhere;line-height:1.15}
  /* Prevent Scenario simulator & Clause details clipping */
  .row,.r{min-width:0;overflow-wrap:anywhere}
  .tag{float:none;display:inline-block;margin-bottom:6px}
  /* Make Performance tables scroll horizontally instead of squishing "Run 2" */
  table{display:block;width:100%;overflow-x:auto;white-space:nowrap}
  /* Remove vertical gap inside Hybrid RAG diagram on phone */
  .hero svg{max-height:none!important}
  /* Wrap donut + legend rows and Cluster view chips */
  div[style*="display:flex;gap:12px;align-items:center"],
  div[style*="display:flex;gap:6px"]{
    flex-wrap:wrap!important;
    justify-content:center!important;
  }
  /* Let What-if cards wrap into a 2x2 grid */
  div[style*="flex:1;text-align:center"]{
    flex:1 1 44%!important;
    min-width:110px!important;
  }
  /* Scale down Graph insights numbers on phone */
  .g.t .big{
    font-size:22px!important;
  }
  /* Allow Run comparison bars to scroll gently if crowded */
  div[style*="align-items:flex-end;min-height:160px"]{
    overflow-x:auto!important;
    gap:8px!important;
  }
}</style>"""

# finishing layer: orbiting edge light, glowing streams and drawn neon icons instead of emoji
FX = """<style>@property --a{syntax:'<angle>';initial-value:0deg;inherits:false}
.p{position:relative}
h4{display:flex;align-items:center;gap:8px}h4::before{content:"";width:4px;height:16px;border-radius:4px;background:var(--c,#4f8cff);box-shadow:0 0 10px var(--c,#4f8cff)}
.ttl h2{background:linear-gradient(90deg,#fff 20%,#7fe9ff,#c79bff);-webkit-background-clip:text;background-clip:text;color:transparent}
.big{text-shadow:0 0 14px var(--c,#4f8cff)}.hero path.f{filter:drop-shadow(0 0 5px #7fd8ff)}.hero{background:radial-gradient(ellipse at 50% 55%,#3f63ff4d,#7a2fd022 40%,transparent 66%)}
.ic svg,.ttl i svg{width:60%;height:60%;display:block}.ttl i{width:58px;height:58px;display:grid;place-items:center;border-radius:16px;border:1.5px solid #a97bff;background:#140d3d;box-shadow:0 0 18px #8b5cff,inset 0 0 14px #8b5cff66}
/* Smooth entrance choreography for every card */
.p{
  animation:sciEnter .55s cubic-bezier(.16,1,.3,1) backwards;
  background-image:
    radial-gradient(260px circle at var(--mx,50%) var(--my,50%),color-mix(in srgb,var(--c,#4f8cff) 24%,transparent),transparent 65%),
    linear-gradient(150deg,color-mix(in srgb,var(--c,#4f8cff) 14%,#080f30d9),#050a24d9);
  transition:transform .28s cubic-bezier(.16,1,.3,1),box-shadow .28s ease,border-color .28s ease;
}
.p:hover{transform:translateY(-2px);box-shadow:0 0 22px color-mix(in srgb,var(--c,#4f8cff) 55%,transparent),inset 0 0 18px color-mix(in srgb,var(--c,#4f8cff) 18%,transparent)}
@keyframes sciEnter{from{opacity:0;transform:translateY(14px) scale(.985)}to{opacity:1;transform:none}}

/* Holographic CRT scanlines + subtle chromatic vignette */
body::after{
  content:"";position:fixed;inset:0;pointer-events:none;z-index:9998;opacity:.22;
  background:
    repeating-linear-gradient(0deg,rgba(255,255,255,.04) 0 1px,transparent 1px 3px),
    radial-gradient(ellipse at 15% 10%,rgba(46,230,240,.16),transparent 42%),
    radial-gradient(ellipse at 85% 90%,rgba(255,79,216,.16),transparent 45%),
    radial-gradient(ellipse at 50% 50%,rgba(178,107,255,.08),transparent 60%);
}

/* hover burst */
.p:hover{
  transform:translateY(-3px) scale(1.008)!important;
  border-color:#ff7be9!important;
  box-shadow:0 0 26px color-mix(in srgb,var(--c,#4f8cff) 70%,transparent),0 0 42px rgba(255,79,216,.28),inset 0 0 22px color-mix(in srgb,var(--c,#4f8cff) 24%,transparent)!important;
}
.ic{
  animation:orbGlow 3.6s ease-in-out infinite alternate;
}
@keyframes orbGlow{
  from{filter:drop-shadow(0 0 6px var(--c,#2ee6f0))}
  to{filter:drop-shadow(0 0 16px var(--c,#ff4fd8)) brightness(1.18)}
}

/* Colorful radar sweep + spinning holo ring behind hero diagrams */
.hero{position:relative;overflow:hidden;border-radius:18px;background:radial-gradient(ellipse at 50% 50%,rgba(79,140,255,.28),rgba(178,107,255,.20) 38%,rgba(255,79,216,.10) 62%,transparent 78%)!important}
.hero::before{
  content:"";position:absolute;inset:-8%;pointer-events:none;border-radius:50%;
  border:1.5px dashed rgba(46,230,240,.38);
  box-shadow:0 0 28px rgba(46,230,240,.18),inset 0 0 28px rgba(255,79,216,.16);
  animation:radarSweep 24s linear infinite reverse;z-index:0;
}
.hero::after{
  content:"";position:absolute;inset:-18%;pointer-events:none;border-radius:50%;
  background:conic-gradient(from 0deg,transparent 0 265deg,rgba(46,230,240,.20) 315deg,rgba(255,79,216,.34) 345deg,rgba(255,200,61,.32) 356deg,rgba(255,255,255,.45) 360deg);
  -webkit-mask:radial-gradient(circle,#000 0 58%,transparent 62%);
  mask:radial-gradient(circle,#000 0 58%,transparent 62%);
  animation:radarSweep 5.5s linear infinite;z-index:0;
}
.hero>svg{position:relative;z-index:1}
@keyframes radarSweep{to{transform:rotate(360deg)}}

/* Vibrant plasma shockwave ripple on click/tap */
.sci-rip{
  position:fixed;width:18px;height:18px;border-radius:50%;pointer-events:none;z-index:9999;
  border:2.5px solid #2ee6f0;
  box-shadow:0 0 14px #2ee6f0,0 0 24px #ff4fd8,inset 0 0 10px #ffc83d;
  transform:translate(-50%,-50%) scale(0);animation:sciRipple .62s cubic-bezier(.16,1,.3,1) forwards;
}
@keyframes sciRipple{to{transform:translate(-50%,-50%) scale(6.2);opacity:0;filter:hue-rotate(120deg)}}

/* Ambient floating neon particles layer */
#sci-stars{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:0;opacity:.65}
.ttl h2{
  background:linear-gradient(90deg,#fff,#2ee6f0,#b26bff,#ff4fd8,#ffc83d,#2ee6f0)!important;
  background-size:240% 100%!important;
  -webkit-background-clip:text!important;background-clip:text!important;
  animation:holoShift 6s linear infinite;
}
@keyframes holoShift{to{background-position:240% 0}}

@media(prefers-reduced-motion:reduce){.p,.hero::after,.sci-rip{animation:none!important;transition:none!important}}</style>
<script>(()=>{
  // Lightweight colorful floating particle field
  const cv=document.createElement('canvas');cv.id='sci-stars';document.body.prepend(cv);
  const ctx=cv.getContext('2d'),cols=['#2ee6f0','#ff4fd8','#b26bff','#ffc83d','#2ef2a0'];
  const dots=Array.from({length:34},(_,i)=>({x:Math.random(),y:Math.random(),vx:(Math.random()-.5)*.0005,vy:-.0002-Math.random()*.0005,r:1+Math.random()*1.8,c:cols[i%cols.length]}));
  const stepStars=()=>{const w=cv.clientWidth,h=cv.clientHeight;if(w&&h){if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}ctx.clearRect(0,0,w,h);
    for(const d of dots){d.x=(d.x+d.vx+1)%1;d.y=(d.y+d.vy+1)%1;ctx.fillStyle=d.c;ctx.shadowBlur=8;ctx.shadowColor=d.c;ctx.beginPath();ctx.arc(d.x*w,d.y*h,d.r,0,6.283);ctx.fill();}}
    requestAnimationFrame(stepStars);};
  stepStars();
  const cards=[...document.querySelectorAll('.p')];
  cards.forEach((c,i)=>{c.style.animationDelay=Math.min(i*45,360)+'ms'});
  if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;
  // Cursor-following spotlight glow on every card (desktop mouse)
  cards.forEach(c=>c.addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse')return;
    const r=c.getBoundingClientRect();
    c.style.setProperty('--mx',(e.clientX-r.left)+'px');
    c.style.setProperty('--my',(e.clientY-r.top)+'px');
  }));
  // Shockwave ripple on tap/click anywhere (phone + laptop)
  document.addEventListener('pointerdown',e=>{
    const s=document.createElement('span');s.className='sci-rip';
    s.style.left=e.clientX+'px';s.style.top=e.clientY+'px';
    document.body.appendChild(s);setTimeout(()=>s.remove(),580);
  },{passive:true});
  // Brief sci-fi digit scramble on KPI numbers before locking onto the real value
  const chars='0123456789ABCDEF';
  document.querySelectorAll('.kp .big,.g.t .big').forEach(el=>{
    const finalText=el.textContent.trim();
    if(!/[0-9]/.test(finalText)||finalText.length>18)return;
    let frame=0,total=14;
    const id=setInterval(()=>{
      frame++;
      if(frame>=total){el.textContent=finalText;clearInterval(id);return;}
      el.textContent=finalText.replace(/[0-9]/g,ch=>Math.random()<.55?chars[Math.floor(Math.random()*10)]:ch);
    },32);
  });
})();</script>
<script>(()=>{const I={doc:"M6 3h9l4 4v14H6zM15 3v4h4M9 11h7M9 15h7",money:"M5 6c0-4 14-4 14 0s-14 4-14 0v12c0 4 14 4 14 0V6M5 12c0 4 14 4 14 0",bank:"M3 9l9-5 9 5M5 10v8M9 10v8M15 10v8M19 10v8M3 20h18",
shield:"M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM8 12l3 3 5-6",lock:"M6 11h12v10H6zM8 11V8a4 4 0 018 0v3M12 15v3",scale:"M12 4v16M7 20h10M5 7h14M5 7l-3 7h6zM19 7l-3 7h6z",stop:"M12 3l10 18H2zM12 10v5M12 17.5v.5",
clock:"M3 12a9 9 0 1018 0 9 9 0 10-18 0M12 7v5l4 3",card:"M3 6h18v12H3zM3 10h18M7 15h4",user:"M8 8a4 4 0 108 0 4 4 0 10-8 0M4 21c1-8 15-8 16 0",build:"M5 21V4h10v17M15 9h4v12M3 21h18M8 8h4M8 12h4M8 16h4",
bolt:"M13 2L4 14h7l-1 8 10-13h-7z",chip:"M7 7h10v10H7zM10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4",web:"M12 3l8 5v8l-8 5-8-5V8zM12 3v18M4 8l16 8M20 8L4 16",chart:"M4 4v16h16M7 15l4-5 3 3 5-7",
search:"M4 10a6 6 0 1012 0 6 6 0 10-12 0M15 15l6 6",layers:"M12 3l9 5-9 5-9-5zM3 13l9 5 9-5",chat:"M4 5h16v11H10l-5 4v-4H4zM8 10h8",check:"M5 12l5 5 9-11",gear:"M9 4h6v4h4v6h-4v6H9v-6H5V8h4z"};
const E={"📄":"doc","💰":"money","🏦":"bank","🛡":"shield","💚":"shield","🔒":"lock","⚖":"scale","⚠":"stop","⛔":"stop","💥":"stop","🕒":"clock","💳":"card","👤":"user","🏢":"build","⚡":"bolt","🧠":"chip","🤖":"chip","🕸":"web","📈":"chart","🔍":"search","🧬":"layers","💬":"chat","✓":"check","🧩":"gear","©":"doc","💠":"gear"};
const key=e=>E[e.textContent.trim().replace("\uFE0F","")],NS="http://www.w3.org/2000/svg";
document.querySelectorAll("svg text").forEach(x=>{const k=key(x);if(!k)return;const s=parseFloat(x.getAttribute("font-size")||24)*1.15,g=document.createElementNS(NS,"path");
g.setAttribute("d",I[k]);g.setAttribute("transform",`translate(${(+x.getAttribute("x")||0)-s/2} ${(+x.getAttribute("y")||0)-s*.82}) scale(${s/24})`);
g.style.cssText="fill:none;stroke:#fff;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 2px #9fe8ff)";x.replaceWith(g)});
document.querySelectorAll(".ic,.ttl i").forEach(x=>{const k=key(x);if(k)x.innerHTML=`<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${I[k]}"/></svg>`})})()</script>"""

def title(icon, name, text, pill=""):
    return f'<div class="ttl"><i>{icon}</i><div><h2>{name}</h2><small>{text}</small></div>' + (f"<em>{escape(pill)}</em>" if pill else "") + "</div>"

def donut_ring(parts, centre):
    at, stops = 0, []
    for c, pct in parts:
        stops.append(f"{c} {at}% {at + pct}%")
        at += pct
    return f'<div class="donut" style="background:radial-gradient(closest-side,#070d2b 70%,transparent 72%),conic-gradient({",".join(stops) or "#1c2a55 0 100%"})">{centre}</div>'

SHADES = ("#2ee6f0", "#b26bff", "#ffc83d", "#2ef2a0", "#ff5c8a", "#4f8cff")

def art_defs():
    """Lighting shared by the 3D artwork: one glossy orb per colour, glass, a light beam and a soft glow."""
    orbs = "".join(f'<radialGradient id="o{c[1:]}" cx=".35" cy=".28" r=".8"><stop stop-color="#fff" stop-opacity=".95"/><stop offset=".18" stop-color="{c}"/>'
                   f'<stop offset=".62" stop-color="{c}" stop-opacity=".35"/><stop offset=".63" stop-color="#101a4a"/><stop offset="1" stop-color="#050920"/></radialGradient>' for c in SHADES)
    return ('<defs>' + orbs + '<linearGradient id="glass" x2="1" y2="1"><stop stop-color="#7fd8ff"/><stop offset=".45" stop-color="#2b50d8"/><stop offset="1" stop-color="#6d28c9"/></linearGradient>'
            "".join(f'<linearGradient id="t{k}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{v}"/><stop offset=".6" stop-color="#0b0d33"/><stop offset="1" stop-color="{v}"/></linearGradient>' for k, v in TINT_STOPS.items()) +
            '<linearGradient id="holoText" gradientUnits="userSpaceOnUse" x1="290" x2="530" y1="0" y2="0" spreadMethod="reflect"><stop stop-color="#fff"/><stop offset=".5" stop-color="#7ff0ff"/><stop offset="1" stop-color="#e29bff"/>'
            '<animate attributeName="x1" values="290;770" dur="4s" repeatCount="indefinite"/><animate attributeName="x2" values="530;1010" dur="4s" repeatCount="indefinite"/></linearGradient>'
            '<linearGradient id="shine"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".75" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>'
            '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#3aa8ff" stop-opacity=".55"/><stop offset="1" stop-color="#3aa8ff" stop-opacity="0"/></linearGradient>'
            '<filter id="bloom" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')

def bob(inner, seconds, lift=7, delay=0):
    return (f'<g>{inner}<animateTransform attributeName="transform" type="translate" values="0 0;0 -{lift};0 0" dur="{seconds}s" begin="-{delay}s" '
            'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/></g>')

def platform3d(x, y):
    """Stacked glowing discs, a rising light beam, sparks and two comets circling the base."""
    out = f'<path d="M{x - 62} {y}L{x - 110} {y - 190}H{x + 110}L{x + 62} {y}Z" fill="url(#beam)" opacity=".5"/>'
    for i, (r, c) in enumerate(((160, "#b26bff"), (122, "#4f8cff"), (84, "#2ee6f0"))):
        cy = y + 14 - i * 11
        out += (f'<path d="M{x - r} {cy}a{r} {r / 4} 0 0 0 {2 * r} 0v10a{r} {r / 4} 0 0 1 -{2 * r} 0Z" fill="#0b1650" stroke="{c}" stroke-opacity=".6"/>'
                f'<ellipse cx="{x}" cy="{cy}" rx="{r}" ry="{r / 4}" fill="#0a1242" stroke="{c}" stroke-width="3" filter="url(#bloom)"/>'
                f'<ellipse class="f spin" cx="{x}" cy="{cy}" rx="{r - 14}" ry="{(r - 14) / 4}" fill="none" stroke="{c}" opacity=".7"/>')
    for i in range(14):
        px = x - 75 + (i * 47) % 150
        out += (f'<circle cx="{px}" cy="{y - 8}" r="{1.5 + i % 3 * .6}" fill="#bff4ff" opacity="0"><animate attributeName="cy" from="{y - 8}" to="{y - 150}" dur="{3 + i % 4}s" begin="{i * .37:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;1;0" dur="{3 + i % 4}s" begin="{i * .37:.2f}s" repeatCount="indefinite"/></circle>')
    orbit = f"M{x - 185} {y}a185 46 0 1 0 370 0a185 46 0 1 0 -370 0"
    out += f'<path d="{orbit}" fill="none" stroke="#7fe9ff" stroke-opacity=".25"/>'
    return out + "".join(f'<circle r="4.5" fill="{c}" filter="url(#bloom)"><animateMotion dur="7s" begin="-{d}s" repeatCount="indefinite" path="{orbit}"/></circle>' for c, d in (("#2ee6f0", 0), ("#ff6be8", 3.5)))

def document3d(x, y, label=""):
    """A floating glass contract with thickness, a moving scan line and a signature that writes itself."""
    page = f'M{x - 62} {y - 88}H{x + 34}L{x + 62} {y - 60}V{y + 88}H{x - 62}Z'
    body = "".join(f'<path d="{page}" transform="translate({d} {d})" fill="#1a1f78" stroke="#8b5cff" stroke-opacity=".5"/>' for d in (15, 10, 5))
    body += (f'<path d="{page}" fill="url(#glass)" fill-opacity=".92" stroke="#cfe4ff" stroke-width="3" filter="url(#bloom)"/>'
             f'<path d="M{x + 34} {y - 88}v28h28Z" fill="#bfe3ff" opacity=".8"/>')
    body += f'<text x="{x - 6}" y="{y - 58}" fill="#fff" font-size="17" font-weight="bold">{label}</text>' if label else ""
    body += "".join(f'<path d="M{x - 42} {y - 38 + i * 21}h{(70, 84, 84, 58)[i]}" stroke="#eaf4ff" stroke-width="5" stroke-linecap="round" opacity=".9"/>' for i in range(4))
    body += (f'<path d="M{x - 38} {y + 66}q14-30 22-5t22-4t18 3t26-9" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="170"><animate attributeName="stroke-dashoffset" values="170;0;0" dur="6s" repeatCount="indefinite"/></path>'
             f'<rect x="{x - 62}" y="{y - 80}" width="124" height="4" fill="#9ffcff" opacity=".7"><animate attributeName="y" values="{y - 80};{y + 80};{y - 80}" dur="4.5s" repeatCount="indefinite"/></rect>')
    return bob(f'<g transform="translate({x} {y}) skewY(-5) translate({-x} {-y})">{body}</g>', 5, 10)

# the artwork leans toward the pointer; all motion stops for people who ask for less
TILT = """<script>const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
if(still)document.querySelectorAll('svg').forEach(s=>s.pauseAnimations());
else document.querySelectorAll('.hero svg:not(#net)').forEach(s=>{const h=s.parentElement;s.style.transition='transform .25s ease-out';
h.addEventListener('pointermove',e=>{if(e.pointerType!='mouse')return;const r=h.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;
s.style.transform=`perspective(900px) rotateY(${x*10}deg) rotateX(${-y*8}deg)`});
h.addEventListener('pointerleave',()=>s.style.transform='')})</script>"""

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
@media(max-width:700px){
  .k{grid-template-columns:1fr 1fr}
  .m,.t{grid-template-columns:1fr}
  .big{font-size:clamp(13px,4.1vw,17px)}
  .tl{-webkit-overflow-scrolling:touch;padding-bottom:6px}
  .tl>div{flex:0 0 112px}
}
@media(max-width:420px){
  .k{grid-template-columns:1fr}
}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""
# the frame grows to fit its content, so stacked phone layouts are not cut off
# shrink on desktop so a whole page fits the window; phones stack and scroll
FIT = """<script>const _toTop=()=>{try{const P=parent.document;for(const sel of ['[data-testid="stMain"]','[data-testid="stAppViewContainer"]','section.main','.main']){const el=P.querySelector(sel);if(el)el.scrollTop=0;}parent.window.scrollTo(0,0);}catch(e){}};const _resetOnce=()=>{_toTop();setTimeout(_toTop,120);setTimeout(_toTop,350);};_resetOnce();addEventListener('load',_resetOnce);const fit=()=>{try{const b=document.body;b.style.zoom=1;const h=b.offsetHeight;if(!h)return;
const z=parent.innerWidth>700?b.querySelector('.nofit')?1:Math.max(.72,Math.min(1,(parent.innerHeight-frameElement.getBoundingClientRect().top-12)/(h+16))):1;b.style.zoom=z;frameElement.style.height=Math.ceil((h+16)*z)+'px'}catch(e){}};
addEventListener('resize',fit);addEventListener('load',fit);setTimeout(fit,300)</script>"""

def scene(body, height, cosmic=True):
    components.html(CSS + (GLASS if cosmic else "") + body + FIT + (TILT + FX if cosmic else ""), height=height, scrolling=True)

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
        pos[c["id"]] = (450 + 370 * ring * math.cos(angle), 235 + 178 * ring * math.sin(angle))
        items.append({"id": c["id"], "title": c["title"], "level": c.get("level", "Low"), "score": c.get("score", 0), "text": c.get("explanation") or c["text"][:400]})
    colour = {"High": "#ff5c8a", "Medium": "#ffc83d", "Low": "#2ef2a0"}
    icons = (("terminat", "⛔"), ("pay|fee|rent", "💰"), ("liabil|indemn", "🛡️"), ("confidential", "🔒"), ("disput|arbitrat|law", "⚖️"), ("property", "©️"))
    body = art_defs() + '<g transform="translate(90 68) scale(.8)">' + platform3d(450, 340) + '</g>'
    for rx, ry, tilt, c, s in ((370, 178, 0, "#8b5cff", 26), (300, 105, -14, "#2ee6f0", 19), (300, 105, 14, "#ff6be8", 23)):
        orbit = f"M{450 - rx} 235a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0"
        body += (f'<g transform="rotate({tilt} 450 235)"><path d="{orbit}" fill="none" stroke="{c}" stroke-opacity=".45"/>'
                 f'<circle r="4" fill="#fff" filter="url(#bloom)"><animateMotion dur="{s}s" repeatCount="indefinite" path="{orbit}"/></circle></g>')
    body += "".join(f'<circle class="pulse" cx="{(i * 137) % 900}" cy="{(i * 89) % 480}" r="1.8" fill="{C[i % 2]}" color="{C[i % 2]}"/>' for i in range(30))
    for c in clauses:
        x, y = pos[c["id"]]
        body += f'<path d="M450 235L{x:.0f} {y:.0f}" stroke="{colour[c.get("level", "Low")]}" stroke-width="1.5" opacity=".45"/>'
        body += f'<circle r="3" fill="{colour[c.get("level", "Low")]}"><animateMotion dur="{2.4 + x % 3 / 2}s" repeatCount="indefinite" path="M450 235L{x:.0f} {y:.0f}"/></circle>'
    for l in links:
        (x1, y1), (x2, y2) = pos[l["a"]], pos[l["b"]]
        body += f'<g class="e" data-a="{escape(l["a"])}" data-b="{escape(l["b"])}">' + flow(f"M{x1:.0f} {y1:.0f}Q450 235 {x2:.0f} {y2:.0f}", "#ff5c8a" if l["kind"] == "conflicts" else "#2ee6f0") + "</g>"
    body += document3d(450, 218)
    for c in clauses:
        x, y = pos[c["id"]]
        col = colour[c.get("level", "Low")]
        icon = next((i for p, i in icons if re.search(p, c["title"], re.I)), "🧩")
        name = c["title"] if len(c["title"]) <= 16 else c["title"][:15] + "…"
        orb = (f'<circle r="60" fill="{col}" opacity=".16" filter="url(#bloom)"/><circle r="50" fill="url(#o{col[1:]})" stroke="{col}" stroke-width="2.5"/>'
               f'<ellipse class="f spin" rx="62" ry="17" fill="none" stroke="{col}" opacity=".55" transform="rotate(-12)"/>'
               f'<text y="-2" font-size="30">{icon}</text><text y="27" fill="#fff" font-size="15" font-weight="bold" stroke="#050920" stroke-width="3" paint-order="stroke">{escape(name)}</text>')
        body += f'<g class="n" data-id="{escape(c["id"])}" color="{col}" transform="translate({x:.0f} {y:.0f})">{bob(orb, 4 + len(name) % 3, 8, x % 5)}</g>'
    count = {k: sum(c.get("level", "Low") == k for c in clauses) for k in colour}
    topics = (("Termination", "terminat"), ("Payment", "pay|fee|rent|deposit"), ("Liability", "liabil|indemn"), ("Disputes", "disput|arbitrat|law"))
    cluster = {c["id"]: next((n for n, p in topics if re.search(p, c["title"], re.I)), "General") for c in clauses}
    sizes = {n: list(cluster.values()).count(n) for n in cluster.values()}
    for i in items:
        i["cluster"] = cluster[i["id"]]
    stats = "".join(f'<div><span class="big" style="font-size:28px;color:{C[n]}">{v}</span><small>{k}</small></div>'
                    for n, (k, v) in enumerate((("Clauses", total), ("Relationships", len(links)), ("Clusters", len(sizes)))))
    legend = "".join(f'<div class="row"><span><b style="color:{colour[k]}">●</b> {k} risk</span><span>{v} ({100 * v / max(total, 1):.0f}%)</span></div>' for k, v in count.items())
    ring = donut_ring([(colour[k], 100 * v / max(total, 1)) for k, v in count.items()], f"<span>{total}<br><small>Clauses</small></span>")
    chips = "".join(f'<div class="p" style="--c:{C[(4, 2, 3, 1, 0)[n % 5]]};flex:1;text-align:center"><b>{k}</b><br><small>{v} clause{"s" if v > 1 else ""}</small></div>'
                    for n, (k, v) in enumerate(sorted(sizes.items(), key=lambda kv: -kv[1])[:3]))
    name = next((n for d, n, _ in store.docs(user) if d == doc), "")
    scene(title("🕸️", "Constellation", "Map hidden dependencies, clause clusters and conflict hotspots." + (f" Contract: {name}" if name else ""))
          + f'<div class="g m nofit"><div><div class="bt"><button data-v="Graph">Graph</button><button data-v="Matrix">Matrix</button><button data-v="Table">Table</button><span></span><button data-z=".8">+</button><button data-z="1.25">−</button><button data-z="0">Reset</button></div>'
          + '<div class="bt lg">' + "".join(f'<button class="on" data-f="{k}" style="--t:{v}">● {k}</button>' for k, v in colour.items()) + '<small><b style="color:#2ee6f0">┅</b> depends or same topic <b style="color:#ff5c8a">┅</b> conflict. Drag to pan, Ctrl + scroll to zoom.</small></div>'
          + f'<div id=Graph class="v" style="overflow:auto"><div class="hero"><svg id=net style="--h:580px" viewBox="0 -20 900 510">{body}</svg></div></div><div id=Matrix class="v p sc" style="display:none;max-height:580px"></div><div id=Table class="v p sc" style="display:none;max-height:430px"></div></div>'
          + '<div>' + box('<div id=d class=sc style="max-height:360px"></div>', "#4f8cff", "Clause details") + '<div style=height:8px></div>' + box('<div id=rel class=sc></div>', "#b26bff", "Related clauses") + '</div></div>'
          + '<div class="g b4">' + box(f'<div class="g t" style="margin:0;text-align:center">{stats}</div>', "#4f8cff", "Graph insights")
          + box(f'<div style="display:flex;gap:12px;align-items:center">{ring}<div style="flex:1">{legend}</div></div>', "#2ee6f0", "Risk distribution")
          + box(f'<div style="display:flex;gap:6px">{chips}</div>', "#b26bff", "Cluster view")
          + box('<div class="heat">' + "".join(f'<i data-h="{escape(c["id"])}" tabindex=0 style="--c:{colour[c.get("level", "Low")]}" title="{escape(c["title"])}"></i>' for c in clauses) + '</div><small id=hm>Click a cell to inspect its clause.</small>', "#ff5c8a", "Risk heatmap") + '</div>'
          + box('<div id=fl style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"></div>', "#8b5cff", "Dependency flow")
          + "<style>.bt{display:flex;gap:6px}.bt span{flex:1}button{background:#0b1545;color:#fff;border:1px solid #6d7dff88;border-radius:9px;padding:5px 12px;cursor:pointer}button.on{background:#5b2fd0;box-shadow:0 0 12px #8b5cff}</style>"
          + f'<script>const N={js(items)},L={js(links)},H={js(colour)},$=s=>document.querySelectorAll(s);'
          + """const el=(t,x,p,c)=>{const e=document.createElement(t);e.textContent=x;if(c)e.className=c;p.append(e);return e};
function pick(id){const n=N.find(x=>x.id==id),rel=L.filter(l=>l.a==id||l.b==id),near=new Set(rel.flatMap(l=>[l.a,l.b])).add(id);
$('.n').forEach(g=>g.classList.toggle('dim',!near.has(g.dataset.id)));$('.e').forEach(g=>g.classList.toggle('dim',g.dataset.a!=id&&g.dataset.b!=id));
const d=document.getElementById('d'),r=document.getElementById('rel');d.textContent='';r.textContent='';
el('span',n.level+' risk',d,'tag').style.setProperty('--t',H[n.level]);el('b',n.title,d);const m=el('div','',d,'bar');el('i','',m).style.cssText='--c:'+H[n.level]+';--w:'+n.score*10+'%';el('p',n.text,d).style.fontSize='13px';
const dep=rel.filter(l=>l.kind!='topic').length;
[['Linked clauses',rel.length],['Dependency',dep>1?'High':dep?'Some':'None found'],['Cluster',n.cluster]].forEach(([k,v])=>{const w=el('div','',d,'row');el('span',k,w);el('b',v,w)});
rel.forEach(l=>{const o=l.a==id?l.b:l.a,row=el('div','',r,'r');row.title=l.reason;el('span',N.find(x=>x.id==o).title,row);el('b','›',row);row.onclick=()=>pick(o)});
if(!rel.length)el('small','No links found for this clause.',r);
const f=document.getElementById('fl');f.textContent='';
const by=i=>N.find(x=>x.id==i),chip=i=>{const c=el('button',by(i).title,f.lastChild);c.style.borderColor=H[by(i).level];c.onclick=()=>pick(i)};
(rel.length?rel:L).slice(0,6).forEach(l=>{el('div','',f,'ch');const a=l.a==id||!rel.length?l.a:l.b;chip(a);const k=el('small',l.kind=='conflicts'?'⟶ conflicts ⟶':l.kind=='depends'?'⟶ depends on ⟶':'— same topic —',f.lastChild);k.title=l.reason;chip(a==l.a?l.b:l.a)});
if(!rel.length)el('small',L.length?n.title+' has no links, so all relationships are shown.':'No relationships found yet. Use the AI button above to look for hidden ones.',f);
$('[data-h]').forEach(c=>c.classList.toggle('sel',c.dataset.h==id));document.getElementById('hm').textContent=n.title+': '+n.level+' risk, '+n.score+'/10'}
const tb=(id,rows)=>{const t=el('table','',document.getElementById(id));t.style.cssText='width:100%;font-size:12px;border-collapse:collapse;text-align:left';
rows.forEach(r=>{const tr=el('tr','',t);r.forEach(v=>el('td',v,tr).style.cssText='padding:5px;border-bottom:1px solid #ffffff18')})};
tb('Matrix',[['',...N.map((x,i)=>i+1)],...N.map((a,i)=>[(i+1)+'. '+a.title,...N.map(b=>L.some(l=>(l.a==a.id&&l.b==b.id)||(l.b==a.id&&l.a==b.id))?'●':'·')])]);
tb('Table',[['Clause','Risk','Cluster','Links'],...N.map(n=>[n.title,n.level,n.cluster,L.filter(l=>l.a==n.id||l.b==n.id).length])]);
const view=v=>{$('.v').forEach(e=>e.style.display=e.id==v?'':'none');$('[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v==v))};
$('[data-v]').forEach(b=>b.onclick=()=>view(b.dataset.v));view('Graph');
const net=document.getElementById('net'),home=[0,-20,900,510];let box=[...home],from=null;
const draw=()=>net.setAttribute('viewBox',box.join(' ')),zoom=k=>{const w=Math.max(360,Math.min(1200,box[2]*k)),h=w*480/900;box=[box[0]+(box[2]-w)/2,box[1]+(box[3]-h)/2,w,h];draw()};
$('[data-z]').forEach(b=>b.onclick=()=>{view('Graph');+b.dataset.z?zoom(+b.dataset.z):(box=[...home],draw())});
net.addEventListener('wheel',e=>{if(!e.ctrlKey)return;e.preventDefault();zoom(e.deltaY>0?1.1:.9)},{passive:false});
net.onpointerdown=e=>from=[e.clientX,e.clientY];window.addEventListener('pointerup',()=>from=null);
net.addEventListener('pointermove',e=>{if(!from)return;const s=box[2]/net.getBoundingClientRect().width;box[0]-=(e.clientX-from[0])*s;box[1]-=(e.clientY-from[1])*s;from=[e.clientX,e.clientY];draw()});
$('[data-h]').forEach(c=>c.onclick=c.onkeydown=()=>pick(c.dataset.h));
$('[data-f]').forEach(b=>b.onclick=()=>{b.classList.toggle('on');const show=new Set([...$('[data-f].on')].map(x=>x.dataset.f)),ok=i=>show.has(N.find(x=>x.id==i).level);
$('.n').forEach(g=>g.classList.toggle('off',!ok(g.dataset.id)));$('.e').forEach(g=>g.classList.toggle('off',!ok(g.dataset.a)||!ok(g.dataset.b)))});
$('.n').forEach(g=>g.onclick=()=>pick(g.dataset.id));if(N.length){const links=i=>L.filter(l=>l.a==i||l.b==i).length;pick([...N].sort((a,b)=>links(b.id)-links(a.id)||b.score-a.score)[0].id)}</script>"""
          + """<script>function tuck(){try{const P=parent.document,f=frameElement,box=f.parentElement,net=document.getElementById('net'),b4=document.querySelector('.b4');
if(parent.innerWidth<=900||!net.clientHeight)return;
const btn=[...P.querySelectorAll('button')].find(b=>b.textContent.includes('Find hidden dependencies'));
if(btn){const row=btn.closest('[data-testid="stElementContainer"]');row.style.position='relative';row.style.zIndex=5;
const up=f.getBoundingClientRect().top-btn.getBoundingClientRect().top;if(up>4)box.style.marginTop=((parseFloat(box.style.marginTop)||0)-up)+'px'}
const main=P.querySelector('[data-testid="stMain"]'),top=f.getBoundingClientRect().top+(main?main.scrollTop:0);
const over=b4.getBoundingClientRect().bottom-(parent.innerHeight-top-8);
net.style.maxHeight=Math.max(300,Math.min(580,net.getBoundingClientRect().height-over))+'px';
document.getElementById('d').style.maxHeight=Math.max(150,net.getBoundingClientRect().height-130)+'px';fit()}catch(e){}}
addEventListener('resize',tuck);[350,900,1800].forEach(ms=>setTimeout(tuck,ms))</script>""", 860)

def money_scene(sections, rows, chart, days, cards):
    rs = lambda v: f"Rs. {v:,.0f}"
    parties = ("Licensor", "Licensee") if re.search("licensor", " ".join(sections), re.I) else ("First party", "Second party")
    colours = dict(zip(chart, (C[3], C[1], C[2], C[0], C[4], C[5])))
    total = sum(chart.values()) or 1
    icon = {"Payment": "💳", "Deposit": "🏦", "Penalty": "⚠️", "Damages": "💥", "Liability cap": "🛡️"}
    def card(x, y, name, sub, c, mark, key=""):
        return (f'<g class="n pulse" color="{c}" data-k="{key}"><rect x="{x}" y="{y - 34}" width="230" height="68" rx="16" fill="#0a1238" stroke="{c}" stroke-width="2.5"/>'
                f'<circle cx="{x + 38}" cy="{y}" r="25" fill="url(#o{c[1:]})" stroke="{c}" filter="url(#bloom)"/><text x="{x + 38}" y="{y + 9}" font-size="24">{mark}</text>'
                f'<text x="{x + 142}" y="{y - 5}" fill="#fff" font-size="20" font-weight="bold">{name}</text><text x="{x + 142}" y="{y + 19}" fill="#fff" font-size="17">{sub}</text></g>')
    notes = ("(Grants licence)", "(Receives licence)") if parties[0] == "Licensor" else ("", "")
    body = art_defs() + platform3d(450, 340) + flow("M385 185C300 185 330 110 250 110", C[0]) + flow("M385 235C300 235 330 290 250 290", C[0])
    body += card(20, 110, parties[0], notes[0], C[0], "🏢") + card(20, 290, parties[1], notes[1], C[0], "👤")
    for i, (kind, value) in enumerate(chart.items()):
        y = 400 * (i + .5) / len(chart)
        body += flow(f"M515 210C600 210 560 {y:.0f} 650 {y:.0f}", colours[kind]) + card(650, y, kind, f"{rs(value)} ({100 * value / total:.0f}%)", colours[kind], icon.get(kind, "💠"), kind)
    body += document3d(450, 190, "CONTRACT")
    steps = "".join(f'<div class="n" data-k="{r["kind"]}" style="--c:{colours[r["kind"]]}"><div class="ic">{icon.get(r["kind"], "💠")}</div>'
                    f'<small>{"Ongoing: " if r["per_day"] else ""}{r["kind"]}</small><br><b>{rs(r["amount"])}{" / day" if r["per_day"] else ""}</b></div>' for r in rows)
    keys = "".join(f'<div class="row n" data-k="{k}"><span><b style="color:{colours[k]}">●</b> {k}</span><span>{rs(v)} ({100 * v / total:.0f}%)</span></div>' for k, v in chart.items())
    ring = donut_ring([(colours[k], 100 * v / total) for k, v in chart.items()], f"<span>{rs(sum(chart.values()))}<br><small>Total</small></span>")
    tops = "".join(box(f'<div class="kp"><div class="ic">{m}</div><div><span class="big">{rs(v)}</span><small>{n}</small></div></div>', c)
                   for (n, v), c, m in zip(cards, (C[0], C[1], C[2], C[4]), ("💰", "🏦", "🕒", "🛡️")))
    daily = sum(r["amount"] for r in rows if r["per_day"])
    base = cards[3][1] - daily * days
    spans = sorted({0, 30, 60, days})
    whatif = "".join(f'<div class="p" style="--c:{C[1] if d == days else C[0]};flex:1;text-align:center"><small>{"On time" if not d else f"+{d} days"}</small><br><b>{rs(base + daily * d)}</b></div>' for d in spans)
    top = base + daily * max(spans[-1], 1) or 1
    pts = [(30 + 340 * d / spans[-1], 105 - 85 * (base + daily * d) / top) for d in spans]
    path = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    curve_art = (f'<path d="{path}L370 110H30Z" fill="#b26bff" opacity=".2"/>' + flow(path, C[1])
                 + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="#fff"/><text x="{x:.0f}" y="128" fill="#aebbd8" font-size="12">{d}d</text>' for (x, y), d in zip(pts, spans)))
    extra = box(f'<div style="display:flex;gap:6px;flex-wrap:wrap">{whatif}</div>', "#4f8cff", "What-if analysis") if daily else ""
    sim = "".join(f'<div class="row"><span>{n}</span><b>{v}</b></div>' for n, v in (("Delay", f"{days} days"), ("Daily charge", rs(daily)), ("Total exposure", rs(cards[3][1]))))
    side = box(sim, "#4f8cff", "Scenario simulator") + (('<div style="height:10px"></div>' + box(f"<svg viewBox='0 0 400 135'>{curve_art}</svg>", "#b26bff", "Exposure forecast")) if daily else "")
    src = [{"k": r["kind"], "s": r["source"]} for r in rows]
    scene(f'<div class="g k">{tops}</div><div class="g s"><div class="hero"><svg style="--h:330px" viewBox="0 0 900 400">{body}</svg></div><div>{side}</div></div>'
          + '<div class="g m" style="grid-template-columns:var(--cols)">'
          + box(f'<div class="tl">{steps}</div><div class="sc" style="max-height:54px"><small id="src">Contract order, not due dates. Click a figure to see its wording.</small></div>', "#8b5cff", "Payment timeline")
          + box(f'<div style="display:flex;gap:12px;align-items:center">{ring}<div style="flex:1">{keys}</div></div>', "#b26bff", f"Exposure breakdown ({days} days late)") + "</div>"
          + extra + "<style>:root{--cols:1.25fr 1fr}@media(max-width:700px){:root{--cols:1fr}}</style>"
          + f'<script>const S={js(src)};document.querySelectorAll("[data-k]").forEach(e=>e.onclick=()=>{{const k=e.dataset.k;if(!k)return;document.getElementById("src").textContent=S.filter(x=>x.k==k).map(x=>x.s).join("  |  ");'
          + 'document.querySelectorAll("[data-k]").forEach(o=>o.classList.toggle("dim",o.dataset.k!=k&&o.dataset.k!=""))})</script>', 820, cosmic=True)

def health_of(clauses):
    scores = [c["score"] for c in clauses if "score" in c]
    return round(100 - (sum(scores) / len(scores) - 1) * 100 / 9) if scores else None

def performance_scene(m, clauses, runs):
    ui.html(DECK_CSS)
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
    stages = [(ui.STAGES.get(k, k), v) for k, v in m["nodes"].items()]
    total = m["total"] or 1
    parts = [(C[i % 6], 100 * v / total) for i, (_, v) in enumerate(stages)]
    keys = "".join(f'<div class="row"><span><b style="color:{C[i % 6]}">●</b> {escape(n)}</span><b>{100 * v / total:.0f}%</b></div>' for i, (n, v) in enumerate(stages))
    meter = lambda n, v, c, shown: f'<div class="row"><span>{escape(str(n))}</span><b>{shown}</b></div><div class="bar" style="--c:{c};--w:{v}%"><i></i></div>'
    bars = "".join(meter(n, 100 * s / total, C[i % 6], f"{s:.1f}s") for i, (n, s) in enumerate(stages))
    flowline = "".join(f'<div style="--c:{C[(3, 0, 2, 1, 4, 5)[i % 6]]}"><div class="ic">✓</div><small>{escape(n)}</small><br><b>{s:.1f}s</b></div>' for i, (n, s) in enumerate(stages))
    rated = [c for c in clauses if "score" in c]
    passed = sum(bool(c.get("approved")) for c in rated)
    notes = [f"{sum(c['level'] == 'High' for c in rated)} of {len(rated)} clauses are high risk",
             f"Critic passed {passed} of {len(rated)} drafts", f"{m['failed']} failed calls, {m['retries']} retries"]
    if len(past) > 1:
        notes.append(f"Health score is {past[-1][1] - past[-2][1]:+d} points against the previous run")
    table = "".join(f'<tr><td>Run {i + 1}</td><td>{escape(n)}</td><td style="color:{C[3]}"><b>{h}</b></td><td>{s:.1f}s</td><td>✅</td></tr>' for i, (n, h, s) in reversed(list(enumerate(past))))
    cols = "".join(f'<div style="flex:1;text-align:center"><b>{h}</b><div class="col" style="height:{h}px;--c:{C[(1, 5, 0, 3, 2)[i]]}"></div><small>R{i + 1}<br>{s:.0f}s</small></div>' for i, (_, h, s) in enumerate(past))
    system = "".join(f'<div class="row"><span>{escape(str(n))}</span><b>{v}</b></div>' for n, v in
                     [("⚡ Embedding", f"{m['embedding']:.2f}s"), ("🔎 Retrieval", f"{m['retrieval']:.3f}s")] + [(f"🛰️ {k}", f"{v} calls") for k, v in m["providers"].items()])
    tops = "".join(box(f'<div class="kp"><div class="ic">{i}</div><div><span class="big">{v}</span><small>{n}</small></div></div>', c) for i, n, v, c in
                   (("💚", "Contract health", health if health is not None else "–", C[0]), ("⚡", "Total processing", f"{m['total']:.1f}s", C[1]),
                    ("🧠", "Avg. LLM response", f"{m['avg_llm']:.2f}s", C[4]), ("🛡️", "Requests succeeded", success, C[3])))
    ring = donut_ring(parts, f'<span>{m["calls"]}<br><small>requests</small></span>')
    css = ("<style>.g.a{grid-template-columns:1.4fr 1fr 1fr}.g.w{grid-template-columns:2.2fr 1fr}table{width:100%;font-size:13px;border-collapse:collapse}td,th{text-align:left;padding:5px 4px;border-bottom:1px solid #ffffff14}"
           ".col{margin:3px auto;width:26px;border-radius:7px 7px 0 0;background:linear-gradient(var(--c),#14205a);box-shadow:0 0 12px var(--c);animation:up 1.2s ease-out}@keyframes up{from{height:0}}"
           "@media(max-width:700px){.g.a,.g.w{grid-template-columns:1fr}}</style>")
    scene(css + title("📈", "Performance", "Track, analyse and optimise your contract’s review and agent performance.") + f'<div class="g k">{tops}</div>'
          + '<div class="g a">' + box(f"<svg style='--h:220px' viewBox='0 0 580 255'>{line}</svg>", "#2ee6f0", "Health score trend")
          + box(meter("Critic pass rate", 100 * passed / max(len(rated), 1), C[2], f"{passed}/{len(rated)}") + f'<div class="sc">{bars}</div>', "#b26bff", "Agent performance")
          + box(f'<div style="display:flex;justify-content:center">{ring}</div><div class="sc" style="max-height:170px">{keys}</div>', "#b26bff", "Time by task") + "</div>"
          + '<div class="g w">' + box(f'<div class="tl">{flowline}</div>', "#4f8cff", "Execution timeline") + box(f'<div class="sc" style="max-height:170px">{system}</div>', "#b26bff", "System activity") + "</div>"
          + '<div class="g t">' + box("".join(f'<div class="row"><span>✅ {n}</span></div>' for n in notes), "#b26bff", "Quality insights")
          + box(f"<table><tr><th>Run</th><th>Contract</th><th>Health</th><th>Time</th><th></th></tr>{table}</table>", "#4f8cff", "Recent runs")
          + box(f'<div style="display:flex;align-items:flex-end;min-height:160px">{cols}</div><small>Health score, with time</small>', "#b26bff", "Run comparison") + "</div>", 900)

def rag_scene(chat, sections, ask_box):
    question = next((b for r, b in reversed(chat) if r == "user"), "")
    reply = chat[-1][1] if chat else "Ask a question below. The answer and its sources appear here."
    cited = [int(x) for x in dict.fromkeys(re.findall(r"\bS(\d+)\b", reply)) if int(x) < len(sections)] if chat else []
    words = set(re.findall(r"\w{4,}", question.lower()))
    body = art_defs() + "".join(flow(d, c) for d, c in (("M190 170C230 170 220 70 260 70", C[0]), ("M190 170C230 170 220 270 260 270", C[1]),
        ("M450 70C500 70 470 170 505 170", C[0]), ("M450 270C500 270 470 170 505 170", C[1]), ("M665 170H700", C[1]), ("M850 170H875", C[3])))
    def card(x, y, w, h, c, icon, name, sub):
        return (f'<g class="pulse" color="{c}"><rect x="{x}" y="{y - h / 2}" width="{w}" height="{h}" rx="16" fill="#0a1238" stroke="{c}" stroke-width="2.5"/>'
                f'<text x="{x + w / 2}" y="{y - 18}" font-size="24">{icon}</text><text x="{x + w / 2}" y="{y + 9}" fill="#fff" font-size="17" font-weight="bold">{name}</text>'
                f'<text x="{x + w / 2}" y="{y + 30}" fill="#e3eaff" font-size="14">{escape(sub)}</text></g>')
    short = question[:22] + "…" if len(question) > 22 else question
    body += (card(10, 170, 180, 110, C[5], "💬", "Query", short or "Ask below") + card(260, 70, 190, 100, C[0], "🔍", "Keyword retrieval", "Matching words")
             + card(260, 270, 190, 100, C[1], "🧬", "Semantic retrieval", "Embeddings") + card(700, 170, 150, 120, C[3], "🧠", "Reasoning", "LLM")
             + card(875, 170, 115, 120, C[5], "📄", "Answer", "+ citations"))
    orbit = "M490 170a95 95 0 1 0 190 0a95 95 0 1 0 -190 0"
    body += (f'<circle class="f spin" cx="585" cy="170" r="95" fill="none" stroke="#b26bff"/><circle r="6" fill="#fff" filter="url(#bloom)"><animateMotion dur="5s" repeatCount="indefinite" path="{orbit}"/></circle>'
             f'<circle cx="585" cy="170" r="80" fill="url(#ob26bff)" stroke="#d3bcff" stroke-width="3" filter="url(#bloom)"/><text x="585" y="170" fill="#fff" font-size="21" font-weight="bold">Hybrid RAG</text><text x="585" y="194" fill="#dbe6ff" font-size="13">RRF fusion</text>')
    found = lambda i: 100 * len(words & set(re.findall(r"\w{4,}", sections[i].lower()))) / max(len(words), 1)
    evidence = "".join(f'<div class="p" style="--c:{C[i % 6]};margin-bottom:6px"><span class="tag" style="--t:{C[3]}">{found(i):.0f}%</span><b>Section S{i}</b><br><small>{escape(sections[i][:120])}</small></div>' for i in cited)
    top = sorted((i for i in range(len(sections)) if words and found(i)), key=found, reverse=True)[:5]
    rows = "".join(f'<tr><td>{n}</td><td><b>S{i}</b> {escape(sections[i][:55])}</td><td>{found(i):.0f}%</td></tr>' for n, i in enumerate(top, 1))
    scene(title("🤖", "Hybrid RAG", "Retrieve, fuse, reason and answer. Answers cite sections of your contract.")
          + f"<div class=\"hero\"><svg style='--h:310px' viewBox='0 0 1000 340'>{body}</svg></div>"
          + '<i class="nofit"></i>', 290)
    ask_box()
    scene('<i class="nofit"></i><div class="g m">' + box(f'<div style="height:150px;overflow:auto;white-space:pre-wrap">{escape(reply)}</div>', "#b26bff", "Answer")
          + box(f'<div style="height:150px;overflow:auto">{evidence or "<small>No cited sections yet.</small>"}</div>', "#4f8cff", "Evidence and citations") + "</div>"
          + box(f'<table style="width:100%;font-size:13px;text-align:left"><tr><th>#</th><th>Source</th><th>Question words found</th></tr>{rows}</table>', "#2ee6f0", "Closest sections by keyword")
          + "<small>Short contracts are read in full. Long ones use both search paths.</small>", 470)


# ---- Clause review dashboard: drawn on the design's own 1391px grid, so it matches at any width ----
LEVELS = {"High": "#ff4d79", "Medium": "#ffb22e", "Low": "#2ef2a0"}
TOPIC_GROUPS = (("Termination", "terminat"), ("Payment", "pay|fee|rent|deposit"), ("Liability", "liabil|indemn"), ("Disputes", "disput|arbitrat|law"))
DASH_PAGE = """<style>
.stApp.stApp .st-key-cr_below [data-testid="stExpander"] summary p{font-size:1.08rem!important;font-weight:700!important;color:#fff!important}
.stApp.stApp .st-key-cr_below [data-testid="stMarkdownContainer"] p,.stApp.stApp .st-key-cr_below [data-testid="stMarkdownContainer"] li,.stApp.stApp .st-key-cr_below label p{font-size:1.02rem!important}
.stApp.stApp .st-key-cr_below [data-testid="stCaptionContainer"] p{font-size:.98rem!important;color:#d3dcff!important}
.stApp.stApp .st-key-cr_below textarea,.stApp.stApp .st-key-cr_below .doc{font-size:1.05rem!important;line-height:1.6!important;color:#fff!important}
.stApp.stApp .st-key-cr_below button p{font-size:1.02rem!important;font-weight:700!important}
@media(min-width:901px){html body .stApp.stApp .stMain .block-container{padding-top:.4rem!important}}
.st-key-cr_hidden{display:none!important}
.stApp .st-key-cr_below [data-testid="stExpander"]{background:#0a0f2e!important;border:1px solid #5b4bd6!important;border-radius:14px!important;box-shadow:0 0 14px #6a4dff33!important}
.stApp .st-key-cr_below textarea{background:#070b22!important}
.console{padding:16px 20px;border-radius:14px;border:2px solid #39c6ff;background:#070c2a;box-shadow:0 0 18px #39c6ff66}
.console .top{display:flex;justify-content:space-between;align-items:center;gap:16px}.console em{display:block;font-style:normal;font-weight:800;font-size:.9rem;letter-spacing:2px;color:#6fe4ff}
.console span{font-size:1.1rem;color:#fff}.console b{font-size:2rem;color:#fff;text-shadow:0 0 12px #39c6ff}
.console .cells{display:flex;gap:5px;margin-top:12px}.console .cells i{flex:1;height:12px;border-radius:3px;border:1.5px solid var(--c)}.console .cells i.on{background:var(--c);box-shadow:0 0 10px var(--c)}
.console.done{border-color:#2ef2a0;box-shadow:0 0 22px #2ef2a088}
.stApp [class*="st-key-cl_High"]{--k:#ff4d79}.stApp [class*="st-key-cl_Medium"]{--k:#ffb22e}.stApp [class*="st-key-cl_Low"]{--k:#2ef2a0}
.stApp.stApp .st-key-cr_below [class*="st-key-cl_"] [data-testid="stExpander"]{border:1.5px solid var(--k)!important;background:linear-gradient(90deg,color-mix(in srgb,var(--k) 22%,#0a0f2e),#0a0f2e 55%)!important;box-shadow:0 0 14px color-mix(in srgb,var(--k) 45%,transparent)!important}
.stApp.stApp .st-key-cr_below .st-key-all_Approve button{background:linear-gradient(100deg,#046b4a,#12c977,#0a7f8c,#046b4a)!important;background-size:300% 100%!important;border-color:#2ef2a0!important}
.stApp.stApp .st-key-cr_below .st-key-all_Reject button{background:linear-gradient(100deg,#7a0f3a,#e8265c,#8b1f8f,#7a0f3a)!important;background-size:300% 100%!important;border-color:#ff4d79!important}
.stApp .st-key-cr_below [data-testid="stExpander"]{position:relative}
.stApp .st-key-cr_below [data-testid="stExpander"]:hover{box-shadow:0 0 26px #7a5cffaa!important}
.stApp .st-key-cr_below button{border:1px solid #7a5cff!important;background:linear-gradient(100deg,#1a1560,#3b1a78,#0f3a72,#1a1560)!important;background-size:300% 100%!important;box-shadow:0 0 12px #7a5cff66;animation:crFlow 6s linear infinite}
@keyframes crFlow{to{background-position:300% 0}}
@media(prefers-reduced-motion:reduce){.stApp .st-key-cr_below *,.stApp .st-key-cr_below *::before{animation:none!important}}
</style>"""

def _scenery():
    """One animated SVG used as a background image, so it can never sit on top of the content."""
    hexes = ('<pattern id="h" width="56" height="97" patternUnits="userSpaceOnUse"><path d="M28 0L56 16V48L28 65L0 48V16ZM28 65V97" fill="none" stroke="#6d8bff" stroke-opacity=".13"/></pattern>'
             '<radialGradient id="p" cx=".35" cy=".3"><stop stop-color="#7fe9ff" stop-opacity=".75"/><stop offset=".45" stop-color="#5a3fd8" stop-opacity=".5"/><stop offset="1" stop-color="#14063a" stop-opacity=".1"/></radialGradient>'
             '<linearGradient id="t"><stop stop-color="#7fe9ff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>')
    planet = ('<g transform="translate(1500 150)"><circle r="86" fill="url(#p)"/>'
              '<ellipse rx="150" ry="34" fill="none" stroke="#d45bff" stroke-opacity=".55" stroke-width="3" transform="rotate(-18)"/>'
              '<ellipse rx="176" ry="42" fill="none" stroke="#2ee6f0" stroke-opacity=".3" transform="rotate(-18)"/>'
              '<circle r="5" fill="#fff"><animateMotion dur="11s" repeatCount="indefinite" path="M-143 46a150 34 -18 1 0 286 -92a150 34 -18 1 0 -286 92"/></circle></g>')
    radar = ('<g transform="translate(330 800)" fill="none" stroke="#2ee6f0">' + "".join(f'<circle r="{r}" stroke-opacity=".2"/>' for r in (60, 120, 180, 240)) +
             '<path d="M-240 0H240M0 -240V240" stroke-opacity=".14"/><g><path d="M0 0L240 0A240 240 0 0 0 208 -120Z" fill="#2ee6f0" fill-opacity=".13" stroke="none"/>'
             '<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="8s" repeatCount="indefinite"/></g></g>')
    art = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"><defs>{hexes}</defs>'
           f'<rect width="1600" height="900" fill="url(#h)"/>{planet}{radar}</svg>')
    return ("<style>html body .stApp.stApp.stApp.stApp [data-testid=\"stAppViewContainer\"]{background:url(\"data:image/svg+xml;base64,"
            + base64.b64encode(art.encode()).decode() + "\") center/cover fixed!important}</style>")

DASH_BACKDROP = """<style>
html body .stApp.stApp.stApp.stApp{background:radial-gradient(60vw 22vw at 55% -4%,#6a2fe055,transparent 70%),radial-gradient(40vw 34vw at 100% 45%,#7a1fd04d,transparent 70%),radial-gradient(55vw 30vw at 35% 108%,#4b22c955,transparent 70%),linear-gradient(165deg,#050830,#080626 55%,#0c0428)!important;background-attachment:fixed!important}
html body .stApp.stApp.stApp.stApp::before{content:""!important;display:block!important;position:fixed!important;inset:-20%!important;pointer-events:none;opacity:1!important;mask:none!important;-webkit-mask:none!important;
background:radial-gradient(28% 22% at 30% 28%,#19c8ff40,transparent),radial-gradient(26% 26% at 74% 34%,#ff3fd03d,transparent),radial-gradient(30% 22% at 56% 74%,#7a4dff4d,transparent),radial-gradient(20% 18% at 84% 80%,#21f0b02e,transparent),radial-gradient(18% 16% at 20% 70%,#ff8a2b26,transparent),
radial-gradient(1.5px 1.5px at 20px 30px,#fff,transparent 100%) 0 0/170px 190px,radial-gradient(1.5px 1.5px at 90px 120px,#7fe9ff,transparent 100%) 0 0/230px 210px,radial-gradient(2px 2px at 50px 80px,#e6a8ff,transparent 100%) 0 0/310px 270px!important;animation:crNebula 16s ease-in-out infinite alternate!important}
@keyframes crNebula{from{transform:translate3d(-4%,-2%,0) scale(1);filter:hue-rotate(-18deg)}to{transform:translate3d(4%,3%,0) scale(1.08);filter:hue-rotate(32deg)}}
html body .stApp.stApp.stApp.stApp::after{content:""!important;display:block!important;position:fixed!important;left:-50%!important;right:-50%!important;top:auto!important;bottom:0!important;height:42vh!important;width:auto!important;pointer-events:none;opacity:.55!important;
background:linear-gradient(#7a5cff66 1.5px,transparent 1.5px) 0 0/100% 44px,linear-gradient(90deg,#22d3ff55 1.5px,transparent 1.5px) 0 0/70px 100%!important;transform-origin:bottom;transform:perspective(320px) rotateX(58deg);-webkit-mask:linear-gradient(transparent,#000 75%)!important;mask:linear-gradient(transparent,#000 75%)!important;animation:crGrid 2.4s linear infinite!important}
@keyframes crGrid{to{background-position:0 44px,0 0}}
@media(prefers-reduced-motion:reduce){html body .stApp.stApp.stApp.stApp::before,html body .stApp.stApp.stApp.stApp::after{animation:none!important}}
html body .stApp [data-testid="stSidebar"]{background:linear-gradient(180deg,#060a2b,#070822 70%,#14063a)!important;border-right:1px solid #4b4bd6!important}
</style>"""

def _text(x, y, s, size=15, fill="#fff", weight=400, anchor="start", extra=""):
    if size < 17:  # small print is enlarged and thickened so it stays readable when the drawing is scaled down
        size, weight = size + 1, max(weight, 600)
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>'

def _card(x, y, w, h, c="#4b5bd6", r=16, fill="url(#card)", tint=None):
    box = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f"url(#t{tint})" if tint else fill}" stroke="{c}" stroke-width="{2 if tint else 1.5}" filter="url(#edge)"/>'
    if tint:  # targeting-reticle corners, like a game HUD
        box += "".join(f'<path d="M{px} {py + dy * 20}V{py}H{px + dx * 20}" fill="none" stroke="{c}" stroke-width="3.5" filter="url(#glow)" class="corner"/>'
                       for px, py, dx, dy in ((x - 5, y - 5, 1, 1), (x + w + 5, y - 5, -1, 1), (x - 5, y + h + 5, 1, -1), (x + w + 5, y + h + 5, -1, -1)))
    return box

def _hud_tag(x, y, w, text, c):
    """A call-sign plate and tick marks sitting on a card's top border."""
    width = len(text) * 8.4 + 24
    left = x + w - width - 34
    return (f'<path d="M{left} {y}l8 -9h{width - 16}l8 9l-8 7h-{width - 16}z" fill="#070a26" stroke="{c}" stroke-width="1.5" filter="url(#glow)"/>'
            + _text(left + width / 2, y + 4, text, 10.5, "#fff", 800, "middle", 'letter-spacing="1"')
            + "".join(f'<path d="M{x + 22 + i * 7} {y + 4}v{7 if i % 4 == 0 else 4}" stroke="{c}" stroke-width="1.2" opacity=".65"/>' for i in range(9)))

TINT_STOPS = {"amber": "#3a2150", "gold": "#35284a", "pink": "#3d1250", "cyan": "#0b2b5e", "teal": "#073b4c", "violet": "#2d1268", "blue": "#10245f"}

def _icon(x, y, d, c="#fff", s=1, w=1.8):
    return f'<path transform="translate({x} {y}) scale({s})" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def _panel(cls, x, y, w, h, body, scroll=False):
    """One block of the design. Desktop places it exactly; phones stack the blocks."""
    pos = f"left:{(x - 195) / 13.91:.3f}%;top:{y / 9.66:.3f}%;width:{w / 13.91:.3f}%;height:{h / 9.66:.3f}%"
    svg_ = f'<svg viewBox="{x} {y} {w} {h}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
    return f'<div class="pn {cls}" style="{pos}">{svg_}</div>'

def _topics(clauses):
    return {next((n for n, p in TOPIC_GROUPS if re.search(p, c["title"], re.I)), "General") for c in clauses}

def _score(clauses):
    return round(100 - 10 * sum(c["score"] for c in clauses) / len(clauses))  # same formula as ui.health

@st.cache_data(show_spinner=False, max_entries=8)
def draft_redline(name, rows):
    """A redline of the proposals before approval, clearly marked as a draft."""
    from docx_exporter import DISCLAIMER, Report
    d = Report()
    d.heading("DRAFT redline - proposals not yet approved", 18)
    d.line_of(f"Contract: {name}\n{DISCLAIMER}", style="B")
    for title_, level, score, old, new in rows:
        d.heading(f"{title_} - {level} {score}/10", 12)
        d.line_of(old, style="S", color=(200, 0, 0))
        d.line_of(new, color=(0, 128, 0))
    return bytes(d.output())

def decision_console(clauses, decided):
    """How many clauses have a decision, one segment per clause in its risk colour."""
    done = len(decided) == len(clauses)
    cells = "".join(f'<i class="{"on" if c["id"] in decided else ""}" style="--c:{LEVELS[c["level"]]}" title="{escape(c["title"])}"></i>'
                    for c in sorted(clauses, key=lambda c: -c["score"]))
    message = "All clauses decided. Ready for final approval." if done else "Decide each clause to unlock final approval."
    ui.html(f'<div class="console{" done" if done else ""}"><div class="top"><div><em>DECISION CONSOLE</em><span>{message}</span></div>'
            f'<b class="count">{len(decided)}/{len(clauses)}</b></div><div class="cells">{cells}</div></div><div style="height:14px"></div>')

def clause_dashboard(name, clauses, status, times, links, ai_ran, runs, reviews_, current, report=None):
    """The top of Clause review. runs: earlier health scores; reviews_: [(id, name)] for the selector."""
    n = len(clauses)
    ordered = sorted(clauses, key=lambda c: -c["score"])
    count = {k: sum(c["level"] == k for c in clauses) for k in LEVELS}
    score, top = _score(clauses), ordered[0]["score"]
    label, tone = (("Looks Healthy", "#2ef2a0") if score >= 67 else ("Needs Work", "#ffa928") if score >= 40 else ("Risky as Written", "#ff4d79"))
    conflicts = sum(x["kind"] == "conflicts" for x in links) if ai_ran else "–"
    done = bool(report)

    # header
    head_ = (_text(214, 24, "›  ›", 17, "#c9d4ff") + _text(248, 24, "Clause Review", 15) +
             '<g filter="url(#glow)"><rect x="223" y="46" width="36" height="46" rx="6" fill="#2a1470" stroke="#c06bff" stroke-width="3"/>'
             '<rect x="232" y="41" width="18" height="10" rx="3" fill="#8b4dff" stroke="#e3b0ff"/></g>' + _icon(229, 58, "M2 2h18M2 9h9M2 16h7", "#e9d5ff") +
             '<circle cx="250" cy="80" r="9" fill="#2a1470" stroke="#fff" stroke-width="2.5"/><path d="M256 87l10 10" stroke="#fff" stroke-width="3" stroke-linecap="round"/>' +
             _text(290, 68, "Clause Review", 34, weight=800) + _text(291, 92, "AI-powered clause analysis, risk scoring and review progress.", 15, "#dbe3ff"))
    ribbons = "".join(f'<path d="M{520 + i * 9} -20C{700 + i * 6} {30 + i * 4} {760} {120 - i * 3} {900} {84 - i * 2}S{1080} {-10 + i * 5} {1240 - i * 5} -20" fill="none" stroke="url(#rib)" stroke-width="{3 if i % 3 == 0 else 1}" opacity="{.75 - i * .08}"/>' for i in range(8))
    short = name if len(name) <= 20 else name[:19] + "…"
    bar = (_card(1115, 27, 316, 45, "#5d7cff", 22) + _icon(1135, 40, "M2 0h10l5 5v15H2zM6 9h7M6 13h7", "#8fe9ff") +
           _text(1167, 53, f"Contract: {short}", 15) + _icon(1400, 46, "M0 0l7 7 7-7"))
    for i, (act, d, tip) in enumerate((("dl", "M10 2v11M5 9l5 5 5-5M3 18h14", "Download"), ("share", "M14 4a3 3 0 106 0 3 3 0 10-6 0M0 11a3 3 0 106 0 3 3 0 10-6 0M14 18a3 3 0 106 0 3 3 0 10-6 0M6 10l8-5M6 13l8 4", "Copy link"), ("full", "M2 7V2h5M13 2h5v5M18 13v5h-5M7 18H2v-5", "Full screen"))):
        x = 1447 + i * 47
        bar += f'<g class="hit" data-act="{act}"><title>{tip}</title>{_card(x, 29, 36, 37, "#5d7cff", 10)}{_icon(x + 8, 37, d)}</g>'

    # pipeline
    icons = {"ingest": "M2 0h14l8 8v26H2zM7 14h12M7 20h12M7 26h8", "extract": "M3 6a5 5 0 1010 0 5 5 0 10-10 0M3 28a5 5 0 1010 0 5 5 0 10-10 0M12 10l20 18M12 24L32 6",
             "research": "M18 0l18 9-18 9L0 9zM0 18l18 9 18-9M0 27l18 9 18-9", "negotiate": "M0 10l9-6 9 5 9-5 9 6-4 14-9 9-5-3-5 3-9-9zM18 9l-7 9 5 3 6-5 9 9",
             "critic": "M5 12h26v20H5zM18 12V4M15 4h6M11 20h1M24 20h1M13 26h10M0 18v8M36 18v8", "human": "M11 9a7 7 0 1014 0 7 7 0 10-14 0M4 34c1-18 27-18 28 0z",
             "finalise": "M18 0l16 9v18l-16 9-16-9V9zM2 9l16 9 16-9M18 18v18"}
    tints = {"ingest": "#58c8ff", "extract": "#b26bff", "research": "#8b7bff", "negotiate": "#ffc14d", "critic": "#ffb84d", "human": "#ff6be8", "finalise": "#b88bff"}
    xs = (325, 524, 720, 924, 1120, 1311, 1493)
    # its own opaque deck, so the background never shows through the pipeline
    pipe = ('<rect x="214" y="105" width="1364" height="116" rx="22" fill="#050a22" stroke="url(#line)" stroke-width="3" filter="url(#edge)"/>'
            '<path d="M325 135H1493" stroke="#2a3160" stroke-width="8" stroke-linecap="round"/>')
    for k, (x, (key, text)) in enumerate(zip(xs, ui.STAGES.items())):
        state = status.get(key, "Pending")
        colour = {"Completed": "#2ef2a0", "Running": "#38e8ff", "Failed": "#ff4d79"}.get(state, "#7f89b8")
        if k and state != "Pending":  # the rail lights up as far as the review has reached
            pipe += f'<path d="M{xs[k - 1] + 27} 135H{x - 27}" stroke="{colour}" stroke-width="8" filter="url(#glow)"/>'
        if state == "Running":
            pipe += f'<circle cx="{x}" cy="135" r="33" fill="none" stroke="{colour}" stroke-width="3" class="pulse"/>'
        ring_ = "#8a93c4" if state == "Pending" else colour
        pipe += (f'<circle cx="{x}" cy="135" r="26" fill="#111a48" stroke="{ring_}" stroke-width="3.5" filter="url(#glow)"/>'
                 + _icon(x - 13, 123, icons[key], "#fff" if state != "Pending" else "#aab4e0", .72, 3.6))
        if state in ("Completed", "Failed"):
            mark = "M-4 0l3 3 6-6" if state == "Completed" else "M-3 -3l6 6M3 -3l-6 6"
            pipe += f'<circle cx="{x + 23}" cy="153" r="9" fill="{colour}" stroke="#050a22" stroke-width="2"/>{_icon(x + 23, 153, mark, "#04130c", 1, 2.8)}'
        shown = f"{state}, {times[key]:.1f}s" if key in times else state
        pipe += _text(x, 187, {"extract": "Clause Extraction", "ingest": "PDF Ingestion", "human": "Human Review"}.get(key, text), 17, "#fff", 800, "middle")
        pipe += _text(x, 210, shown, 14.5, colour if state != "Pending" else "#c3cbf0", 700, "middle")

    # Mobile-only 2-row gamified pipeline (snake path: Row 1 left->right, curve down, Row 2 right->left)
    stage_items = list(ui.STAGES.items())
    m_pos = [(66, 62), (178, 62), (290, 62), (402, 62), (346, 174), (234, 174), (122, 174)]
    pipe_mob = (
        '<rect x="6" y="6" width="456" height="236" rx="20" fill="#050a22" stroke="url(#line)" stroke-width="2.5"/>'
        '<path d="M66 62 H402 C446 62 446 174 402 174 H122" fill="none" stroke="#2a3160" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    for k, ((mx, my), (key, text)) in enumerate(zip(m_pos, stage_items)):
        state = status.get(key, "Pending")
        colour = {"Completed": "#2ef2a0", "Running": "#38e8ff", "Failed": "#ff4d79"}.get(state, "#7f89b8")
        if k and state != "Pending":
            px, py = m_pos[k - 1]
            if k == 4:
                pipe_mob += f'<path d="M{px} {py} C446 {py} 446 {my} 402 {my} H{mx}" fill="none" stroke="{colour}" stroke-width="7" stroke-linecap="round"/>'
            else:
                pipe_mob += f'<path d="M{px} {py} L{mx} {my}" stroke="{colour}" stroke-width="7" stroke-linecap="round"/>'
        if state == "Running":
            pipe_mob += f'<circle cx="{mx}" cy="{my}" r="28" fill="none" stroke="{colour}" stroke-width="2.5" class="pulse"/>'
        ring_ = "#8a93c4" if state == "Pending" else colour
        pipe_mob += (f'<circle cx="{mx}" cy="{my}" r="21" fill="#111a48" stroke="{ring_}" stroke-width="3"/>'
                     + _icon(mx - 10, my - 10, icons[key], "#fff" if state != "Pending" else "#aab4e0", .56, 3.6))
        if state in ("Completed", "Failed"):
            mark = "M-3.5 0l2.5 2.5 5-5" if state == "Completed" else "M-2.5 -2.5l5 5M2.5 -2.5l-5 5"
            pipe_mob += f'<circle cx="{mx + 18}" cy="{my + 15}" r="7.5" fill="{colour}" stroke="#050a22" stroke-width="1.8"/>{_icon(mx + 18, my + 15, mark, "#04130c", .95, 2.6)}'
        lbl = {"extract": "Extraction", "ingest": "Ingestion", "human": "Human", "research": "Hybrid RAG", "negotiate": "Negotiation", "critic": "Critic", "finalise": "Finalise"}.get(key, text)
        shown = f"{times[key]:.1f}s" if key in times else state
        pipe_mob += _text(mx, my + 37, lbl, 12.5, "#fff", 800, "middle")
        pipe_mob += _text(mx, my + 52, shown, 10.5, colour if state != "Pending" else "#c3cbf0", 700, "middle")

    # score cards
    def ring(cx, cy, r, value, colour, width, track="#26304f"):
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{track}" stroke-width="{width}"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{colour}" stroke-width="{width}" pathLength="100" stroke-dasharray="{value} 100" transform="rotate(-90 {cx} {cy})" filter="url(#glow)" class="draw"/>')
    info = lambda x, y, tip: f'<g><title>{tip}</title><circle cx="{x}" cy="{y}" r="9" fill="transparent" stroke="#c9d4ff" stroke-width="1.5"/>{_text(x, y + 4.5, "i", 13, "#c9d4ff", 700, "middle")}</g>'
    health_ = (_card(214, 241, 507, 169, '#ff9f2e', tint='amber') + '<ellipse cx="331" cy="402" rx="108" ry="17" fill="none" stroke="#4f8cff" stroke-width="3" filter="url(#glow)"/><ellipse cx="331" cy="402" rx="80" ry="11" fill="none" stroke="#b26bff" stroke-width="2"/>'
               '<circle cx="332" cy="329" r="86" fill="none" stroke="#3c7bff" stroke-width="3" filter="url(#glow)" opacity=".8"/>' + ring(332, 329, 68, score, tone, 14, "#2b55c8") +
               _text(332, 328, score, 40, weight=800, anchor="middle") + _text(332, 356, "/ 100", 18, weight=700, anchor="middle") +
               _text(455, 296, label, 30, tone, 800) + _text(456, 325, "Health score out of 100, from the AI", 14, "#e3e9ff") +
               _text(456, 343, f"scores of {n} reviewed clauses.", 14, "#e3e9ff") + info(692, 269, "100 minus 10 times the average clause risk") +
               '<path d="M463 396C490 394 495 375 514 375S540 392 566 391S600 378 622 381S650 390 692 380V398H463Z" fill="#2f6bff" opacity=".28"/>'
               '<path d="M463 396C490 394 495 375 514 375S540 392 566 391S600 378 622 381S650 390 692 380" fill="none" stroke="#58c8ff" stroke-width="2"/>')
    high_ = (_card(739, 241, 226, 169, '#ffd93d', tint='gold') + ring(819, 325, 52, top * 10, "#ffd93d", 13, "#8b8f9c") + _text(819, 332, f"{top}/10", 23, "#ffe27a", 800, "middle") +
             _text(887, 321, "Highest", 13, weight=700) + _text(887, 342, "clause risk", 13, weight=700) + info(938, 268, "The single riskiest clause"))
    counts_ = _card(978, 241, 213, 169, '#ff4fa3', tint='pink')
    for i, (level, icon) in enumerate((("High", "M11 1l10 18H1zM11 8v5M11 16v.5"), ("Medium", "M11 1l10 18H1zM11 8v5M11 16v.5"), ("Low", "M11 1l9 3v6c0 6-4 9-9 11-5-2-9-5-9-11V4zM7 10l3 3 5-6"))):
        y, c = 254 + i * 49.5, LEVELS[level]
        counts_ += (f'<g class="hit" data-level="{level}">{_card(986, y, 193, 42, c, 9, "url(#card)")}{_icon(996, y + 10, icon, c, 1.1, 2)}'
                    f'{_text(1033, y + 27, level + " risk", 14.5, weight=700)}{_text(1166, y + 28, count[level], 21, c, 800, "end")}</g>')

    def spin(cx, cy, r, colour, dash, seconds, turn=360, width=2):
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-dasharray="{dash}" opacity=".85" pointer-events="none">'
                f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{turn} {cx} {cy}" dur="{seconds}s" repeatCount="indefinite"/></circle>')
    health_ += spin(332, 329, 90, "#ff7be9", "60 500", 6, width=3)
    high_ += spin(819, 325, 63, "#ffd93d", "2 9", 12)

    health_ += _hud_tag(214, 241, 507, "VITALS", "#ffb04d")
    high_ += _hud_tag(739, 241, 226, "PEAK THREAT", "#ffd93d")
    counts_ += _hud_tag(978, 241, 213, "THREAT MATRIX", "#ff6bb5")

    # contract artwork
    page = "M1327 262L1445 236L1412 402L1292 392Z"
    art = ('<ellipse cx="1388" cy="408" rx="172" ry="30" fill="none" stroke="#7a4dff" stroke-width="3" filter="url(#glow)"/><ellipse cx="1388" cy="402" rx="128" ry="21" fill="#1b0f55" stroke="#c06bff" stroke-width="2"/><ellipse cx="1388" cy="398" rx="82" ry="12" fill="none" stroke="#58c8ff" stroke-width="2"/>')
    for x, y, w_ in ((1256, 262, 54), (1221, 318, 70), (1486, 258, 48), (1500, 305, 58)):
        art += f'<g class="float" opacity=".8"><path d="M{x} {y + 9}l{w_} -12v36l-{w_} 11z" fill="#14307a" stroke="#4fb4ff"/>' + "".join(f'<path d="M{x + 9} {y + 18 + k * 8}l{w_ - 18} -4" stroke="#9fdcff" stroke-width="2.5"/>' for k in range(3)) + "</g>"
    art += ('<g class="float">' + "".join(f'<path d="{page}" transform="translate({d} {-d / 3})" fill="#2a1c8c" stroke="#a97bff"/>' for d in (21, 14, 7)) +
            f'<path d="{page}" fill="url(#paper)" stroke="#cfe4ff" stroke-width="2.5" filter="url(#glow)"/>' +
            _text(1340, 279, "CONTRACT", 15, weight=800, extra='transform="rotate(-10 1340 279)"') + _text(1338, 297, "ANALYSIS", 15, weight=800, extra='transform="rotate(-10 1338 297)"') +
            "".join(f'<path d="M{1327 - i * 4} {318 + i * 16}l{(74, 84, 66, 76)[i]} -10" stroke="#dbe9ff" stroke-width="4" stroke-linecap="round"/>' for i in range(4)) +
            '<circle cx="1411" cy="362" r="28" fill="#3fb6ff55" stroke="#e8f4ff" stroke-width="6" filter="url(#glow)"/><path d="M1431 383l24 26" stroke="#c9a6ff" stroke-width="11" stroke-linecap="round"/></g>')

    # risk chart
    step = min(30.7, 306.6 / n)
    chart = _card(214, 434, 909, 399, '#39c6ff', tint='cyan') + ('<rect x="236" y="447" width="23" height="25" rx="5" fill="#3d1d8c" stroke="#c06bff" stroke-width="2"/>' + _icon(241, 454, "M2 2h9M2 7h9M2 12h6", "#fff", 1, 1.6)) + _text(274, 467, "Clause risk score (0–10)", 18, weight=800) + info(522, 461, "Click a bar to open that clause below")
    for k in range(11):
        x = 423 + k * 60.7
        chart += f'<path d="M{x} 488V797" stroke="#ffffff14"/><path d="M{x} 797v5" stroke="#aab4d8"/>{_text(x, 819, k, 13, "#dbe3ff", anchor="middle")}'
    chart += '<path d="M423 797H1030" stroke="#aab4d8" stroke-width="1.5"/>'
    for i, c in enumerate(ordered):
        y, colour, w_ = 488 + i * step, LEVELS[c["level"]], c["score"] * 61.1
        label_ = f"{c['id']} {c['title']}"
        label_ = label_ if len(label_) <= 23 else label_[:22] + "…"
        mid, h = y + step / 2, min(19, step - 5)
        chart += (f'<g class="hit bar" data-clause="{escape(c["title"])}"><title>{escape(c["title"])}: {c["score"]}/10. Click to open</title>'
                  f'<rect x="214" y="{y}" width="900" height="{step}" fill="transparent"/>' + _text(404, mid + 5, label_, 13.5, anchor="end") +
                  f'<rect x="423" y="{mid - h / 2}" width="{w_:.0f}" height="{h}" rx="4" fill="url(#b{c["level"]})" stroke="{colour}" filter="url(#glow)" class="grow"/>' +
                  _text(423 + w_ + 13, mid + 5, f"{c['score']:.1f}", 15, weight=800) +
                  f'<rect x="1037" y="{mid - min(11, step / 2 - 1)}" width="62" height="{min(22, step - 2)}" rx="6" fill="{colour}22" stroke="{colour}"/>' +
                  _text(1068, mid + 4.5, c["level"], 12.5, colour, 700, "middle") + "</g>")

    # insights
    notes = [(f"{ordered[0]['title']} ({ordered[0]['id']})", f" is the riskiest clause ({top:.1f}/10).")]
    if n > 1:
        second = ordered[1]
        notes.append((f"{second['title']} ({second['id']})", f" is next, {second['level'].lower()} risk ({second['score']:.1f}/10)."))
    notes += [("", f"{count['High']} high-risk and {count['Medium']} medium-risk clauses need attention."), ("", f"Overall health score: {score}/100 ({label}).")]
    rows = "".join(f'<div><i></i><p><b>{escape(b)}</b>{escape(t)}</p></div>' for b, t in notes)
    insights = (_card(1148, 456, 423, 172, '#2ef2c0', tint='teal') + '<circle cx="1182" cy="480" r="12" fill="none" stroke="#4fe3ff" stroke-width="3" filter="url(#glow)"/><circle cx="1182" cy="480" r="4" fill="#4fe3ff"/>' +
                _text(1210, 486, "Key insights", 19, weight=800) + f'<foreignObject x="1170" y="503" width="390" height="120"><div xmlns="http://www.w3.org/1999/xhtml" class="notes">{rows}</div></foreignObject>')

    # quick actions
    actions = _card(1148, 642, 423, 192, '#d45bff', tint='violet') + _icon(1172, 653, "M10 0L1 14h6l-2 10 11-15h-6z", "#c06bff", 1, 2) + _text(1208, 671, "Quick actions", 18, weight=800)
    for i, (act, text, c, fill, icon) in enumerate((("high", f"Review high-risk ({count['High']})", "#ff4d9d", "#4a0f3f", "M3 15l1-4 9-9 3 3-9 9zM2 18h15"),
                                                    ("template", "Compare with template", "#4f9dff", "#0b2466", "M2 2h15v15H2zM6 8h7M6 12h7"),
                                                    ("redline", "Download report" if done else "Generate redlines", "#a76bff", "#2a0f66", "M3 15l1-4 9-9 3 3-9 9zM9 18h8"))):
        y = 690 + i * 47.5
        actions += (f'<g class="hit" data-act="{act}">{_card(1169, y, 383, 36, c, 9, fill)}<g transform="translate(560 0)"></g>'
                    f'<foreignObject x="1169" y="{y}" width="383" height="36"><div xmlns="http://www.w3.org/1999/xhtml" class="qa"><svg viewBox="0 0 19 20" width="17" height="18">{_icon(0, 0, icon)}</svg>{escape(text)}</div></foreignObject></g>')

    # bottom stats
    stats = _card(214, 852, 750, 108, '#4f8cff', tint='blue')
    for i, (value, text, c, icon, x, tip) in enumerate(((n, "Total clauses", "#58c8ff", "M16 0l16 8-16 8L0 8zM0 16l16 8 16-8M0 24l16 8 16-8", 273, "Reviewed clauses"),
            (len(links), "Relationships", "#7fb4ff", "M14 22l12-12M12 14l-8 8a8 8 0 0011 11l8-8M28 22l8-8A8 8 0 0025 3l-8 8", 460, "Cross-references and shared topics"),
            (len(_topics(clauses)), "Clusters", "#b06bff", "M11 6a6 6 0 1012 0 6 6 0 10-12 0M1 27a5 5 0 1010 0 5 5 0 10-10 0M23 27a5 5 0 1010 0 5 5 0 10-10 0M14 11L8 23M20 11l6 12M11 27h12", 645, "Clause topic groups"),
            (conflicts, "Conflicts", "#ff4d6d", "M18 1l17 31H1zM18 12v9M18 26v1", 827, "Found by the AI check in Constellation" if ai_ran else "Not checked yet. Click to run the AI check in Constellation"))):
        stats += (f'<g class="hit" data-act="sky"><title>{tip}</title><rect x="{x - 8}" y="862" width="150" height="86" fill="transparent"/><g filter="url(#glow)">{_icon(x, 873, icon, c, 1, 3)}</g>'
                  f'{_text(x + 54, 899, value, 26, c if text == "Conflicts" else "#fff", 800)}{_text(x + 40, 937, text, 15, "#e3e9ff", anchor="middle")}</g>')
    for x in (408, 593, 773):
        stats += f'<path d="M{x} 876v62" stroke="#ffffff22"/>'
    past = (runs or [score])[-8:]
    lo, hi = min(past), max(past)
    pts = [(1032 + i * 307 / max(len(past) - 1, 1), 915 if hi == lo else 930 - 44 * (v - lo) / (hi - lo)) for i, v in enumerate(past)]
    if len(pts) == 1:
        pts = [(1032, pts[0][1]), (1339, pts[0][1])]
    path = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    change = past[-1] - past[-2] if len(past) > 1 else 0
    trend = (_card(981, 852, 590, 108, '#ff6be8', tint='pink') + _text(1024, 881, "Risk trend", 15, weight=800) + f'<path d="{path}L1339 948H1032Z" fill="#8b2cff" opacity=".2"/><path d="{path}" fill="none" stroke="#c46bff" stroke-width="3" filter="url(#glow)"/>' +
             "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#f0d8ff"><title>Health {v}</title></circle>' for (x, y), v in zip(pts, past)) +
             '<path d="M1376 872v68" stroke="#ffffff22"/>' + _text(1453, 909, score, 37, "#ffd24d", 800, "middle") + _text(1505, 906, "↑" if change > 0 else "↓" if change < 0 else "→", 32, anchor="middle") +
             _text(1470, 938, "Current score", 15, "#e3e9ff", anchor="middle"))

    chart += _hud_tag(214, 434, 909, "RISK SCANNER // ONLINE", "#4fd2ff")
    insights += _hud_tag(1148, 456, 423, "AI INTEL", "#2ef2c0")
    actions += _hud_tag(1148, 642, 423, "COMMAND DECK", "#e07bff")
    stats += _hud_tag(214, 852, 750, "TELEMETRY", "#7fb0ff")
    trend += _hud_tag(981, 852, 590, "SIGNAL TRACE", "#ff8cee")

    defs = ('<svg width="0" height="0" style="position:absolute"><defs>'
            '<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#111a4d"/><stop offset="1" stop-color="#090b2a"/></linearGradient>'
            '<linearGradient id="paper" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#5fd0ff"/><stop offset=".5" stop-color="#3a55e0"/><stop offset="1" stop-color="#7a2fd0"/></linearGradient>'
            '<linearGradient id="rib" gradientUnits="userSpaceOnUse" x1="200" y1="0" x2="1580" y2="0"><stop stop-color="#19d3ff"/><stop offset=".45" stop-color="#7a4dff"/><stop offset="1" stop-color="#e14bd8"/></linearGradient>'
            '<linearGradient id="line" gradientUnits="userSpaceOnUse" x1="250" y1="0" x2="1462" y2="0"><stop stop-color="#2ef2a0"/><stop offset=".25" stop-color="#22e6ff"/><stop offset=".5" stop-color="#6d8bff"/><stop offset=".7" stop-color="#d45bff"/><stop offset=".85" stop-color="#ff5ca8"/><stop offset="1" stop-color="#5a5f8a"/></linearGradient>'
            + "".join(f'<linearGradient id="b{k}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
                      for k, a, b in (("High", "#ff7aa8", "#e8265c"), ("Medium", "#ffd25a", "#f28c00"), ("Low", "#6dffb0", "#12c977"))) +
            "".join(f'<linearGradient id="t{k}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{v}"/><stop offset=".6" stop-color="#0b0d33"/><stop offset="1" stop-color="{v}"/></linearGradient>' for k, v in TINT_STOPS.items()) +
            '<linearGradient id="holoText" gradientUnits="userSpaceOnUse" x1="290" x2="530" y1="0" y2="0" spreadMethod="reflect"><stop stop-color="#fff"/><stop offset=".5" stop-color="#7ff0ff"/><stop offset="1" stop-color="#e29bff"/>'
            '<animate attributeName="x1" values="290;770" dur="4s" repeatCount="indefinite"/><animate attributeName="x2" values="530;1010" dur="4s" repeatCount="indefinite"/></linearGradient>'
            '<linearGradient id="shine"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".75" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>'
            '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#4fb4ff" stop-opacity=".55"/><stop offset="1" stop-color="#4fb4ff" stop-opacity="0"/></linearGradient>'
            '<filter id="glow" filterUnits="userSpaceOnUse" x="150" y="-40" width="1500" height="1060"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="edge" filterUnits="userSpaceOnUse" x="150" y="-40" width="1500" height="1060"><feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="#6a4dff" flood-opacity=".55"/></filter>'
            '</defs></svg>')
    css = """<style>*{box-sizing:border-box}body{margin:0;background:transparent;color:#fff;font-family:'Segoe UI',Roboto,'Source Sans 3','Source Sans Pro',system-ui,sans-serif}
.d{position:relative;width:100%;aspect-ratio:1391/966}.pn{position:absolute}.pn>svg{width:100%;height:100%;display:block;overflow:visible}.pipe-mob{display:none}
.hit{cursor:pointer}.hit:hover{filter:brightness(1.35)}#pick{position:absolute;left:66.14%;top:2.8%;width:22.7%;height:4.66%;opacity:0;cursor:pointer;font-size:15px}#pick option{color:#000}
.notes div{display:flex;gap:10px;align-items:flex-start;margin-bottom:6px;font-size:14.5px;font-weight:600;line-height:1.25}.notes i{width:9px;height:9px;flex:none;margin-top:4px;border-radius:50%;background:#2ef2c0;box-shadow:0 0 8px #2ef2c0}.notes p{margin:0;color:#e3e9ff}.notes b{color:#fff}
.qa{height:36px;display:flex;align-items:center;justify-content:center;gap:10px;font-size:16px;font-weight:800}
.pulse{animation:p 1.6s ease-in-out infinite alternate}@keyframes p{to{opacity:.15}}.float{animation:fl 3.5s ease-in-out infinite alternate}@keyframes fl{to{transform:translateY(-6px)}}
.grow{transform-box:fill-box;transform-origin:left;animation:g 1s ease-out}@keyframes g{from{transform:scaleX(0)}}
#toast{position:fixed;right:12px;top:80px;background:#1a1460;border:1px solid #8b5cff;border-radius:10px;padding:8px 14px;font-size:14px;display:none}
@media(max-width:700px){
  .d{aspect-ratio:auto;display:flex;flex-direction:row;flex-wrap:wrap;gap:10px;align-items:stretch}
  .pn{position:static;width:100%!important;height:auto!important;order:5}
  .pn>svg{height:auto}
  .hd{order:0;margin-top:20px}
  .tb{display:none}
  .pipe-desk{display:none!important}.pipe-mob{display:block!important;order:2;overflow:visible!important}.pipe-mob>svg{width:100%!important;height:auto!important}
  .hl{order:3}
  .hi{order:4;width:calc(50% - 5px)!important;display:flex;align-items:center}
  .hi>svg{width:100%!important;height:auto!important;max-height:none!important}
  .cn{order:4;width:calc(50% - 5px)!important;display:flex;align-items:center}
  .cn>svg{width:100%!important;height:auto!important;max-height:none!important}
  .art,.rb{display:none}
  .ch{overflow-x:hidden!important}
  .ch>svg{width:100%!important;height:auto!important}
  .st{overflow-x:hidden!important}
  .st>svg{width:100%!important;height:auto!important}
  .tr{overflow-x:hidden!important}
  .tr>svg{width:100%!important;height:auto!important}
  #pick{position:static;width:100%;height:40px;opacity:1;background:#0b1240;color:#fff;border:1px solid #5d7cff;border-radius:10px;order:1;padding:0 10px}
}
#net{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.hd text[font-size="34"]{fill:url(#holoText);filter:drop-shadow(0 0 8px #7a5cff)}
.corner{animation:blink 2.2s ease-in-out infinite alternate}@keyframes blink{to{opacity:.35}}
.d::before{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(30% 22% at 18% 34%,#ff8a2b2e,transparent),radial-gradient(28% 30% at 42% 66%,#19c8ff30,transparent),radial-gradient(26% 24% at 88% 28%,#ff3fd036,transparent),radial-gradient(24% 20% at 86% 78%,#21f0b026,transparent);animation:aurora 7s ease-in-out infinite alternate}@keyframes aurora{to{filter:hue-rotate(45deg)}}
.hit{transition:filter .2s}.qa{letter-spacing:.3px}.hit:active{opacity:.7}
@media(max-width:700px){#net{display:none}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"""
    options = "".join(f'<option value="{i}"{" selected" if t == current else ""}>{escape(str(label_))}</option>' for i, (t, label_) in enumerate(reviews_))
    body = (_panel("rb", 195, 0, 1391, 120, ribbons) + _panel("hd", 205, 0, 600, 104, head_) + _panel("tb", 1105, 20, 481, 58, bar) +
            _panel("pipe pipe-desk", 205, 104, 1381, 118, pipe) + _panel("pipe pipe-mob", 0, 0, 468, 248, pipe_mob) + _panel("hl", 210, 236, 515, 190, health_) + _panel("hi", 735, 236, 234, 180, high_) +
            _panel("cn", 974, 236, 221, 180, counts_) + _panel("art", 1205, 228, 381, 218, art) + _panel("ch", 208, 428, 921, 411, chart) +
            _panel("ki", 1142, 450, 435, 184, insights) + _panel("qk", 1142, 636, 435, 204, actions) + _panel("st", 208, 846, 762, 120, stats) + _panel("tr", 975, 846, 602, 120, trend))
    pdf = report or draft_redline(name, tuple((c["title"], c["level"], c["score"], c["text"], c["counter_clause"]) for c in ordered))
    summary = "Clause,Level,Score\n" + "".join(f'"{c["id"]} {c["title"].replace(chr(34), chr(39))}",{c["level"]},{c["score"]}\n' for c in ordered)
    files = {"dl": ["data:text/csv;charset=utf-8;base64," + base64.b64encode(summary.encode("utf-8-sig")).decode(), "clause_risk.csv"],
             "redline": ["data:application/pdf;base64," + base64.b64encode(pdf).decode(), "contraduo_review.pdf" if done else "contraduo_draft_redline.pdf"]}
    script = f"<script>const F={js(files)};" + """const P=()=>parent.document;
const press=k=>P().querySelector('.st-key-'+k+' button')?.click();
const toast=t=>{const e=document.getElementById('toast');e.textContent=t;e.style.display='block';setTimeout(()=>e.style.display='none',2600)};
const save=k=>{const a=document.createElement('a');[a.href,a.download]=F[k];document.body.append(a);a.click();a.remove()};
function open_(match){const s=[...P().querySelectorAll('.st-key-cr_below [data-testid="stExpander"] summary')].filter(x=>match(x.textContent));
s.forEach(x=>{if(!x.parentElement.open)x.click()});s[0]?.scrollIntoView({behavior:'smooth',block:'start'});if(!s.length)toast('No matching clause.')}
document.querySelectorAll('.hit').forEach(e=>e.onclick=()=>{const a=e.dataset.act;
if(e.dataset.clause)return open_(t=>t.trim().endsWith(e.dataset.clause));
if(e.dataset.level)return open_(t=>t.includes(e.dataset.level+' '));
if(a=='high')return open_(t=>t.includes('High '));if(a=='template')return press('cr_template');if(a=='sky')return press('cr_sky');
if(a=='dl'||a=='redline')return save(a);
if(a=='share'){const url=parent.location.href;(parent.navigator.clipboard?.writeText(url)||Promise.reject()).then(()=>toast('Link copied. It opens for your account only.'),()=>toast('Copy the link from the address bar.'));return}
if(a=='full'){const d=P();d.fullscreenElement?d.exitFullscreen():d.documentElement.requestFullscreen().catch(()=>toast('Press F11 for full screen.'))}});
document.getElementById('pick').onchange=e=>press('cr_pick'+e.target.value);
const still=matchMedia('(prefers-reduced-motion:reduce)').matches,D=document.querySelector('.d'),NS='http://www.w3.org/2000/svg';
if(still)document.querySelectorAll('svg').forEach(x=>x.pauseAnimations&&x.pauseAnimations());else{
// drifting particles with links between close ones, plus a scan line
const cv=document.createElement('canvas');cv.id='net';D.prepend(cv);const g=cv.getContext('2d'); // behind the cards

const pts=Array.from({length:60},()=>[Math.random(),Math.random(),(Math.random()-.5)*.0005,-.0002-Math.random()*.0006]);
(function draw(){const w=cv.clientWidth,h=cv.clientHeight;if(w){if(cv.width!=w){cv.width=w;cv.height=h}g.clearRect(0,0,w,h);
pts.forEach((p,i)=>{p[0]=(p[0]+p[2]+1)%1;p[1]=(p[1]+p[3]+1)%1;const x=p[0]*w,y=p[1]*h;g.fillStyle=i%3?'#7fe9ff':'#d79bff';g.globalAlpha=.7;g.beginPath();g.arc(x,y,1.1+i%3*.6,0,7);g.fill();
for(let j=i+1;j<pts.length;j++){const X=pts[j][0]*w,Y=pts[j][1]*h,d=Math.hypot(X-x,Y-y);if(d<95){g.globalAlpha=.25*(1-d/95);g.strokeStyle='#8fb8ff';g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke()}}})}requestAnimationFrame(draw)})();
// scores count up from zero
document.querySelectorAll('.hl text,.st text,.tr text,.cn text').forEach(t=>{const v=t.textContent,n=+v;if(!/^[0-9]+$/.test(v)||+t.getAttribute('font-size')<21)return;const t0=performance.now();
(function step(now){const k=Math.min(1,(now-t0)/1400);t.textContent=Math.round(n*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(step)})(t0)})}
const _toTop=()=>{try{const P=parent.document;for(const sel of ['[data-testid="stMain"]','[data-testid="stAppViewContainer"]','section.main','.main']){const el=P.querySelector(sel);if(el)el.scrollTop=0;}parent.window.scrollTo(0,0);}catch(e){}};const _resetOnce=()=>{_toTop();setTimeout(_toTop,120);setTimeout(_toTop,350);};_resetOnce();addEventListener('load',_resetOnce);const fit=()=>{const h=D.offsetHeight;if(h){const H=(h+10)+'px';frameElement.style.height=H;const w=frameElement.closest('[data-testid="stElementContainer"]');if(w){w.style.height='auto';w.style.flexBasis='auto';frameElement.parentElement.style.height=H}}};new ResizeObserver(fit).observe(document.querySelector('.d'));fit()</script>"""
    ui.html(cosmos_css() + DASH_PAGE)
    if st.session_state.get("nav") == "Clause review":  # deeper violet backdrop, on this page only
        ui.html(DASH_BACKDROP)
        ui.html(_scenery())
    components.html(css + defs + f'<div class="d">{body}<select id="pick" aria-label="Contract">{options}</select></div><div id="toast"></div>' + script, height=880, scrolling=False)
    with st.container(key="cr_hidden"):  # the drawing presses these, so navigation stays inside Streamlit
        st.button("template", key="cr_template", on_click=ui.go, args=("Compliance",))
        st.button("sky", key="cr_sky", on_click=ui.go, args=("Constellation",))
        for i, (t, _) in enumerate(reviews_):
            st.button(str(i), key=f"cr_pick{i}", on_click=ui.open_review, args=(t,))


# ---- Deal pages: Decoded, Simulator, Fairness, Fine Print. Local rules only, no model call ----
SAMPLE = [
    "The Tenant shall pay a monthly rent of Rs. 18,000 by the due date each month.",
    "The Tenant shall pay a refundable security deposit of Rs. 36,000.",
    "This agreement is for a period of 11 months and shall automatically renew unless either party gives notice.",
    "The Tenant shall maintain the property in good condition. The Tenant shall give 30 days' notice to leave early.",
    "The Tenant shall pay a penalty of Rs. 18,000 on early termination of this agreement.",
    "The Landlord shall provide a safe and habitable property. The Landlord shall return the security deposit as per these terms.",
    "The Landlord may deduct from the deposit for damages or dues.",
    "Neither party is liable for delay due to force majeure, including natural disasters, pandemic or war.",
]
# title, pattern, level, meaning, what it does to you
FINE = (
    ("Automatic renewal", r"auto\w*.{0,20}renew|renew\w*.{0,20}automatic", "Medium", "It may continue by itself unless you give notice before the end date.", "bad"),
    ("Early exit penalty", r"(penalt|charge|forfeit|fee).{0,100}(early|terminat)|(early|terminat).{0,100}(penalt|forfeit)", "Medium", "You may have to pay if you end the agreement early.", "bad"),
    ("Deposit deductions", r"deduct.{0,80}deposit|deposit.{0,80}(deduct|forfeit)", "Review", "Money can be cut from your deposit. Check the conditions.", "bad"),
    ("Broad force majeure", r"force majeure|act of god", "Review", "Some events can excuse delay or non-performance.", "ok"),
    ("One-sided changes", r"sole discretion|at any time.{0,40}(change|amend|revise|add)|(change|amend|revise|add).{0,60}at any time", "High", "The other side can change things on its own.", "bad"),
    ("Unlimited liability", r"unlimited.{0,60}liabil|liabil.{0,80}unlimited", "High", "There is no upper limit on what you may owe.", "bad"),
    ("Indemnity", r"indemnif", "Review", "You may have to cover the other side's losses.", "bad"),
    ("Restraint after exit", r"non-?compet|non-?solicit|shall not.{0,80}(compet|solicit)", "Medium", "It limits what you can do, even later.", "bad"),
)

def rupee(v):
    s = f"{int(round(v))}"
    head, tail = s[:-3], s[-3:]
    head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
    return "₹" + (f"{head},{tail}" if head else tail)

def deal_facts(sections, role):
    text = " ".join(" ".join(x.split()) for x in sections)
    lines = [x.strip() for x in re.split(r"(?<=[.;])\s+(?=[A-Z])|\s*//\s*", text) if x.strip()]
    rows, _ = money_map(sections)
    monthly = next((r["amount"] for r in rows if re.search(r"month", r["source"], re.I) and r["kind"] in ("Payment", "Deposit")
                    and re.search(r"\brent\b|salary|fee|pay", r["source"], re.I) and not re.search(r"deposit", r["source"], re.I)), 0)
    deposit = max((r["amount"] for r in rows if r["kind"] == "Deposit"), default=0)
    span = re.search(r"(?:period|term|duration)\D{0,40}?(\d+)\)?\s*(month|year)", text, re.I)
    months = int(span[1]) * (12 if span[2].lower() == "year" else 1) if span else 0
    penalty = next((r["amount"] for r in rows if re.search(r"terminat|early|exit", r["source"], re.I) and r["kind"] in ("Penalty", "Damages", "Payment", "Other")), 0)
    mine, theirs = [], []
    for x in lines:
        m = re.match(r"(?:\d+[.)]\s*)?(?:The\s+)?([A-Z]\w+)\s+(shall|must|will|agrees to)\b", x)
        if m and m[1].lower() not in ("this", "agreement", "it"):
            (mine if m[1].lower() == role.lower() else theirs).append(x)
    found = []
    for title, pattern, level, meaning, side in FINE:
        hit = next((x for x in lines if re.search(pattern, x, re.I)), None)
        if hit:
            found.append({"t": title, "l": level, "m": meaning, "x": hit, "side": side})
    good = [label for label, pattern in (("Clear payment amount stated", r"(Rs\.?|₹|INR)\s?\d"), ("Duration is defined", r"(period|term|duration)\D{0,40}\d+"),
            ("Notice period is defined", r"\d+\)?\s*days?.{0,20}notice|notice.{0,30}\d+\)?\s*days?"), ("Force majeure protection included", r"force majeure"),
            ("Disputes process is stated", r"arbitrat|jurisdiction")) if re.search(pattern, text, re.I)]
    bad = [f for f in found if f["side"] == "bad"]
    cost = sum({"High": 12, "Medium": 8, "Review": 4}[f["l"]] for f in bad)
    fairness = max(20, min(95, 72 + 4 * len(good) - cost))
    bars = [("Your flexibility", max(10, 90 - 10 * len(bad) - (10 if not re.search("notice", text, re.I) else 0))),
            ("Other party's flexibility", min(95, 55 + 10 * len(bad))),
            ("Financial risk for you", min(95, 15 + 12 * sum(bool(re.search(r"penalt|deposit|liabil|indemn", f["t"] + f["x"], re.I)) for f in bad))),
            ("Overall balance", fairness)]
    return {"monthly": monthly, "deposit": deposit, "months": months, "penalty": penalty, "mine": mine[:3], "theirs": theirs[:3],
            "found": found, "good": good, "bad": bad, "fairness": fairness, "bars": bars}

ART = {
    "h1": "data:image/webp;base64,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",
    "h2": "data:image/webp;base64,UklGRh4uAABXRUJQVlA4IBIuAAAQlwCdASrfAMQAPikQh0KhoQpkvw4MAUJQBgw+Fpf+783Ljnt190eQuTUNh3O/2/Vn/tP+v7S/z//xvz/+gL9Wf9L/bvWs/a/37f3f/f+pT+c/3r/hf5f3mf+N+y3vE/0XqF/27+0f+vsPPQU/aj0z/3M+Fv+wf8H9wfgf/ZP/tdmvlsfyb88fyH6H++f3H9rf777eP+H5net/+36Dfyz72fpP77+4H5ofL3/c8Z/jJ/eeoR+M/zT/C/2f9w/7j+7H1s/Hd9Ns3+U/0/+C/r/uKe0/0//G/3z9y/8J8M32X/O9GftV/wvzA+gT9Y/9L/dP3b/r/P6elf7X3BP6D/XP+r/dv8f8N39l/1/81/rP219z30j/1v8d/o/2n+w7+Xf1z/c/4T/O/+X/M////2fe57RPR1/cH//nXa0PbtOPUSDknUI8Jac9547//TmPnnlda2uYQyGaA8PaBfNBXNyilpI4DJhTpIOZE1b9bdji0A/zfg/fxJ/8hiuiYOArJtxazzcXTLIa83JC9XtPRUX+XjxtH/EbHDdV9P7db1uEKLM82rI7X7NKSbvYX/vqzBozvSiFb2WlvUDEjke35a+vwiIIHiNCRj2v/qACdnH3O4vrdcFZZTQZVWq1c96xftO9LeyD3ReubljIK0MCXfq7Wmq86DwPnX6jJyZtE7JQ0ZRVDyM9or9F6+UGFN5QmSeZ36feWydAMp9yz3pRIEyXUg1wQqQJQepi6mEOGTnFYfaqY1bVlPKbEJuDVyXnrVnMeXuQX+HGYGaOfkXPOqX9EslXvkvgEH7sAorPMZFtjlfeArSRWcHs4ThesiDSlj1CP2t7n/OR03Btvv5fkR5AJAyyXBEOFlMofOxWdMHdZWMh8guN+prPihUJX3u95g4SgUwOYcOSbe6li7BilVrLAQqIMlZT5Bcdzm2RNeS6JePaakhbExduXPndMlVnMpgQ1JisTiM0zQ+TghPJ2nLUDtfUeR2M/2FgvJo4v8VTeZk+KJIqz9c4/5HLHAGRVOOovPQ3ViQ7MBK+TM/Nwq0ArhYi2z5QUG85Y4/tUSU8lUabjMulWkfPEQx19vxPWH5W4nhhdlETl/YOrkWgYEljFBb9HIGhACOwk/ZfjRSTBOpD1/uSWQHTPjc8X1skqSYgTJQ3tD3Mv1f57zTGMgG3ElzjbJ6PsCgo9IqlVKYme8tXvidcYysSpwg3B+b5o6YaUGpByDMFYGoIyDcbA8pKT9ShJrWWiROQDXe5ZePQmq1PUv/SRnUlBInsshLmsjKNkVP0yvX8NjKD9GrfjjnlOGHeinXAEGyjUWTbBsnJN7HsnabA1b8jEctpwXURH+3nfaLirgXmPlY3b9AJ/wOEFLwzh2TPyFb6+dekvaQb4hf/CTO8huYdLblSVUQLK8pmBjegmywUOzvml0PrkvqbXA0NuRv9uV+8yEUdXDUa70lPRhvzfF48Xrjuy+MQyS1VSbv2Q4lR1QYcmc4ZaUAkaj75IiXFa5oyzPVJA8UJ4yHeQkb7+ymfTZtl28/MRu1T2iAKEadKpq67EcDgbf3JjTulCEx8L1e9wQxnvHG1WO34lwvqeDI3k8sztktLa0paN+elxbBSeFw5xHjgp3DmAAD+//5l58tCs9eL2ENKP4ZKDYq/97wr51NZZU/UADsQUlBUn9uE1x99As2qdcR5EIVUoKdF9qgjbKxaQOBuBUovtJUKGcs4gvzsKcBx7EQJl2m1NoXxWJlG6EvaRK6w1MtboMWJjA+RIl2Tu3qYqESLQzMmkIXhOyJPlNRsukmjW+LraVjnUgGJ58IU++kg5tntkCBPRvFcQvuWSE1AZs1nDRhj49pCncJNdCRTM4qUTGV44d9xqnLflzus4itOvAga/m+IQVjq2+WDpi8VuMf2dUrnmm7ipDAo4ntrfj1wRL651kZMqRDZr1fmK7e5oKrOjerMNfRVnuIlb1lAPtfs6dvoPIJDOx8Qxq8z43q8+MHJgej3P+3I6yr9Beua4+YLPj145qkW4SFQ5ZcjqlRRRN5fLr3cvF1+obKfOeInGxZmjBz8MIUIgmeb/OlmwD53VgJCHmYAU007LNw5mIoFdrwnSEp8rntAshf/b3q9eUngZO2pk49RRsu7V78/X+UvXbnrEkVmC8O3ZblCZXVoB0vLVnGDwrWdsErlolofLtzDlf5bVhIKWBfo+BbLoaJ/5ayNn2PZWQ9iOV5e6YMrHKASSIJWASFqYVue6Y9aJu1zJwMUb+l/CJ7spwWvTLkj/W95w5m/RBcvnXXTLUlPChcWny5i5l6O9vSG05pfzsiFyWkr1cyybXghsYiMruf/914wgBBA3DH/SPpXZ7/2AYGkZOLGvdqybClzGhmX6aMujh62/OWBfbpY1LXExXhTyMz5m/BViG+KYLEKoI35kF1zSKPWCFauSUyKa7G8j3U65Jt02FmfTA2CfLD3Zd/WgsjGtMowV+Ofe6ZCZVg/MbofmnYjN4MDZuzGryIdaijLCHWLWSkgCKBI1qDqP1tj6sHgUvkBkwiw2k8mpGBv1F/p+w1O4SAM+szMwcetB+Kya8YfuhB+nAsq56T9HCM/JKCqtv+ctoY4uJg/rAC4YNpk7SWn3JuZ6CbAKD8DqumhB+jPKYsHIGGRussLL2paXT5zBhcotbuXRx1FNzigfzmRIQsFwDGmeBzTNg6g6gvsy9NMM/P+BRdnOssIn9m69yzrojmwoZ4q/Es7fy/skrx4zxg6ks/1JfH/XLI93y9zVwDRBb3Umu6gbWGdqfXU81aCQqFR1Bp59+YNjURZgpjxOAb6Y6AKb2/OWI5yla/7qwNco1qe6x+j6y+KnEUf51joHspKgLS6kbYZQ+8HStm8/JumBQN6Go/pxDa7GHwjyBEx2ThHlmHRP5NdnABIr9hDtnFsO8EQ3yVMdBQG26i7jLmNvnL8k45sWvV8LlenwG/iYhjzb1Tn4O1G0d0/3S97ctHP4kRBaN2bO/mzjGXCuQKIc2WvSteQDJXdkRKuNg87y4mLb5x6B38q3Pz17QPfUiKPHqBo1Vtz7t1QETFLYH5dCB1jsUiL4hfILPOoH+3TrBkl7mwDqtd+Fo+fcyzAqxlYbi2A9m2Ou7w87/kZTOWD2dLB/yEdz+BJ7L1QtkcdBLZaIX0fogRghZkk+tXcqFX0QD4/n/JjwFBcLejIluG6DzXoclorzS8eF3n7WyvLOKmdbKt0+qTkGbe2cK8p5W3cZCmYHLl2IQCSIx5aSTCZG9f48TLZiJAvLgss5r20O3Ry0jAezaoZDbyt6gnbBF9o0xXWUSa293U0fEine2nt1deYh2d41EPdUtgBdVkDURerVn29aT0yG32LqBCLsXwVC2nt2/6jL3zPK9h5m2Z2miCHiBMHwIBH/+xFcoABrkWd6zlKgUKs+CT5ELLGWXrhBouJivV/K3W2ZTs8Qg2XFmHTxJtxQEt3Uk8y/EWofeMeX7ec+US/0AsW67QUvgWCORp+680p1BU4GEVYgE4vXPhwfHkgusfwvrab0BI1QqvGBLwZvvOR5eLec6xKWoKBjqb0lstF+caFENAn4mVmGh+xi/XXRfO/MflyF3S71pXnpapWtq/LO4sEwFsb2beR1VMVFlvPpuQ4E/+od5SUmMqMI5vRetwGaGfkSj8tXQdgdsWBaodg9eHmFthZQTFjok2EiEl/0D/cAXrvccM7p2fCLFPyBvWjoKWPMyaqypmqz5Xi6PWgSAalUtn3kVP4H6WM8vO/sa+B/fcLl+FPIXIVSq39U9GSVOk28hmk39Vl/dCSdSVYVe9HPXitM2TL0E70X4D8BiPElzpzrWy+ijRAo5iRebnYTnHQ7zDxxTWowaT61BG1rYPt/290X00/OTyjRkSJaeJpvTab2Aeqmsvt56y2/63DnA5+ERkscyFR0JyU0lsXc2H2uQU2ViZI3XmvN6Bwmy58Hc3TwOuwiQ+3kJ7YYCM6rzl5x/MccyUVbtaajYQtS6B2J7N912JkG1otfDWveYOUD4T+ic99rY9tyPAgR+tDoYg3Zh615fUrYKvYusO9T8xJx87XQB3V87GbL7BtfUOtYJDKUUaynNLs+fqjQ6k/IGUVrOHbzgcN89UAhRMVqzmuF5KMGjthIITo1wEyfgB09QuOrWPrT5mzTYlyAH/ndxqqsQRPe30gcpNd6yngzjVCe3ZlDyNyGS7wAqEIVgwmxlddMHGEf9TSJ7vNQACdQgXdGMSgVZzcpdICre430pzGlBgRDLW7DEKaCjpdxyXrXkSsCs6m6MGG8LJ0kTGw8e4jU7hKMsz7A+XFMeUPYz4KxiBYPBWKLGdGr9rKCjfIvp77W2XxQATyAzb4ZNfi4Bx+PNyAaBt+qx/xNmPWWbYjP4fRS39cXygEAW0GuIJgQHgzoiCEFZuTJ7Zko+JSr6LTHbK8NNCNq7u4IttDGzQ4e8I3+ZD2jXh5pxKFzHKm/UAY57FjFEGUL+/a18uM1f+4GzaBbOJ6NnXlJZIUJQGOl6p0tY7jZuguHveHD+KyiB9m/dFfT3fLmLJHNjuyUKJJgJVxDXQSdbrbMmRFHmRKbKAL+Kyc5ULUF6/4npl4tRZ5pbiqOryJRV23PKnzYoqiiYCeQ0Rv0yVSRxT0wVzQJTfCgHaUi0Wx8lVAATMRV6ZRJHFZjd7z49XdXFMSgtdMuMKq3t0mN+dIEq/wiU3MH5+LAlqFZJLnNbClgQuai0mFszI3tNi3cv/isXWX+asHZGGl4O5prl2HSoYf4H3gCdxVomIMKlrSH8wxEAvrz0rSc+J+01jq6C9KK/Qa2tYVLGInnBsWW6VeTiOtoVpOyioHfXupNj3DF7I1sl7ujnJ29wRtDgO1+lVPiTMQCfmOf41Ll2UvH3yv6VXBUxTstq30kktRn7mFCwn38mFmb8BHz6Mo62vzfZmJIFnjrvOeVQhbeglzyNbIERn6s7LA/o/ouuln41aprqIB1FBoIBwi6xyZLFQ4heqVJztb8Oqpwdx1dtTRYcdNlmYw6MFp7u3mrQonNEkYx+6c8qcv0O+0CPc69ZdvgbhuDkSltoAk18ZNXtoi5ho0tyk5eK0dUiHJynPJCE4QakU/DAGrteicPYvMWm5158E5Zv2R78TwPtu8zEsXwgpAFACyY14lTHCzhDZsodWAhzbKO52quDZ6XpMTw/qF5b8V7wlPP6sSegFltPbinG/eScJl30ZTC23m/xBYfxCFQfpewVDjkNteBlyKn3bqBAL6SSFyn/eMBDlGQiQ9o1lV+CdmdRLynfHTmZBfQ24/vI5nP8fHFARvmJvlLfByr9EJpijbWWhtjF8XlEdD6iZdUlHAL0zO8SZxgu/TyZ2fchk/l7GZmt1SqVIbMWgjgNvJpdRvnRgUbU1pp/f/gfJ/xcuDzDt3Yc4x/6x+lPsA93y7OPQPgUA1AyQuGPFO2+Uu/5Cm4ISVZUYDII8kvW0cb6LyYGaC7TCqF7u0v8xlj2HZjOk/kPoVfxMQdXCQ/lyADP3/H1YRuf/Y834cZT+jvGdHf+nt2BPamYQDOOJnqSGiGGKl8tbrVqSq09fwNyL0TCs9vr8fJTaQ9Tih+azQPZuwV9UFJpDuvwu/xMd8xoAMOvWpqpO/UN2iSiMLQ//BgTuwlWbsLtIEI8wVzmjzYq+Pcf+xASUuh12GoWOnv1v3RlWUiTaFaCenzF0yZNXr/6b+mp0A99VoJkr4TBVru5W1j5I0PS25Odt84p6bUFeEuk8d908uROIDwsf/zdPUIYMPtMkU49+A+Hs2NHymUdz0HHwq9HTVabXk2UQ1iVVIE5SkZ/4mh68TXHNI5ckRSWj+9iG/xUjc6LBqCM1l2PZ5u3XdXf3Diz4QiNTf5op+ckjbb5T105Hh9N8Gf2P/dnMzL7/hDcW2b0/waPbmwtFLRdBCT1vrgfyyZHgIfLhxBrZDlP9aKqVLXU7ei3UhgwQGFXVSab+X2BujzaNASS8HKVQSZB/aNKHWHzGimgsa7JQTccUFAk9IJBriHYLo17Gqy1qoF1n069WV+EfJuszbUArNCJNGZxPJ67ylYpzXEfRUWQ4D556g5PFvbLxHcR6u7PtDb+s0QtqS0YUmmwk9z9iVWD18KN132DDT7JhmYme8sTbgbKBbqa5qWRyHz7ale1YXewfhCsszLLGSxwXfmZmbrCuaLvcFLl7CmAD2Vhdsie+dTsChfgyoVwk3CzOYNplR2Rp8M0ycLonYcmOIq7Wqn6G53wXs6c0nh3tEKPyc79SrZuGsrU7IN8FpZTw3XY6kb2pP7OTp+X5Q0JQ4S8LZoK8nwtRmF9Ilqq9AMOG/jJ2QaKNnO1GGyBk4viln/jE5ELkU7yksVwH8uImlcsvJ0OFSDFOvthU+/Zq55o24Hul4aGKvNUfYnt7+18iiX1/Q3D0pTWZE8LwHfkvVzY3ySCfvZJhQUzoa4W9Sq559CTNGRp4VF0/TGIL5GMBSLSR1p2U9jaN1QdSiz+R+8HYgC//w5WQyJQJLcn1qs4lG/nwogOh8OmvLLitSyFAy0aOmfmlhDzhLSSbJzZak78gEs2XKKYac3+gwG6CFm8oo/4sR7/rh4MSIYAUNHgteM92+OnzjxAIu8wy/cE8mBIUYA6NY1ZWAjHBSY6oiqxGOP7bGkYGZ3AHPIKNXwwaXo48euHjuz7ZDDkCrWCHBTOeQcUMRwNlkwtebqiTCEpmW+z04Ttnh8SelcQ7E8vTJQQVrT0/Qf7SVT0mFe0ty3AfWcOQqZVxLYN3kr4gls3NHvGpiKK/iYQPZpBRuLxzxqcrwxw6l2+aPTZFl2rupO6cHrCSr6u7QfXyfo8ybXHyVd7nBxwk5al3gRIdh+fP9EviBiqu5HALAV1xICaHP+EQB8tuPd6JAU8AWpuB00WY13H3VGKRY8hAKMZs6xqLDCX43VXfRYNmawi3XCu0yFmBx6/Wi/NEzme1dvUAqo5UbEecDyULoIYVt445p+7d57WBj5LPMCM9ZYefYDMrD6A43t4AbuBOgl2A/lqdS+aE3JHzWXLIDw/AuaUpQPo+E5cuRARuEtJqVk1dEpYLteLQT7vsv+W3nH9I9u4oVR58cZ7DtjFi29orsjp3r7roUGX/msBhA+xy7rpdI+F5cLBMj9js/+WSiVOEpRTWV32oJSQ7aWfxd1qz75fY5DYg4ajL6Pfckdlah3PH+i8IWUrsO7N9nHJLlgUI+y3kNYcq+nrGsAHl+5Fbbghy8HYm+u/n61f+I6JP/+K0TVh2+WQJheY48/6nVlBDWgKb3YJYq7J+W8wNply+J51pHPZCSJv5uK5a8mXV8gHrZvWPtCDVWSBDqYgkq0CjPAUFSFQSb/m00txQ95u3AwPuzObT9mqyPMBuOB901RVSucWezjYvinX0+sA27HfasVOpTMdc5NuhdsnweJ7W85CbfmFZ1P5kAsWa6hHGfcrpfuIWt0L9NTznPTq5RtAEDdgy3oozW2Md8Gr8Q9rmGD0I4HxC9S1ozcp9WVV26h1cvBjaiAFa0gfFYeUVDlV2pptF0Yg9kpVCTmNpX4Zp2VLt7c9JDt6a8GtrAPOjPTrlBG/lT9e3eq3Xk4zoyYRyG+eFBo0brPdJkRfAme4UODqeJKd3ot2U0PyUdXGYbuezieQVz1eriybPE20N5g08R1SRqUO4hB7vKnypEh4uxCNsZDJKycGioQWR8SiAM1elwUEi/kaEXjveQfoc0Ua9jGC7pm4Tje2F15btz2RpJhChrtJs8tVWC6vVM+YPXcKEuKI13POxrA/PB7t5H7XrpA18P1UkrO/AOf6iHrXE9xWB8JjrtrzxVgzXCEJvCNTfIFw174gn9ZY74SDFil1vGWShaKPhi142iBUYGFEEMKBQg4m6n+QwQPo9evGu+ft60U31OUt8FfSBWTtc5WYInWHgCIkdjBjl+7m+qniLLn74glMofADA92R+Zu9Zt/QAfdtuWiGIj1M8xbYaN2Y/6ja42uo7jKY+6yoP+mh1W6XZhV+KhN/qEGsiHXCxDVl1hS05y7T/6SEn82vmovk4HNHmNluojyDyV9U1BPSFRgVrStSP2xSXsLPATlo7sVMwVJo0qbanixUCN8gz0GpWbHzkg+IzpZZO77rMpPBgTCHQaQp58zzTBgWSSHQmKu9JD/D5Sb0o8rSFLGk/ej0veGInvA+bO4AsQe3+9ygm3/F3Men/Qi+XmkWMSK/pdMRVkBv38nsCq0Qc1wWtRYdl8jI+gC9i1z7jVoJR2sxcFH0GU3EJomYUHku58Nvlc3wNTIJzSTc/jyjI0EPht/AIzuVK5UmaH5lf9a1/3DthIdZ4P/qtdbHreMvmbbU6jN+KktPVVau39DXZ3KFXLxZsfajByrCd7G0w9POOJAU6YFdtRsPHgDL0nFnPp9/utFkNZ6psFvL9LmH+82MEzUINwy2y4wwS0f1zk0oeUihZomOfaZzIUyov8ylJtsmaU4DlrzLsjE8H1lnCK420vTZhes6bnFd3tVuQZ19rNHrSISGD5ldVd9tda8Ss/t0GCSJTj0Mw0bR3Fe3+nD1C+q/izfdTGuM3zUXN1Mraj3l/IZ2094drTc0Dv4rquQtKZq2s8Scq+EdPP+stzOfgZ7NpSQW51mLqfXNO0SFu9Tq16qroIFgmuSe4XA/GxAvhpoGPV7SQcUcDh0vslIPx1cdE1Zq8WqfwDRWOuNUkffMBI3UStZs33n7iZj2bpaalIfDZdWJ7Ak+QLWRQ1+mUoZbs5lq67w5Sbx4PPojdN6f8L5HKoSViM/YsNGf9zAiy4cmE5Pd9ftKK3omdoxewqoir3W/rKGl6hDQlfqlyCRQIxj690WuoRjLFB/SbPIG7WKVz2hankRF4FuQ5Ga+v695voOoYbtYVpF2QdmLdvkadjIDdbJLoGS5WpJjJf9d0BzDscvLqlyYjUDl6Jcs+Ctv9XN2LodZVYJwtjxF0mjS2a6tJ7kbs6yzHCCRuvE7x2kOl9/DufqtnmfoH+/Z2VZXIMSX2j4BrPui2OmzoiE/EgoXHw/89dRdZg3OQXI525FpeMxeE9YBKn07tWMxcCeSHDwQBFXx/ye7PFtIdHCjkoE/jYpIAzSdg6We23F7i+UlCOyUUsB0TDDc9NcusHp25HouJd6b3wvDl/zwf/1FVADsiq2USy4Ja8eTeSHFS1CL+t4mzrKcO8kThuhjCt5z/9/M4493QJa1sL5/Sfnqn6IwUc1Go1dAl0msdY30tG/Yut1zrF8xdFFE8gkxPJ96B7+/IeDjt7+0pscgYetYPgaXJy3SbQdqAzIHtnVHo8ug9VRzTBJ7kNXyh+EOcptIeeMfwTSJ/v88BvFvJsfQuYXmP73IwcDtgOH4TfsSEafD+YzIMoBk1BrmiyX9IcLm9LaX77qZyZlblWA3v0v+t1iaf1HujqozF9HEoTRIZ4ClrkOKWTzqBb6pJ/3lzky1/cRu/HpuojlQEVcMH3Ph+vgf5TjfGKs+4bwH0vAmMkmrzNvd594XGXzRDAs2Ymxr+Sd5g/TBixG97wXAUJXH6eTlspy4n86CvPLwrPXaJQ2aYpvMO8eYGRMvFH5lR4Bhmn5eWiJQ6MAm49gkD+q4kYfsRUsSIrnBkVGcIOMYidvIb2x+Xwkhb+H1/62TNzTZYzs7THX+8jrsTd0XsqxqGvgRD9KnrYBjg2TcsE8BCPkAGEnSsBvzk9IZwltZ9MLFSEgpfb2Ip12q6jzhcaohD9FnBfglunsdTs1jJ1NqQMlaaL7g874aQkLHLMVuh5Z5NMH49ovQ8GFDtT9SUChCFqV/3a0Lsgxfye3zY8iXqYOQ2s2xabqSuYqxvtEwRNE3+fV/KPD+LK4Yu6hbzXSiA2dwXwQAj2g2XPC7cyTcn2ADEfa4az78r+9eOBNx/Wfjp8xXnWSGKKEJA4D/1mSEJhtF/CMMbyt7bGi3x7jHixNHMJnqSaUHiQMbgfVG068SwsRXdWmz9lt/CaHV/N85XAqjGtTAOB/QTy6GXtCTUQhEkbUviFpYd13TvbStQG4BrG61gZ0LX+1/7DaEku4I81XvtyVGFa4yzdKM+a/m1u+iiS2TiLvwxeL8PD8S9mc7mN6aABDesdQZHf80AWeZhhU2SqZGl3n0tH5VKigLcyByuyK9wKSAPcaVtFEoB0eufqN4hk24haAUJDA09Ybg2UGd3DxooJMMr55S+fjLnWdjVtYW+2XaRlu4kAlUk/useB9rmcX57YixpQipL4kAVn7u7pFNunn2QqrNO2N+H1jqkyyNGI5fLkCa4+8k1gtYD+snKvGnNsmPFMkbH16xfudjQR8zTlLxZpHeyh+Z2/HwdT0V7WGtusPRcSuJpcd44JJITNc+nk6cXLcnQd3jSqAPcNOA6zT4IhbQa/eR0tJTGOw2Pu/0rSCZkUbrjwztfa69LO9wfgSBelBY86/HNJ3v02Fo7G2krwEs/lUF/scLCmFbPj2qFJkgk5cKl2S4Ms2410uEK7MhcmrlK6BPZC/WkMgYsmc2DSnijRh70iv8qNdUfD/+G4B8jFDqNUCTaYwup2Dmyq9AjeNX3vHXizh6X0g+1PMpzPGNW+JEsPeFej9xlER5lmFHC3mXycSXqNMIoFWGX33t6k4b+2oPLfDpOyyDWV+bT8NvUXeMENlD5bsXhDE79QF5tH1FHaSDZPf/Eh8bHVydMJ6obl30YZS/GjBQLPxezqrTNH4gge4op1dsI8ZkY7iASb144Ak53HM6BkGMHpGb1zkPtNZgiWmk/J1hOcygZCAUGz1rq8J0SidMnFB+V50hN7VXKtwYNr2BLpXkhFCQB3+oq8CUP/BxCW/nfRLUskqh0/o3oMRRFI8Y/D/dSRtgXd5mPrfXjdjF7WcxHJLXx83WwRUaMU74udX4RSm4Apv7VLSISInYVLwhLJ5h5ORMXexj99OYrYF7ZvqlZNY+CnVpBBf50Ome4iirfQw0CJv/oiUoqYuJxUglrz+i2BqK3As4J6a66y/ZNy8UxJPWt8Kpw5h8QWqYigCbc1yVqjCw4nZ5nBxhz4S+fd3b40DTXsfC91S4mQA/xLIo/+7uWQyzVGzw4qccMlxo0RCqPiZrvn5Io1Sgqj4XLcbo/QjycwnMEcHAoK9wPvxdG0wrV/CECNv1HA/E30TmBnYCimJvO3EsR+No9W2I4bNoOXmU8/Fo3gV9wFVHbDuT3O8jmgaqXVsucmhEEs97ZI5GE6iXcZ+bSj9jkSjCNqe5GbzWJ5c2gkUmr4tqVeIJksW+a2yGBDrxCoKpcmZF2LHVIIMru5kwhuuf8JdNH7+wqSl59pVNwqgkKhcKcoOG/Qdague0LDGyMa7Jq1Md833IjdeE/xT8TLZVfHTwV/AzXKdbSoDJjmb+NVjexJM0u+HfqXZYF09oivIjxpT+18pcFEtS8ur1RqmH0MBJ94bWd8T0M1HfYY+p/7F+v3g/iYFzM8dLWmDGbdKe/cWitJ/UpDAw+ozCX9BI02glIXDYWfvnduNqfWLFNAgkK1CiFsyPPiOtjIQCW5YhAV+tfH/Dn+zg6XTO5gBgZFDAKvir0qTbB/QsxDDguyIsADhj2KU+gew292BViAErwKw7q9aa+cyS5/ZC+2bqix8beAe2tOXLN/aUhr+qDUMiK0hi1YC2/GSWThO3Z2fpguFwgHKeBI8ifbSHB3Yyry65shgOTLHVA//eAjfUOk9+iNAGh2bEl3On+jMV9tgJjqvN8SjVGdlCOGaSHej1nh15WB8qd9wejbs5VE6yI4lQYcJFg4/hmd3xcFx3MoI2fY6ck+Fy9qVyGfLfoXdX33IVkExpHw56QmCCDKsuoBYw6sGP3Ahgu5exsJGNDraOl+XOnD0KhEEJzRxzs9m7Rkm3YO1OQkVNToBs/kVtumvfUOfYgu+IGFMif9BEttF6zq/Ghumb+GTfQJVKZzRRXApnvgjnMrySxoJ0yoP6w7/zmwRUEq3+pZUZ/Fuy24oL87BqDqQDXwH8fnMv0ex5OQ/pHvjNUvZC9/PHju5RYh5MDbi2mxzG/dz65k2M15ClvaOcK0rqwv8dN5Ejnt7ZP28JJ4KG0snu8hgFkflrdE4AcppEit6ei+kcg98Un1glJteGg2XlDKv+C9ELWFTT53f6nkoUJqu57qSKrlFgVwjjhAmdm9Et8ugC4X/Q72IM6tZFEHdfIhlGL6o3mZjqviUMisjkC7OaPGgnAffa0sDBWD0f9i30JjZR6bLR0uFfC4lKoqcrhoipfjXF4YfeWgWAi7De6U5VmbLqzcIiNKfTFUfj60a55VmntrlRPTGtLwZv9gCiIqxufCyxbFI1QLL3qBKrB7+vhQAbQvpyHS4whT0A/YFtwuK48MHgBN1BQ+tZTadmJi1WEopzTq/7n6CA5HSQgzq+AE5km2ySF0+K0E1kJJ/SJAM3zaEw/ZSbxou2zGnWcwnW9GGEq68kxKyGmFs91Y0emnTy4ncn6KZc5l1Ms0pSG1vIqLpFu2rLP1s+VixZ6TWBJhxI1GBanj2jSlRjitPk4Uf+qVYrWFQafgtHSwSrcYD+g8+OXI5EoeXm7MUzllny/Bc+gBmfM6QBuo3tx9x7uy9nBE52nsfr/jmUWknGn6pN7iEt+OnOgqaXNu8DeKUNf9bXBkGlY+CcnjlD/+tjO9stP9ikTWWZHv+FepOhWPWwvT64Oc3iNl0lsi1Mshji0GN6H9rRuILs+pWA7gqfjWHWKUVlS3rqH8SWlh3WHU69a3E61TSNAgBwLVNL6PuqJs6POqZQDPxtPs5tZgW0QV9UomD8EHloE6JNsxLwHGH9oYpS5DIhEy2t3szLmVnW5IRWkXVwdrMQ2NWm0YT5zW7Xvrsapvn40sSWLWQtWXimsSP4pmlYv+RTIX5CmQpsjHrAsLYrqYvVPvPn6YqKpvocjZJD7f8psn6g/pgyht7XxX+M3T1MNOaWNThLDqr34UbIBb/9ejjT9NQl98CFD5apaAkxfMz3NZdbmnJmp+4LQL2tWJSp9REY3tIMrPY+AZW86Tg2oQKuBMpuqLHtyE7jH/JD3jW3MrkZzIk8pm1hkKbWuV5nEo9/RluU/MN8qCwYZ/MiFB91W7ME3SwoxD2NWtmcxyvbHEHCSb+L9B4WSHLA/aDXoTr1gHC4ftp7k1hr7Z8/n9tUSyoY4pUk2V555Qc/8YA38eKRLyvNZDc2YjAwKF419Vm6G60Gy5g46YdlMpBkqbje+NOcgKu/MprTZq/1UjwgO5DjvJU++yh1T1m65JhANtvrnTFCDIcv6/7A6nyQ7Y7aNs+RLmhpU8Z0SAgzvEdfAKRyuRvO4KEenfaj6euvdAdlTGeWC3LqiqGXIMwgAc/AzD3I5FkHb0NsQHGNo4kh4/RDzOFXq3/ahilIMMbu+4V0p2Ix78QdWUOosDwBR0Uxd7VKi+xs0oPrdAM0QiKH/7Q3pg54xQxRNQNEdD1SUQ1+fIuUxbQT0hL7TjNt8G/2TE5tWecfxl+VVdjQgYWwcgGc99sG9TtFAwGxhp/MQuD5KaZgw3yI7k++mzUXFFT918CTElujWBh8/dovu6QrFQ7g30Hxx3qopYGAR6c3VTnTm5Cm9D/KNER/d79h3EELcOXkGJCFpMds73k1ExxwPu/FWAMHgI07vMRTm1FSunkgviKcjhM3QmaQvogeduWAgTh+OVTh4BUuZeDvt5GmxTaIboV+SpFcu+LnZMrqTTaFgPLk8zrN1Ku2qrBNwjgDBvQbwPt4GSZIUWom+LRrvZuT9zpfTyPD0U0zfvMazeJwoVMW/1rnTDDOs9HF7kHGg1naDOw3bWNFT5l9J/UcZVNj05JGqs0oSMzFeVBdwtdKcgWLPwMecl++9BmsDbNrdca/tQUQInuUyCGBFVLMvZ7rKOekS1rHnJBhHHN+lyFrTPwM9UUQci14v4diZEdSIglW08FL4166rxjZLmyUYJjCLpSyzTKUT5iaEl+5x3qPquN4u9LBd4GJsjHsrVhGVqwEXLhhp5UUtDGFjP7u8WzbYMEW5DdAVoKtF0cjK1eHPWMEE/vCMCPcBbLP1GeJjE1m11Yi7vNUsjYZ/zLF7dQC0aEN9nJUDfnjCPd5rh4B7VHEHas6L/zw2mId58oIm0C5qKNEq2lmBFiJKHVc3/gGTSH8bI5u9rblmeqC4b4Nuh+Y9hvWxEghsBgmYE3BgFRH34j0dpebz6cW5FT4bY3+aYT+c6AgHtuftNwLHbgX5r/iPU4TQMibYhvcnF+DVFwIKJak5IAB8CQGSYMatMQX0k+6AHtz0bR/NTtZFQ73rDijzVfrRxwb758HSQ310LyoEUzVVd+pmBenx0vRzALNGfqnQN03Y2xExBAcWKG4Lj5vHj72SsY94SsWGUPgOzdqUnri1PXwSgFzK3SLTRSFJYgL1Vaz+/Zr/jNBQaMKTSNerb/xcCX1u8kwhAv4HZZySyhVzQyUL8q9f+sTkuniSx8jJDTegXFW7mSJhC+35OVG2+L52qUssfWafwBD1BAsmwyVn2Y3iqvYoq3lfUGX1fyUIOB5LCacH08B6lVt7R+/ipVUEGweX5gA9lAvyXK4rqB3uoiTSIfrpxKkHWExW8BsC25Cv1000RzpI8/TIiLn2mFatLwrTD58Y6llwuJEUY5q5HCE6ASAwokbdn5tXJgzOtmFJWXNJNIBRtJO6ofvhGon+QGpCoOmXtWeQ/Ide6aR0CSZMT1irI/7kn66gChXMzTBSy6yYjXmG2mX+npz5wv6kMjsSfKTbV2dEdzon/4kEyWlozPZOVLxuc7Rp46arHOZnMg/rAJ3JwVfi6C6xzg6dKEifrFZ3ZmRMDdR++Sym0jYbcBgiZBnD9OJFsE/n3n4K0rcq2TDzOER+icFSr/KEs3/2SdBs3eras6s6RACOYYpX2/nUCfQa/Q/NOiDIeCARN7aTmUDj+IzQfeRZvxI/DB5cStA8V6r3nVY0PsCgmHy56aUuKNfmdtMxxdKHxzG7Gyt5uPn604wxSpMawePtkwhWogrK50BbGUkA1Z50IfFViYgH4GFBZyOIRcBwMHtmvg/UwUmrtxUSnVaYIhkeu2LyCihVAMy/Yv0706sFUuLnbHTUygiVEVyb2GwRa61Sl0oER7iz9HEiZpPQ3Ns7iNf/d1nNRdKLnqDfAt8OvGWY5/XcejIo8vkHLE4OUDTkV8oUqZLdB9Vde/g4y4wZuW+OM6x8tXmAGR6BPfJo0Z5FaNbSRAhcdUjOs+dUQQrTwhjgbD0hc09OTU3cpXaDgQ9FCMKa+K0a0PE+vhMy86M5g6ZsjJoEXNr8twzKc+zekufFc43H5R9feXhvWQ4cWSUwjRMWisyQC9tRwdt45Pqu/XUPpsFQjaodwzIEN3L+iJnXshDcgqc/ARvyKP+/A3mx99X3iG1JBBj4UuRJjdsD+H3kgAbXS9abQayLSDcVDq/Wjn70Wl+Cnh2Aq8eLVXwDwC9im+XM3Vbx9/MjK26BEmXhazLOBYlnQeAJcAkVn/PrahkSjYWqAJgv6Bu5dKK6hMCG21shYuXMkizsY19UH4Xz9t9M60uNgkWMzoV+FxJjwssyA3N4iuunorLWbWOi4UQeZO4g2Rf3YEUq50uq1H8UIHk/3zhAvsFHavrpBRrzZ9eGvjVRgqkwPt7I+hoe1ecvHWghKn35p5gECLcJc4GwrX56VSOxuJc9VcMJDh2Pfmnc8HLllNgEFuXwuHz9wLn9L/NBc5kZrt34Csjj4R04km9isToAA",
    "h3": "data:image/webp;base64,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",
    "h4": "data:image/webp;base64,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",
    "house": "data:image/webp;base64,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",
    "coins": "data:image/webp;base64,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",
    "cal": "data:image/webp;base64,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",
    "brick": "data:image/webp;base64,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",
    "scales": "data:image/webp;base64,UklGRhwQAABXRUJQVlA4IBAQAADQQACdASqIAGoAPikQh0KhoQtMds4MAUJQBdP/RrIlP3R/DcSga3tkyff7n2jeYT+t3Tq8xH8x/t3/C/3Xut/8b1j/3v1CP75/petR9Bf9oPTe9lX+0/7f9svZ+rKHLz4l9if3m9YDp9NRr5R9nvwP9t/a/+2fuB80f53x1+Nv9b6hH43/Mf7v+U/5cc7DX30EfYb57/iPzK/wvpX6inen2AP5j/PP7n+WX76fUn+W8Njzn2A/5X/Y/9j/hvyx+mT+i/6H+d/dT/G+4b58/5n+M+An+Uf0f/Vf3X/Jf+n/Gf//xeejh+4KMFqUdmXKhZUT2Sjyvv15a1YHPqFY95tLEztFXSiMLxaoaeKCm72G/Sctosxs5/2uMiH/bW1ZLuunQexcA8wBifwv6x4XPendPnVVbly8fvliuzyQ7KWCxQCUF6TYSKcaZnoekYPfsY0QfT6fs4bgxCMpjW+tEDZFf0bG0GdnyRDDj1O3iph+Usl0Wx6dnL6/Q8JoSBXrJmyg51ELSSknkoRDw/1qFTiBtNecvhOJua5evZQentyY4pjSnOoonzN/mIHxGKlUh1LpxPkYiWzJyvtJDPDn3KMFyOY49SI0kcG8nljP30dVe5VAUqyCFvvnkvqC9MfmZRvqJXf6YH6H5l4oN2suwUzpOnwgPf1qUfbLN04/ukiZn5YCky8B2JuHkEyjbxOQAAD+/vbJaA+xPl13hi3/Y3xG4w2niGfmp0Zmb3TAMFpwhrodbsAUiDcx+62H6iDBrIfi5YrPAV4/t5Uti4v/Vb22PfRrsZbWM7jWt+4pJVSGNdO0rQI/7D3aSP/n7kdh0gXCC4Tcx2pawgR5rmtrKGtsqJwWLaSQ4ryVJyICoZ9d4m2IcgM9Qf48NiV0i5xzB8yqcrfEz3jWFc8+925MCVEy0chIb6B+xVH/fE/SDmry2DcY8j+GTGYFMcxKd09qakAzqCNNXYZpK6SdNkVgsx0P1Fg1rbFKOMh/xUPQTscxI0c41maD4Obi8smy5jv6LIIgctw7QKvEQST8uIzWXmOLhW1rnS/jtwC9/DvKJrX4sBSid8k5y31NA1coNnm6B1b58zfQP9SW1SKa57yhtInrjXZj/Wt73MLyZrxe4gciIy+bTaqJ7Nm4SKq73JGG7yLewCbrqFKu+Wyom3zrqtBFpBkzcPLqvFo7xmIWdf81PtD7aYTRrqo1SJu61KmEl62Txhxf/6/X609YNHMlQGTJ6KCLcyA6LOg3+RU5jryTdAyeTeBNLG94oRIHRAMTZ4iy9i1EVdHHhdzm36r/DK/7Q+cqWgpmwc3IvZkYmv9235iikn38jM5Q8KBs4qEf89dqpPcb+17YBX9ecLl878xNI84s7f8XTJseiivgiXUQdg+vZaxkTwxE5SuKaVRcIt4Upun7WtFC6/nCiX6w9n+rIfDL8qE6+3LDq5OJZ05JN7uBiNZDUP7YYhnAkYg/n71SleOjkqazfs7BhX6WL26awhqzvoyaEdsbK154f2gexi1stlbaN7CEqVqCVj58u4adB6baAT9sBf2e0T0gkvHvOVc96UcbDzOntuIF6NhAJRRgypxyDAYMGYFL2u4WhVnZ10s3S7jREpZkbGpF0dB1sHJ3LtMMjpCzrLYQsCsjV4bN3q7e/rURMf//XmgCSBQdE+/glca9rYkzmgOM4YEXsok7iabxseuAwi0dIKReNRzyXRAMNol9PJBLjWkHe6WFfovFbvxTr/mnkkCviavDYnd1ZJZnoFwlA+gqBoQaXb5sDQJ4JClk70xA5s/V3X/AiSeMasPg7wmrshPENb/6BvonrcSJu15WvCXBCEtJNKSYSSvvtdDa8hQz5vDi1s88cnWr9HvvzCr2M2xWeTGfgPSEz5MOxhC66dyQ+FMEd9okNLlfbWtyYuCv/+b4XNlHNSseTaW8SPTJJ4sBQuLp2wtcZKUHOsnPSHGA5WK3f5E5OII44OJJvKk1x5i1mBnxMO8DhGGFFA5fB6EQf/EubzpkeYzKVGu/m4tVk7ofy1xfY/zrIbdezgU8sn8/YM9Kc8R1tfLxqnI+ua1gZtz6GHgOykpejh9RfBednTNvcah1n6m+L87G7InPuOxPZ8w5w/qAmoBPAXkMSKoJyF21a1Ji5MIKFAQe1ihb/PrKHpoIQ7k19HOjqKVIuMFzhrKqQv8dIuuJwCgiJRFfhGxxONuHIPQgwafKO0Wby/6ldyRbK39ftby/vGyeinPgbxvfnIgsH6yKPdWai6jRo/Xmdlzh4ZbnBby3gefUgq5gRfrHYbH35HZ/I6plyQStdglVeeJ3XxdaYioDwv811sj975pa8BRFDch+wQz1tAKMOu0HXGLJUOqvFgaFYF/A0c3/r2iRrxjQT1Q/Kb/jWo2A//UkgWb0H6v09cSuztBHNq4aGrh8O1SU9JcKzWH/8hJRfJf5nFnCe5pOv7s5JGbk1s3+UMOt5LAL7DDPDEfnOYl4sav0A1cexfDwFopBcKRGUNDzFoi/XPasfDkMEBZjaVcfClko2jkDffiVWqZ2hwhlMu5Gd4RGcg3NT+7NYwovNNTuq+gtpshL1Q6Da/WN35Yb6y6wKwGiqbnmlCy7e75rIv+Jc4CN01jORQVP6bu9vBb61P9s4skq9XfphVd2nmIlQC7K/i8vtxrO3rjgnAJtscLaEUZY/2x2H2mc/LFwdxSnOfD2y/z73OpzsTc/XuEw1xtLq0+TDnhqSum6jso04v9l0bYXLJR+j5XtRW/IXM0PMuR5Xlg1YbtT3W3JKKYMbFjzxICGf031yGLDG0mYc/EXbaiE3lNTgMxpWhcB8w9Weu00JUtG12iU78/pR/g04lFgZZxiF0/dkRL9OSN8tnahptTcY/+zQEFJqLu9X2MugpAhA+tFeViOwoaZcltAr5GTVaZ6h5i8J7LFVMQx22ixx/cJ7qOKz9LbleBYDOWYxzfoQUHgzMfyPlFQXcLnXHM3aDcdWSphKfgZX9uo1NeziqTON6R5GJjZGeCYAGyivxjviINr4cUPtMoX4BVs1tWrM1B8wEZby8ULNxLiiN2m7ZotuKRyiZXnSqt+XRSESXhr9bVLQyRSp+M7kL9h2ui1g8f0PveUEB124bzI4cUvAdP+IFBHW2TpiNQv/GDz7+agfqvvRoJH+UVVVCEl9Sn5O5I/vsUVhP/+G/LaEyirb32qfYzHIfG8D3IhuxN6+aYu/Y1WRK3ijcU5I7QTQF4fsKLhs+GL0S4GMl9jlC0SWw0Ph7umrmPbOJCwU5tj/8+VEJfs7kraDWi3Pqyghk0NRENrgH2ufHgd0RiWsqcudjuJG8ybpSZKsJVuZy5ZFX1P6xP536PS+s4MBu1A5iYOrwIaXilYi+dhG/g/Hv/oPyL6dkmzAR5IkOxjn70KYiE/0EHkHwJ3jZfI5im3DZxuAGpHIP91AUN7H6Z33VdoJg/E1Ul/t/VeSxvLparjyRoqZDFALBHpvj18PCzHuklKjZPDfnTHhWgqQmGRGFuAL0piKBvjk2GghcB4zKUPro8YHZ86quBsxNgy5/5A+977xG9ACklJPdmDH51GeAD7vY+B6p79HtHGmUD6IDju8LtBeS5FY5lXlavZTQqDKsCsK4Nv1rD4eW1kzwXvQyNGjE9W//xeykIE7EJ9MPgMBGt6+YjfoSCk/NCvQNsCvL1M12t2s+zzYgSajH49G4nq0epnyPSbkQNZwxVEObzjwhdZTETXn94kKG0UX48hrKg+5tMyOD4bMuXNZA9hnrsZAnnO3xmx/e7oQRDoVztMxUdzx68r+GD5dLizlh84HcAr+KI6rDXwWOj9kFkBxoP2Sk2cwASmAgAaYPl0GS/e3Q1cA6cqVspwQCrGhHLxURF8GL9DtgvSxVzKPFWMNLrKdNWTA2X1s0LfGEoKqJ7/NjlRido6L/8TG+E9TwfhmD9H1471ybjnDnBTgSB8nsuiTcyedZK27zHbkgxnVQBKpx+0NB7PjWzj5PSFR9/UvAJJw5DpGm5263uJmWOczp1bKBmGaSb4+ZAlbDKXqfnNTm9Rl2CWdW0gLpDZ8BKz1dNexegkwEYXsh6H5zazUXKuAN9w2L9VrsRhX2cyUteOl89VzSla9ge1lPZ+Hu81GQMPVP/48aY3EpAhTlDUFUTHI1T3EoXLP1lrEefjH+964M1yId7pEMeTB/+YM/LpIBRcYndOvBZM2dlP+ehYVw17meObTzmsr9ToaYMcLf8kt4QqAjAGm2XEnGOVb1w2iBWRZQlKZc5+wSUo9Kk7uU3D9ZvrSK4Ai1BnYxb1LIUNNOBnNZ+mUaBOLXub6TwEI2qERyb3Y/yCsKfau3tcL1kQw51G38uyBp7zskCtJ9vOmIPBWj7jEK58weEY/8Ryzf66j//o3TFtROai4Rw9yT1cTv4006QKSHoQPGCIp2/71Si3OhzPEspsk6sN2H9vCqL392+bYwCJ0RGLlAyqodEnv1ofdaC9yN2FnvFYrgib/ZtmdWxt9dC9ofoE4aluZYjMAn9FjwqY5hWJ8G+xJ983FvYJ/8dg3hmKtJIm2SNX6v15V4ZdeDGWBIFB85MmSOgKyjLsUY9Iuds7iuCZAA5wMATZVvHW9edv5RL21GTD8VKLQfr7MKXsjkF9luOpR4dkEmIe5wuqgnKXw1jwwzwXUxDrg5urk2YDZklFmtjiJPCVSBLcuN5Cp9xt7vIBv7YBUgI7c9qITyFZmp4sn+lN1Qdi9b1clC5W11J4QcjuAXRjyGIfzXFm73roFdr96HUszH0PAg+bLe2tKa03wUlOKJJi/OmeduqsTeoddlvZn+d2Tua0cyzksVLBRmmH6Y2BQovl8xgoM4NhRfoOfk5vcfkFr3cEtsgbzKMYGEYpilPgAY/XlzlBKh4hX1IT9qYLThsyp7IsxHCRnFEztzUY30BhYILvcHjkq6bZqj0JTif3SmMM1Vp2RP5xB54b5fBKDFnWcoT60FilWxkHy//kVEOLz77nRrGVpWWxHF8pfgj6ZdYU+XVcDfbrChZ1voBVquFGfxX0/ropyyfF3iVvdW/3U25MWbD06BbBGXjtIMcDzNUvJjBt+jggDztqqDo4yDQ18dE+E5oRgvXOoyVlMtMQiN4SFDEOu43nfDey1hJt4uPHQOoApkTvfd4VYJdl+Ig8ZZrijj12DNM2KjOo58DyUdGrcx+ATL5QKP/NEDOjCOZUOxoXh7jTRgpxWRjHWDFPXMlGOWitJLzfMDpL9u0Tup8pn5Fr8aRLFJ3yhAj0L00tVgrFGBi8LUSgUWG1wNYevFpeU1nTjwClV8KYq72cM4V4clswSBwd6Q7lY/Jkw72dk1c2ns42n4jikcbY/iHA7KOSJHQICH1t3DpnHZ87QV3zn2EXzg1F9gs3sFitCLwkgbizFId0zDywhw7+B7SqVNW9Kdz9NmCmkN2dMTuOFqM5OY4Eho1UeKpc+2d9SQfTKpUFogtMhkNT6OdU4Gwi1NgE4eiAAA==",
    "scope": "data:image/webp;base64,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",
    "renew": "data:image/webp;base64,UklGRswDAABXRUJQVlA4IMADAAAwEgCdASoyADIAPikQhkIhoQx9VgAMAUJYwCDP1mrb+weCB4ZxQewrGP/iuc23A/nM+iL0Gf2q60j0APK/9mz9mf2go4uvKmDNCb0bwGfQvLXMlswPLuYTwC8BZ87keV8sRhaKfoo8mgbs2rrfDSCkDzx9070gNaNB8kmPP01t2DStusNyQtP9A4Q5LvS6oaQWOfDJBV48FNqAAP7/wu4A82DZ/6Uf/ndMJhfZy43j8bZMnFK3647Cv2X7z4L/9QRC9FnULbr8gJvGqe5AqFK4KYRm+oaWsba3tV5wmtbRiSF2eVKz/7x/J9rtQOElov8xr9+RmdBe1p/mfHS8f9D/3sDkg7OcG2/ltHyWNwkQazBh092NGyE8aj1HgYBuyJV9KcQHaCmmi6EJkn1UWtq2p4hTRcV2DccnH+EFV0bKQRDg7xPRmMXtpClV2zSlUc//P/1I3SOdETGp2Urs8XTyP33DK0NAkMq4r1Ke/1jR/w235PQE00ABOPNLnBQEktJqMCfkBmKcn8KiuDWV3RcOgSc3+i57u2DJzqifZTLFpBrHF3pvHt2FV3Q/yYsVPxoD8C9UOteyuIGZYA2xld/5R8DSpejiVtfomS1BUw6zQkmsyTtTNiupM7alkDqwzM/PispN+8hNhiw5raj+k2Z1bxW2J8apCG/0w4km+x3U/8tsCsX3u/jwgX21igELPUvrvr+d9U5ZDBvQ4SzLXwJjQDnO6zN9Hzis+cv/74zYlijj/6tSq3nFA5gZuJ6b6j5Axv+kt9pxX/0dFq20vTAUhLpD2zlKKbqgM5SzITy5Fl9X9x/vUzab+Bo+vgpx/N22A3xdg6JoNulwFVflpK0sp8yAdS6TbLXiT70Vk6EARPHZL3rpKeeTqkP/CvzlVbVpFYn33kB4dY8uvnulz330cQbX5By2AwYaGbjBAvEtJ1JWwk7+VMG/pGLZhjzV0Co4DRbkDifS//5p+XBLWEiplZa4tPD5mqtY9pXm8Hz/6zvZK/Uuq6KWpHs+knFJw9zUvG6LCS/82sa8m2SjWm1v308GcAeZNqjBWBgrp+L10osko6wMIfWKt39Zrfvqf/TlobXhBC3ysYRCz45YJxBM7t4WlVxeMukGRzh7VXgUsI6ZcmZ2QFcSVekrqm3Rg/8oeAeT1+F/lGYAA9WtNEl6Hiwi5QnJSF8bRv5cJLEOytrUiquSKeCkntqO0P8Qws/6ewwZ3S7zMo1Fy/ph59m/+ZUYQ4ST5z89wql1hHPIbzFQAYDk1Vv+tw7BI0AAAAA=",
    "warn": "data:image/webp;base64,UklGRvIDAABXRUJQVlA4IOYDAABQFACdASoyADIAPikQh0KhoQuEknIMAUJaADHJ+jBR715p9lfqv3u/bDLlOLf8J9p/AAfpbuAP2U/W7sAegB+qvWeegB+zvpn+yj+1P7Qe0dSC8hD/GfkRCASqUY//1PLR87+wV+rn+464B2bTrGQAW40N9sZte3F7KrGdGm2d+kgz8TBpmIK4nX+xz70aoJR5s5wGLnSFTLO6FXf5fKd3+gfgTD9rRa9O9gAA/v/8C6+/93iMUZAyzRPkx876jBWOWZ+/M8SJ/cAfgJfKTn7k/g/+5SD+h4xaf3dXp8/4+GP+j/F9pUiTJHgz9h7aOmNBsPH/5O+Gene7uIojbt/jA2PE/f1P27PVn4nVwWF6TX0lnDqpENSdpo6aFXlqxOHRo00W3bsbe8/g8+tf5iK4JYfeNJbzd88T/HboVhBDo0VyNUKaITKA6wGCqVoE8+3la7O7Mludvvnkkddw4uz/x4SbXqyTI56cdCKw7zE6dsvEZsTRtDAcTin9dJ8HCmTx/Gq82dG1xRiS7lXt98qvkfE590rP0e3742crYUX1fyNY8B1bB8W+JElr6LAimt41FQEE7ScETF7W+v/cwFpfb7FXjioWABEfoyCHa3v92zLhxpQHLYQWkUA0XpKKPx8KgW4Yn85UZA9BvO8t32wSCuYpgBgL7pziVo1QySaiiHmeB+yx3t/fGpWiir5fbejTjYH0hiIzB/j+5Z/T1xtitgxGWYmIhyN13qZ518FwOSddv3BKQt1GDbJ+lENR3//w+y/MXm4HnQmHdxIFd3wkEfwn8m6sklqEcQuFTfCxXAHqiiMW9W0kq7GLKhVysjGfFjitrJmaMYSsp2KHYAYBXw3uBUO1rtw/Cvwa66q8Vom05uO3l67y3CZqzItcMYKsAwL9xjwtzqzV/7vjG0rT12WqWNoTZ/XKcwmWQgRZ9p0+Jkwds/M/rnedxPJcOkpGKCaH/iEtp/BOxm7j0Yiu//oFXdud/PfKPPPS0Z8p6uBV7wLrGGjslDV5oqaZ8O9BvdE6Rpsn9+/Z4cGrS6xGZj/3+MCwnglEo1PSnKWwKyHm9WiCF+nvvVAX3X5OnpY8oQXx3T8BX6JjraNJvPaKiHPSloLpvHIc+vLpeQNRUP4DGB4WYL7KP2A9arZBDtiivnGV4TF0+d+IK48hiC/du+hWpfWdsp4BYL9hZEySYlH0hkeBRVb75sLZznl5q3efb1znqWyGI8SXNgTjHFZAmN+Ot+93y2ySOahmjm4srG5zHYkPQIxAt1DHbL2kULXu8KOae1rGTFpWl13QEjNQ0kDom9asOgmD89GOGTbQNL1JJVZAAA==",
    "lock": "data:image/webp;base64,UklGRsYDAABXRUJQVlA4ILoDAABQFQCdASoyADIAPikQh0IhoQwFgkAMAUJZAC7M9ELVJtr391+8eUd9Hv5z7gO1j9wHok9TbzAfsP1E/QA/WbrYPQA6WH9svRNtgDzZ6sPsflE3rX5R6J7+dflBlnf0T/JTjL/leaH6E/2vuD/yf+rf6X8zO64fCtjk6PR8uP2m8RePj127oeuND26I1BkEt6VHh/Iju+89vHfJiv9NFnFz4MsO0ZXe7SqWNsXwe6yNAtp0AAD+//4O7icTSL1yPeSDvpWrtCMH/M/bvfO9V7ub6GodOkA4iWlpiSvt/lv7JqxF+cFkf/sKHy9d/5XzoS41wYcTTAblnN8Mln0zDKvMiIIh+SeXUsR3mbFSvZRMZy85rqyBb3Bxtf0oVyi731aS7WA7Jz6ZaQqkvmp0S45tsmfxw4qlyn44AaB/C+WsoxXs8CB+wJvl+4Ug63D52lT953fLYgTKbWstk2jzOukOAJzrWw3L3lBN6byR/f0C2loLqu38zd/nidDdcyefdEkCZanw618jqdWY44E87liQFm8fdhdm13+o2Q13+Zkv5kpf4ebxeZsIcvMhhPopU4r+fZT80l8NxQlGOxmCngbD/4fzfrSQU1DaS7Q08gMvvrkyFA0b6CJ2usolIWvs4QKR+f6vPfOF7eMuj3D+Cd8CKvj/gYVtPEzCT2L4V+7/5B8/u0Fh+Um7JzAwo72gmO5xBjp9CmC68pGk8vMt15dO60VWXo9dqubWjpqFrBhp/PJ0f45DeQGzTs+nEzi2xrnHMf8EupcqtYKq4lpzRpYct8AVS9YCOR4uWAkleG7hFBVNcgyKfnFCMU6vOytHzJdwp7Czty2BB3kyqLJiG0IvAHtTbEg7966G+/R9GBFFhQzt8MTszcstIZFv4CNIvgr9Z40WniGDi2ew5/Ezs9drYyhqbf+zw2/zNt4wsd31Q/42CuL+xL6XP97Ski10j9DECI6ZES6k+vBmMulvjn7a1XGyMCtzeQnRB2BQ22W/hNpm2Tb+yr2Dx6vY6DYZos+Z3l83HvL8NRDCbwjSIesQKgful0Gn2Y/vNrLIJxxtvwV5w95RapyWPFhjjKsfuE+YXGw8e8nbX/RFRrxiyN03mu0GgLeQFzXedWp/DmqWyK+FXbNcTEpFjoRY9v4YEhEGluShUdtF1KWvquGNVphn+L1CYtsbc37xP3skETVtuco7wJSKHdULwm4J36F1/MZ8jCeC5gyp3+0Ql3wbrWu4Ev4+CFhIGz5/1GucbFwYEx2TeS+FAwAAAAA=",
    "gold": "data:image/webp;base64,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",
    "shield": "data:image/webp;base64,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",
    "cal2": "data:image/webp;base64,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",
}

def pic(k):
    return f'<img class="art a-{k}" alt="" src="{ART[k]}">'

# page -> (accent, title line 1, title line 2, hero art)
HERO = {
    "Your Deal, Decoded": ("#c85cff", "Your Deal,", "Decoded", "h1"),
    "Fairness Check": ("#2ef2a0", "Fairness", "Check", "h2"),
    "Fine Print Detector": ("#ff4da6", "Fine Print", "Detector", "h3"),
    "Financial Simulator": ("#3bd5ff", "Financial", "Simulator", "h4"),
}

HERO_CSS = """<style>
.dh{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,42%);column-gap:8px;align-items:center;overflow:hidden;border-radius:18px;padding:12px 12px 14px 16px;background:radial-gradient(circle at 85% 10%,color-mix(in srgb,var(--a) 30%,transparent),transparent 65%),#070a24}
.dh img{grid-column:2;grid-row:1;justify-self:end;width:100%;max-width:240px;mix-blend-mode:lighten;-webkit-mask-image:radial-gradient(closest-side,#000 72%,transparent);mask-image:radial-gradient(closest-side,#000 72%,transparent);animation:dhf 5s ease-in-out infinite}
.dh h3{grid-column:1;grid-row:1;margin:0;padding:0;font:italic 800 clamp(24px,7.5vw,44px)/1.1 system-ui;color:#fff}
.dh h3 span{display:block;color:var(--a);text-shadow:0 0 18px color-mix(in srgb,var(--a) 70%,transparent)}
.dh p{grid-column:1/-1;margin:10px 0 0;color:#fff;font-weight:600}
@keyframes dhf{50%{transform:translateY(5px);filter:brightness(1.18)}}
@media(prefers-reduced-motion:reduce){.dh img{animation:none}}
.dh{position:relative;isolation:isolate}
.dh img{animation:cine 7s ease-in-out infinite}
.dh::before{content:"";grid-column:2;grid-row:1;place-self:center;width:90%;aspect-ratio:1;border-radius:50%;background:radial-gradient(closest-side,color-mix(in srgb,var(--a) 55%,transparent),transparent);z-index:-1;animation:aura 4s ease-in-out infinite}
.dh::after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 40%,#ffffff1f 50%,transparent 60%) 150% 0/250% 100% no-repeat;pointer-events:none;animation:flare 7s ease-in-out infinite}
@keyframes cine{0%,100%{transform:translateY(-4px) scale(1) rotate(-1.5deg);filter:brightness(1) saturate(1)}50%{transform:translateY(6px) scale(1.06) rotate(1.5deg);filter:brightness(1.25) saturate(1.2)}}
@keyframes aura{50%{transform:scale(1.15);opacity:.4}}
@keyframes flare{0%,45%{background-position:150% 0}80%,100%{background-position:-60% 0}}
@media(prefers-reduced-motion:reduce){.dh img,.dh::before,.dh::after{animation:none}}
</style>"""

FX_CSS = """<style>
.art{display:block;mix-blend-mode:lighten;-webkit-mask-image:radial-gradient(closest-side,#000 75%,transparent 135%);mask-image:radial-gradient(closest-side,#000 75%,transparent 135%)}
.ico .art{width:68px;margin:auto}.a-house{width:min(100%,220px);margin:auto}.a-scales{width:130px}.a-scope{width:105px;flex:none}
summary .ico .art{width:48px}
.c{position:relative;overflow:hidden;animation:in .5s ease-out backwards,glow 3.5s ease-in-out .6s infinite}
.g .c:nth-child(2){animation-delay:.08s,.9s}.g .c:nth-child(3){animation-delay:.16s,1.2s}.g .c:nth-child(4){animation-delay:.24s,1.5s}
.c::after{content:"";position:absolute;top:0;bottom:0;width:35%;left:-60%;background:linear-gradient(100deg,transparent,#ffffff1c,transparent);pointer-events:none;animation:shine 6s ease-in-out infinite}
.a-house,.a-scales,.a-scope{animation:float 4s ease-in-out infinite}
.ring{animation:fill 1.4s ease-out}.bar i{animation:grow 1.2s ease-out}.col i{transform-origin:bottom;animation:rise .7s ease-out}
@property --v{syntax:"<number>";inherits:true;initial-value:0}
@keyframes fill{from{--v:0}}@keyframes grow{from{width:0}}@keyframes rise{from{transform:scaleY(0)}}
@keyframes in{from{opacity:0;transform:translateY(14px)}}@keyframes glow{50%{box-shadow:0 0 24px color-mix(in srgb,var(--c) 60%,transparent)}}
@keyframes shine{60%,100%{left:140%}}@keyframes float{50%{transform:translateY(-6px)}}
@media(max-width:700px){.stat{display:grid;grid-template-columns:80px 1fr;align-items:center}.stat .ico{grid-row:span 2}.stat b.big{margin:0}}
@media(prefers-reduced-motion:reduce){*,*::after{animation:none!important}}
.art,.ico{animation:hover3d 5s ease-in-out infinite}.ico .art{animation:lit 5s ease-in-out infinite}
.g .c:nth-child(2) .ico,.g .c:nth-child(2) .art,details:nth-of-type(2) .ico{animation-delay:-1.2s}
.g .c:nth-child(3) .ico,.g .c:nth-child(3) .art,details:nth-of-type(3) .ico{animation-delay:-2.4s}
.g .c:nth-child(4) .ico,.g .c:nth-child(4) .art,details:nth-of-type(4) .ico{animation-delay:-3.6s}
.a-house,.a-scales,.a-scope{animation:hover3d 6s ease-in-out infinite,lit 6s ease-in-out infinite}
@keyframes hover3d{0%,100%{transform:translateY(-4px) rotate(-2deg)}50%{transform:translateY(5px) rotate(2deg) scale(1.07)}}
@keyframes lit{50%{filter:brightness(1.3) saturate(1.25) drop-shadow(0 0 8px var(--c))}}
@media(prefers-reduced-motion:reduce){.art,.ico{animation:none!important}}
</style>"""

DEAL_CSS = """<style>
*{box-sizing:border-box}body{margin:0;padding:6px;font-family:system-ui,sans-serif;color:#eef1ff;background:#070a24}
.g{display:grid;gap:12px;margin-bottom:12px}.g3{grid-template-columns:repeat(3,1fr)}.g2{grid-template-columns:1fr 1fr}.g4{grid-template-columns:1.2fr 1fr 1fr 1fr 1fr}
.c{--c:#4f8cff;min-width:0;border:1px solid var(--c);border-radius:14px;padding:14px;background:linear-gradient(145deg,color-mix(in srgb,var(--c) 22%,#0b0f33),#090c28);box-shadow:0 0 14px color-mix(in srgb,var(--c) 40%,transparent),inset 0 0 18px color-mix(in srgb,var(--c) 14%,transparent)}
h4{margin:0 0 10px;font-size:15px}small{color:#b9c2e8}b.big{display:block;font-size:24px;margin:2px 0}.center{text-align:center}.ico{font-size:30px}
ul{list-style:none;margin:0;padding:0}li{font-size:13px;line-height:1.45;margin:7px 0}li::before{content:"●";color:var(--c);margin-right:8px}
.tag{display:inline-block;font-size:11px;font-weight:700;border-radius:99px;padding:3px 10px;background:var(--c);color:#0a0a1f;margin-left:8px}
.row{display:flex;gap:10px;align-items:center;margin:9px 0;font-size:13px}.row .tag{min-width:140px;text-align:center;margin:0;padding:6px 10px}
.arc{width:170px;height:92px;margin:6px auto;overflow:hidden;position:relative}.arc i{position:absolute;inset:0 0 auto;height:170px;border-radius:50%;background:conic-gradient(from 270deg,#2ef2a0,#ffd23f 25%,#ff4d79 50%,#0000 0);mask:radial-gradient(closest-side,#0000 68%,#000 70%)}
.arc u{position:absolute;bottom:2px;left:50%;width:3px;height:66px;margin-left:-1px;background:#fff;border-radius:3px;transform-origin:bottom;transform:rotate(var(--a))}
.ring{width:150px;height:150px;border-radius:50%;margin:auto;display:grid;place-items:center;background:conic-gradient(#2ef2a0 calc(var(--v)*1%),#ffffff18 0);filter:drop-shadow(0 0 10px #2ef2a088)}
.ring div{width:118px;height:118px;border-radius:50%;background:#0a0e2c;display:grid;place-content:center;text-align:center;font-size:30px;font-weight:800}
.bar{flex:1;height:10px;border-radius:9px;background:#ffffff18;overflow:hidden}.bar i{display:block;height:100%;background:var(--c)}
button,select{font:600 13px system-ui;color:#eef1ff;background:#151a46;border:1px solid #6b5cff;border-radius:9px;padding:8px 16px;cursor:pointer}
button.on{background:linear-gradient(90deg,#7b3cff,#c04bff);box-shadow:0 0 12px #b04bff}
.chart{display:flex;align-items:flex-end;gap:6px;height:180px;margin-top:14px}.col{flex:1;min-width:0;height:100%;display:flex;flex-direction:column;justify-content:flex-end;text-align:center;font-size:11px}
.col i{display:block;border-radius:5px 5px 0 0;background:linear-gradient(#d26bff,#6b2fd0);box-shadow:0 0 8px #b04bff}
details{margin-bottom:10px}summary{cursor:pointer;list-style:none;display:flex;gap:14px;align-items:center}summary::after{content:"›";margin-left:auto;font-size:24px}details[open] summary::after{transform:rotate(90deg)}
details p{font-size:13px;color:#cbd3f5;margin:10px 0 0}
@media(max-width:700px){.g3,.g2,.g4{grid-template-columns:1fr}.chart{gap:2px;font-size:9px}}
</style>"""
TONE = {"High": "#ff4d79", "Medium": "#ffb22e", "Review": "#ffd23f"}

def card(body, c="#4f8cff", cls=""):
    return f'<div class="c {cls}" style="--c:{c}">{body}</div>'

def bullets(items, empty="Not found in this contract."):
    return "<ul>" + "".join(f"<li>{escape(str(x))}</li>" for x in items or [empty]) + "</ul>"

def stat(icon, value, label, c):
    return card(f'<div class="ico">{icon}</div><b class="big">{value}</b><small>{label}</small>', c, "center stat")

def decoded_body(f):
    money = lambda v: rupee(v) if v else "Not found"
    high = sum({"High": 3, "Medium": 2, "Review": 1}[x["l"]] for x in f["bad"])
    level, angle = ("Low", -60) if high < 3 else ("Low – Moderate", 35) if high < 7 else ("High", 68)
    top = ('<div class="g g4">' + card(pic("house"), "#b04bff")
           + stat(pic("coins"), money(f["monthly"]), "Monthly payment", "#ffb22e") + stat(pic("cal"), f'{f["months"]} Months' if f["months"] else "Not found", "Duration", "#3b9dff")
           + stat(pic("brick"), money(f["deposit"]), "Security deposit", "#b26bff") + stat("🕒", "Explore", "See insights and options", "#2ef2a0") + "</div>")
    duty = ('<div class="g g2">' + card("<h4>🛡️ Your responsibilities</h4>" + bullets(f["mine"]), "#2ee6a0")
            + card("<h4>🤝 Other party's responsibilities</h4>" + bullets(f["theirs"]), "#d35cff") + "</div>")
    know = "".join(f'<div class="row"><span class="tag" style="--c:{TONE[x["l"]]}">{x["t"]}</span>{x["m"]}</div>' for x in f["found"][:4]) or "<small>No common special terms found.</small>"
    risk = f'<h4>Overall risk</h4><div class="arc"><i></i><u style="--a:{angle}deg"></u></div><b class="big" style="color:#2ef2a0">{level}</b>'
    return top + duty + '<div class="g" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">' + card("<h4>📌 Key things to know</h4>" + know, "#b26bff") + card(risk, "#2ee6f0", "center") + "</div>"

def simulator_body(f):
    n, m, d = f["months"], f["monthly"], f["deposit"]
    if not (n and m):
        return card("<h4>Not enough figures</h4><small>This contract needs a monthly ₹ amount and a duration to run the simulator.</small>", "#ffb22e")
    top = ('<div class="g g3">' + stat(pic("gold"), rupee(m * n + d), f"Total commitment ({n} months)", "#ffb22e")
           + stat(pic("shield"), rupee(d), "Upfront cost (deposit)", "#3b9dff") + stat(pic("cal2"), rupee(m), "Monthly payment (recurring)", "#2ef2a0") + "</div>")
    data = json.dumps({"n": n, "m": m, "d": d, "p": f["penalty"]})
    return top + card('<button class="on">Payment timeline</button> <button>Cost breakdown</button> <button>Scenario analysis</button><div id="v"></div>', "#b26bff") + f"""
<div class="g g2" style="margin-top:12px">{card('<h4>Try a what-if scenario</h4><select id="s"><option value="early">What if I leave early?</option><option value="full">What if I stay the full term?</option></select> <select id="k"></select> <button id="go">Simulate →</button>', "#b04bff")}{card('<h4>Estimated outcome</h4><div id="o">Press Simulate.</div>', "#ffb22e")}</div>
<script>const D={data},$=i=>document.getElementById(i),R=v=>'₹'+Math.round(v).toLocaleString('en-IN');
const bar=(l,v,max)=>`<div class="col"><i style="height:${{v/max*80}}%"></i>${{l}}</div>`,line=(a,b)=>`<div class="row"><span style="flex:1">${{a}}</span><b>${{b}}</b></div>`;
const views=[()=>{{const max=Math.max(D.d,D.m)||1;let h=bar('M0',D.d,max);for(let i=1;i<=D.n&&i<=60;i++)h+=bar('M'+i,D.m,max);return `<div class="chart">${{h}}</div><small>M0 is the deposit ${{R(D.d)}}. Each month after is ${{R(D.m)}}.</small>`}},
()=>{{const t=D.m*D.n+D.d;return `<div class="chart">${{bar('Deposit '+R(D.d),D.d,t)+bar('Payments '+R(D.m*D.n),D.m*D.n,t)}}</div>`}},
()=>[.25,.5,.75,1].map(p=>{{const k=Math.max(1,Math.round(D.n*p));return line('Leave after month '+k,R(D.m*k+(k<D.n?D.p:0))+' spent')}}).join('')];
const tabs=[...document.querySelectorAll('button')].slice(0,3);tabs.forEach((b,i)=>b.onclick=()=>{{tabs.forEach(x=>x.classList.toggle('on',x===b));$('v').innerHTML=views[i]()}});$('v').innerHTML=views[0]();
for(let i=1;i<D.n;i++)$('k').add(new Option('after month '+i,i));
$('go').onclick=()=>{{const early=$('s').value==='early',k=early?+$('k').value||1:D.n,p=early?D.p:0;
$('o').innerHTML=line('Total payments',R(D.m*k))+line('Penalty found in contract',early?(D.p?R(p):'No amount stated'):'None')+line('Deposit (refund depends on terms)',R(D.d))}};</script>"""

def fairness_body(f):
    score = f["fairness"]
    verdict = "Mostly balanced" if score >= 70 else "Needs review" if score >= 50 else "One-sided"
    top = card(f'<div style="display:flex;gap:30px;align-items:center;justify-content:center;flex-wrap:wrap">{pic("scales")}<div class="ring" style="--v:{score}"><div>{score}%<small style="font-size:12px">Fairness score</small></div></div>'
               f'<div style="max-width:260px"><span class="tag" style="--c:#2ef2a0;font-size:14px;margin:0">{verdict}</span><p>A quick rule-based estimate from the wording. Check the points below.</p></div></div>', "#3b9dff")
    two = ('<div class="g g2" style="margin-top:12px">' + card("<h4>✅ What's favourable for you</h4>" + bullets(f["good"]), "#2ee6a0")
           + card("<h4>⚠️ What could be more balanced</h4>" + bullets([x["m"] for x in f["bad"]], "No common one-sided terms found."), "#ffb22e") + "</div>")
    bars = "".join(f'<div class="row"><span style="width:180px">{k}</span><span class="bar" style="--c:{c}"><i style="width:{v}%"></i></span><b>{v}%</b></div>'
                   for (k, v), c in zip(f["bars"], ("#2ee6f0", "#2ef2a0", "#ffc83d", "#d35cff")))
    return top + two + card("<h4>Balance breakdown</h4>" + bars, "#6b5cff")

def fineprint_body(f):
    n = len(f["found"])
    top = card(f'<div style="display:flex;gap:18px;align-items:center">{pic("scope")}<div><b class="big">{n} Hidden or unusual term{"s" * (n != 1)} found</b><small>Common fine print that people often miss. Click one to see the wording.</small></div><div style="margin-left:auto;font-size:56px"></div></div>', "#ff4fb0")
    items = "".join(f'<details class="c" style="--c:#ff4d8d"><summary><span class="ico">{i}</span><span><b>{x["t"]}</b><span class="tag" style="--c:{TONE[x["l"]]}">{x["l"]}</span><br><small>{x["m"]}</small></span></summary><p>{escape(x["x"])}</p></details>'
                    for x, i in zip(f["found"], [
                        {"Automatic renewal": pic("renew"), "Early exit penalty": pic("warn"), "Deposit deductions": pic("lock"), "Broad force majeure": "☁️"}.get(x["t"], "📌") for x in f["found"]]))
    return top + '<div style="height:12px"></div>' + (items or card("No common fine-print patterns found. Still read the full contract."))

DEAL_PAGES = {
    "Your Deal, Decoded": ("🗒️", "A plain-language summary of what this agreement means for you.", decoded_body, 780),
    "Financial Simulator": ("🧮", "Understand the full cost and try different scenarios.", simulator_body, 760),
    "Fairness Check": ("📋", "See how balanced and reasonable the agreement is for both sides.", fairness_body, 760),
    "Fine Print Detector": ("📄", "Find hidden, unusual or easily overlooked terms.", fineprint_body, 680),
}

def deal_page(user, name, tid):
    _, sub, body, height = DEAL_PAGES[name]
    ui.html(cosmos_css())
    ui.html(DECK_CSS)
    accent, first, second, hero = HERO[name]
    ui.html(HERO_CSS + f'<div class="dh" style="--a:{accent}"><img alt="" src="{ART[hero]}"><h3>{first}<span>{second}</span></h3><p>{sub}</p></div>')
    _, pick = st.columns([2.4, 1])
    mine = {d: n for d, n, _ in store.docs(user)}
    info = store.review_info(user, tid) if tid else None
    if mine:
        ids = list(mine)
        start = info[0] if info and info[0] in mine else ids[0]
        doc = pick.selectbox("Contract", ids, index=ids.index(start), format_func=mine.get, key="deal_doc")
        sections = store.sections(user, doc)
        role = info[1] if info and info[0] == doc else pick.text_input("Your role in the contract", "Tenant", key=f"deal_role{doc}")
    else:
        sections, role = SAMPLE, "Tenant"
        st.caption("Sample preview of a rental agreement. Upload a contract to see your own.")
    components.html(DEAL_CSS + FX_CSS + body(deal_facts(sections, role)), height=height, scrolling=True)
