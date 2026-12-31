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
.p{position:relative}.p::after{content:"";position:absolute;inset:-2px;border-radius:inherit;padding:2px;pointer-events:none;background:conic-gradient(from var(--a),transparent 0 68%,var(--c,#4f8cff) 82%,#fff 87%,transparent 93%);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:ring 6s linear infinite}
@keyframes ring{to{--a:360deg}}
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

/* Prismatic neon edge ring + colorful hover burst */
.p::after{
  background:conic-gradient(from var(--a),transparent 0 56%,#2ee6f0 70%,#b26bff 79%,#ff4fd8 86%,#ffc83d 92%,#fff 95%,transparent 99%)!important;
  animation:ring 4.2s linear infinite!important;
}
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

@media(prefers-reduced-motion:reduce){.p,.p::after,.hero::after,.sci-rip{animation:none!important;transition:none!important}}</style>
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
@property --crA{syntax:'<angle>';initial-value:0deg;inherits:false}
.stApp .st-key-cr_below [data-testid="stExpander"]{position:relative}
.stApp .st-key-cr_below [data-testid="stExpander"]::before{content:"";position:absolute;inset:-2px;border-radius:15px;padding:2px;pointer-events:none;background:conic-gradient(from var(--crA),transparent 0 62%,#4fe3ff 76%,#fff 82%,#ff6be8 88%,transparent 96%);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:crRing 5s linear infinite}
@keyframes crRing{to{--crA:360deg}}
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
    meteors = "".join(f'<g opacity="0"><path d="M{x} {y}l90 40" stroke="url(#t)" stroke-width="2.5" stroke-linecap="round"/>'
                      f'<animateTransform attributeName="transform" type="translate" values="0 0;380 170" dur="{d}s" begin="{b}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.12;.35;1" dur="{d}s" begin="{b}s" repeatCount="indefinite"/></g>'
                      for x, y, d, b in ((120, 40, 6, 0), (640, 10, 8, 2.5), (1040, 320, 7, 4), (260, 420, 9, 1.2)))
    art = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"><defs>{hexes}</defs>'
           f'<rect width="1600" height="900" fill="url(#h)"/>{planet}{radar}{meteors}</svg>')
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
.comet{stroke-dasharray:90 910;animation:comet 5s linear infinite;pointer-events:none;filter:drop-shadow(0 0 4px #9fe8ff)}@keyframes comet{to{stroke-dashoffset:-1000}}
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
// a comet of light circling every card
document.querySelectorAll('rect[filter="url(#edge)"]').forEach((r,i)=>{const c=r.cloneNode();c.removeAttribute('filter');c.setAttribute('fill','none');
c.setAttribute('stroke',['#4fe3ff','#ff7be9','#b9a3ff'][i%3]);c.setAttribute('stroke-width','2.6');c.setAttribute('pathLength','1000');c.setAttribute('class','comet');c.style.animationDelay=(-i*.7)+'s';r.after(c)});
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
    return card(f'<div class="ico">{icon}</div><b class="big">{value}</b><small>{label}</small>', c, "center")

def decoded_body(f):
    money = lambda v: rupee(v) if v else "Not found"
    high = sum({"High": 3, "Medium": 2, "Review": 1}[x["l"]] for x in f["bad"])
    level, angle = ("Low", -60) if high < 3 else ("Low – Moderate", 35) if high < 7 else ("High", 68)
    top = ('<div class="g g4">' + card('<div class="center" style="font-size:64px">🏠</div>', "#b04bff")
           + stat("🪙", money(f["monthly"]), "Monthly payment", "#ffb22e") + stat("📅", f'{f["months"]} Months' if f["months"] else "Not found", "Duration", "#3b9dff")
           + stat("🧱", money(f["deposit"]), "Security deposit", "#b26bff") + stat("🕒", "Explore", "See insights and options", "#2ef2a0") + "</div>")
    duty = ('<div class="g g2">' + card("<h4>🛡️ Your responsibilities</h4>" + bullets(f["mine"]), "#2ee6a0")
            + card("<h4>🤝 Other party's responsibilities</h4>" + bullets(f["theirs"]), "#d35cff") + "</div>")
    know = "".join(f'<div class="row"><span class="tag" style="--c:{TONE[x["l"]]}">{x["t"]}</span>{x["m"]}</div>' for x in f["found"][:4]) or "<small>No common special terms found.</small>"
    risk = f'<h4>Overall risk</h4><div class="arc"><i></i><u style="--a:{angle}deg"></u></div><b class="big" style="color:#2ef2a0">{level}</b>'
    return top + duty + '<div class="g" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">' + card("<h4>📌 Key things to know</h4>" + know, "#b26bff") + card(risk, "#2ee6f0", "center") + "</div>"

def simulator_body(f):
    n, m, d = f["months"], f["monthly"], f["deposit"]
    if not (n and m):
        return card("<h4>Not enough figures</h4><small>This contract needs a monthly ₹ amount and a duration to run the simulator.</small>", "#ffb22e")
    top = ('<div class="g g3">' + stat("🪙", rupee(m * n + d), f"Total commitment ({n} months)", "#ffb22e")
           + stat("🛡️", rupee(d), "Upfront cost (deposit)", "#3b9dff") + stat("📅", rupee(m), "Monthly payment (recurring)", "#2ef2a0") + "</div>")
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
    top = card(f'<div style="display:flex;gap:30px;align-items:center;justify-content:center;flex-wrap:wrap"><div style="font-size:84px">⚖️</div><div class="ring" style="--v:{score}"><div>{score}%<small style="font-size:12px">Fairness score</small></div></div>'
               f'<div style="max-width:260px"><span class="tag" style="--c:#2ef2a0;font-size:14px;margin:0">{verdict}</span><p>A quick rule-based estimate from the wording. Check the points below.</p></div></div>', "#3b9dff")
    two = ('<div class="g g2" style="margin-top:12px">' + card("<h4>✅ What's favourable for you</h4>" + bullets(f["good"]), "#2ee6a0")
           + card("<h4>⚠️ What could be more balanced</h4>" + bullets([x["m"] for x in f["bad"]], "No common one-sided terms found."), "#ffb22e") + "</div>")
    bars = "".join(f'<div class="row"><span style="width:180px">{k}</span><span class="bar" style="--c:{c}"><i style="width:{v}%"></i></span><b>{v}%</b></div>'
                   for (k, v), c in zip(f["bars"], ("#2ee6f0", "#2ef2a0", "#ffc83d", "#d35cff")))
    return top + two + card("<h4>Balance breakdown</h4>" + bars, "#6b5cff")

def fineprint_body(f):
    n = len(f["found"])
    top = card(f'<div style="display:flex;gap:18px;align-items:center"><div style="font-size:52px">🔭</div><div><b class="big">{n} Hidden or unusual term{"s" * (n != 1)} found</b><small>Common fine print that people often miss. Click one to see the wording.</small></div><div style="margin-left:auto;font-size:56px">🔍</div></div>', "#ff4fb0")
    items = "".join(f'<details class="c" style="--c:{TONE[x["l"]]}"><summary><span class="ico">{i}</span><span><b>{x["t"]}</b><span class="tag">{x["l"]}</span><br><small>{x["m"]}</small></span></summary><p>{escape(x["x"])}</p></details>'
                    for x, i in zip(f["found"], [
                        {"Automatic renewal": "🔄", "Early exit penalty": "⚠️", "Deposit deductions": "🔒", "Broad force majeure": "☁️"}.get(x["t"], "📌") for x in f["found"]]))
    return top + '<div style="height:12px"></div>' + (items or card("No common fine-print patterns found. Still read the full contract."))

DEAL_PAGES = {
    "Your Deal, Decoded": ("🗒️", "A plain-language summary of what this agreement means for you.", decoded_body, 780),
    "Financial Simulator": ("🧮", "Understand the full cost and try different scenarios.", simulator_body, 760),
    "Fairness Check": ("📋", "See how balanced and reasonable the agreement is for both sides.", fairness_body, 760),
    "Fine Print Detector": ("📄", "Find hidden, unusual or easily overlooked terms.", fineprint_body, 680),
}

def deal_page(user, name, tid):
    icon, sub, body, height = DEAL_PAGES[name]
    ui.html(cosmos_css())
    ui.html(DECK_CSS)
    title, pick = st.columns([2.4, 1])
    title.markdown(f'<div class="deck head"><h3>{icon} {name}</h3><p>{sub}</p></div>', unsafe_allow_html=True)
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
    components.html(DEAL_CSS + body(deal_facts(sections, role)), height=height, scrolling=True)
