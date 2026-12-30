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
    ui.html(DECK_CSS)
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
    # money() runs on every rerun, so the one-file backdrop switch lives here
    if st.session_state.get("nav", "Overview") != "Overview":
        ui.html(cosmos_css())
    title, pick, late = st.columns([2, 1.2, 1.2])
    with title:
        ui.html(DECK_CSS)
        ui.html('<div class="deck head"><h3>🪙 Money Map</h3><p>Visualise payment flows, deposits, penalties and financial exposure.</p></div>')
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
                '<stop offset=".7" stop-color="#8b4dff"/><stop offset="1" stop-color="#e14bd8"/></linearGradient></defs>' + ribbons + waves + low)
    stars = uri("".join(f'<circle cx="{(i * 263) % 1600}" cy="{(i * 151 + i * i * 7) % 900}" r="{2.2 if i % 11 == 0 else 1}" '
                        f'fill="{("#7fe9ff", "#b794ff", "#fff")[i % 3]}" opacity="{.3 + (i % 4) * .15}"/>' for i in range(160)))
    a = "html body .stApp.stApp.stApp"
    return (f'<style>{a}{{background:radial-gradient(55vw 40vw at 58% 42%,#2f55e088,transparent 70%),radial-gradient(45vw 35vw at 100% 10%,#a12ff088,transparent 70%),'
            f'radial-gradient(50vw 40vw at 15% 100%,#6a22c977,transparent 70%),linear-gradient(160deg,#030718,#060a22 55%,#090620)!important;background-attachment:fixed!important}}'
            f'{a} [data-testid="stAppViewContainer"],{a} [data-testid="stMain"],{a} header[data-testid="stHeader"]{{background:transparent!important}}'
            f'{a} .fx,{a} .bgfx{{display:none!important}}'
            f'{a}::before,{a}::after{{content:""!important;display:block!important;position:fixed!important;inset:-3%!important;pointer-events:none;mask:none!important;-webkit-mask:none!important;will-change:transform}}'
            f'{a}::before{{background:{stars} center/cover!important;animation:twinkle 7s ease-in-out infinite alternate!important}}'
            f'{a}::after{{background:{waves} center/100% 100% no-repeat!important;animation:drift 18s ease-in-out infinite alternate!important}}'
            '@keyframes twinkle{from{opacity:.35}to{opacity:.85}}@keyframes drift{from{transform:translate3d(-1.5%,0,0)}to{transform:translate3d(1.5%,1%,0) scaleY(1.05)}}'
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
.g.b3{grid-template-columns:1fr 1.1fr 1fr}@media(max-width:700px){.g.b3{grid-template-columns:1fr}.ttl h2{font-size:22px}.ttl em{display:none}}</style>"""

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
            '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#3aa8ff" stop-opacity=".55"/><stop offset="1" stop-color="#3aa8ff" stop-opacity="0"/></linearGradient>'
            '<filter id="bloom" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')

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
else document.querySelectorAll('.hero svg').forEach(s=>{const h=s.parentElement;s.style.transition='transform .25s ease-out';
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
@media(max-width:700px){.k{grid-template-columns:1fr 1fr}.m,.t{grid-template-columns:1fr}.big{font-size:18px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""
# the frame grows to fit its content, so stacked phone layouts are not cut off
# shrink on desktop so a whole page fits the window; phones stack and scroll
FIT = """<script>const fit=()=>{try{const b=document.body;b.style.zoom=1;const h=b.offsetHeight;if(!h)return;
const z=parent.innerWidth>700?Math.max(.65,Math.min(1,(parent.innerHeight-90)/(h+16))):1;b.style.zoom=z;frameElement.style.height=Math.ceil((h+16)*z)+'px'}catch(e){}};
addEventListener('resize',fit);addEventListener('load',fit);setTimeout(fit,300)</script>"""

def scene(body, height, cosmic=True):
    components.html(CSS + (GLASS if cosmic else "") + body + FIT + (TILT if cosmic else ""), height=height, scrolling=True)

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
        items.append({"id": c["id"], "title": c["title"], "level": c.get("level", "Low"), "text": c.get("explanation") or c["text"][:400]})
    colour = {"High": "#ff5c8a", "Medium": "#ffc83d", "Low": "#2ef2a0"}
    icons = (("terminat", "⛔"), ("pay|fee|rent", "💰"), ("liabil|indemn", "🛡️"), ("confidential", "🔒"), ("disput|arbitrat|law", "⚖️"), ("property", "©️"))
    body = art_defs() + platform3d(450, 385)
    for rx, ry, tilt, c, s in ((370, 178, 0, "#8b5cff", 26), (300, 105, -14, "#2ee6f0", 19), (300, 105, 14, "#ff6be8", 23)):
        orbit = f"M{450 - rx} 235a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0"
        body += (f'<g transform="rotate({tilt} 450 235)"><path d="{orbit}" fill="none" stroke="{c}" stroke-opacity=".45"/>'
                 f'<circle r="4" fill="#fff" filter="url(#bloom)"><animateMotion dur="{s}s" repeatCount="indefinite" path="{orbit}"/></circle></g>')
    body += "".join(f'<circle class="pulse" cx="{(i * 137) % 900}" cy="{(i * 89) % 480}" r="1.8" fill="{C[i % 2]}" color="{C[i % 2]}"/>' for i in range(30))
    for c in clauses:
        x, y = pos[c["id"]]
        body += f'<path d="M450 235L{x:.0f} {y:.0f}" stroke="{colour[c.get("level", "Low")]}" stroke-width="1.5" opacity=".45"/>'
    for l in links:
        (x1, y1), (x2, y2) = pos[l["a"]], pos[l["b"]]
        body += f'<g class="e" data-a="{escape(l["a"])}" data-b="{escape(l["b"])}">' + flow(f"M{x1:.0f} {y1:.0f}Q450 235 {x2:.0f} {y2:.0f}", "#ff5c8a" if l["kind"] == "conflicts" else "#2ee6f0") + "</g>"
    body += document3d(450, 228)
    for c in clauses:
        x, y = pos[c["id"]]
        col = colour[c.get("level", "Low")]
        icon = next((i for p, i in icons if re.search(p, c["title"], re.I)), "🧩")
        name = c["title"] if len(c["title"]) <= 16 else c["title"][:15] + "…"
        orb = (f'<circle r="60" fill="{col}" opacity=".16" filter="url(#bloom)"/><circle r="50" fill="url(#o{col[1:]})" stroke="{col}" stroke-width="2.5"/>'
               f'<ellipse class="f spin" rx="62" ry="17" fill="none" stroke="{col}" opacity=".55" transform="rotate(-12)"/>'
               f'<text y="-2" font-size="30">{icon}</text><text y="27" fill="#fff" font-size="12.5" font-weight="bold" stroke="#050920" stroke-width="3" paint-order="stroke">{escape(name)}</text>')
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
    scene(title("🕸️", "Constellation", "Map hidden dependencies, clause clusters and conflict hotspots.", name and f"Contract: {name}")
          + f'<div class="g m"><div><div class="bt"><button data-v="Graph">Graph</button><button data-v="Matrix">Matrix</button><button data-v="Table">Table</button><span></span><button data-z=".15">+</button><button data-z="-.15">−</button></div>'
          + f'<div id=Graph class="v" style="overflow:auto"><div class="hero"><svg style="--h:430px" viewBox="0 0 900 480">{body}</svg></div></div><div id=Matrix class="v p sc" style="display:none;max-height:430px"></div><div id=Table class="v p sc" style="display:none;max-height:430px"></div></div>'
          + '<div>' + box('<div id=d class=sc style="max-height:215px"></div>', "#4f8cff", "Clause details") + '<div style=height:8px></div>' + box('<div id=rel class=sc></div>', "#b26bff", "Related clauses") + '</div></div>'
          + '<div class="g b3">' + box(f'<div class="g t" style="margin:0;text-align:center">{stats}</div>', "#4f8cff", "Graph insights")
          + box(f'<div style="display:flex;gap:12px;align-items:center">{ring}<div style="flex:1">{legend}</div></div>', "#2ee6f0", "Risk distribution")
          + box(f'<div style="display:flex;gap:6px">{chips}</div>', "#b26bff", "Cluster view") + '</div>'
          + box('<div id=fl style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"></div>', "#8b5cff", "Dependency flow")
          + "<style>.bt{display:flex;gap:6px}.bt span{flex:1}button{background:#0b1545;color:#fff;border:1px solid #6d7dff88;border-radius:9px;padding:5px 12px;cursor:pointer}button.on{background:#5b2fd0;box-shadow:0 0 12px #8b5cff}</style>"
          + f'<script>const N={js(items)},L={js(links)},H={js(colour)},$=s=>document.querySelectorAll(s);'
          + """const el=(t,x,p,c)=>{const e=document.createElement(t);e.textContent=x;if(c)e.className=c;p.append(e);return e};
function pick(id){const n=N.find(x=>x.id==id),rel=L.filter(l=>l.a==id||l.b==id),near=new Set(rel.flatMap(l=>[l.a,l.b])).add(id);
$('.n').forEach(g=>g.classList.toggle('dim',!near.has(g.dataset.id)));$('.e').forEach(g=>g.classList.toggle('dim',g.dataset.a!=id&&g.dataset.b!=id));
const d=document.getElementById('d'),r=document.getElementById('rel');d.textContent='';r.textContent='';
el('span',n.level+' risk',d,'tag').style.setProperty('--t',H[n.level]);el('b',n.title,d);el('p',n.text,d).style.fontSize='13px';
const dep=rel.filter(l=>l.kind!='topic').length;
[['Linked clauses',rel.length],['Dependency',dep>1?'High':dep?'Some':'None found'],['Cluster',n.cluster]].forEach(([k,v])=>{const w=el('div','',d,'row');el('span',k,w);el('b',v,w)});
rel.forEach(l=>{const o=l.a==id?l.b:l.a,row=el('div','',r,'r');row.title=l.reason;el('span',N.find(x=>x.id==o).title,row);el('b','›',row);row.onclick=()=>pick(o)});
if(!rel.length)el('small','No links found for this clause.',r);
const f=document.getElementById('fl');f.textContent='';el('b',n.title,f,'tag').style.setProperty('--t',H[n.level]);
rel.slice(0,4).forEach(l=>{const o=N.find(x=>x.id==(l.a==id?l.b:l.a));el('b','→',f);el('button',o.title,f).onclick=()=>pick(o.id)})}
const tb=(id,rows)=>{const t=el('table','',document.getElementById(id));t.style.cssText='width:100%;font-size:12px;border-collapse:collapse;text-align:left';
rows.forEach(r=>{const tr=el('tr','',t);r.forEach(v=>el('td',v,tr).style.cssText='padding:5px;border-bottom:1px solid #ffffff18')})};
tb('Matrix',[['',...N.map((x,i)=>i+1)],...N.map((a,i)=>[(i+1)+'. '+a.title,...N.map(b=>L.some(l=>(l.a==a.id&&l.b==b.id)||(l.b==a.id&&l.a==b.id))?'●':'·')])]);
tb('Table',[['Clause','Risk','Cluster','Links'],...N.map(n=>[n.title,n.level,n.cluster,L.filter(l=>l.a==n.id||l.b==n.id).length])]);
const view=v=>{$('.v').forEach(e=>e.style.display=e.id==v?'':'none');$('[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v==v))};
$('[data-v]').forEach(b=>b.onclick=()=>view(b.dataset.v));view('Graph');
let z=1;$('[data-z]').forEach(b=>b.onclick=()=>{z=Math.max(1,Math.min(1.75,z+ +b.dataset.z));const h=document.querySelector('.hero');h.style.width=z*100+'%';h.querySelector('svg').style.maxHeight=430*z+'px';document.getElementById('Graph').style.maxHeight='440px'});
$('.n').forEach(g=>g.onclick=()=>pick(g.dataset.id));if(N.length)pick(N[0].id)</script>""", 860, cosmic=True)

def money_scene(sections, rows, chart, days, cards):
    rs = lambda v: f"Rs. {v:,.0f}"
    parties = ("Licensor", "Licensee") if re.search("licensor", " ".join(sections), re.I) else ("First party", "Second party")
    colours = dict(zip(chart, (C[3], C[1], C[2], C[0], C[4], C[5])))
    total = sum(chart.values()) or 1
    icon = {"Payment": "💳", "Deposit": "🏦", "Penalty": "⚠️", "Damages": "💥", "Liability cap": "🛡️"}
    def card(x, y, name, sub, c, mark, key=""):
        return (f'<g class="n pulse" color="{c}" data-k="{key}"><rect x="{x}" y="{y - 34}" width="230" height="68" rx="16" fill="#0a1238" stroke="{c}" stroke-width="2.5"/>'
                f'<circle cx="{x + 38}" cy="{y}" r="25" fill="url(#o{c[1:]})" stroke="{c}" filter="url(#bloom)"/><text x="{x + 38}" y="{y + 9}" font-size="24">{mark}</text>'
                f'<text x="{x + 142}" y="{y - 5}" fill="#fff" font-size="17" font-weight="bold">{name}</text><text x="{x + 142}" y="{y + 19}" fill="#dbe6ff" font-size="15">{sub}</text></g>')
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
                   for (n, v), c, m in zip(cards, (C[0], C[1], C[2], C[4]), ("🪙", "🏦", "🕒", "🛡️")))
    daily = sum(r["amount"] for r in rows if r["per_day"])
    base = cards[3][1] - daily * days
    spans = sorted({0, 30, 60, days})
    whatif = "".join(f'<div class="p" style="--c:{C[1] if d == days else C[0]};flex:1;text-align:center"><small>{"On time" if not d else f"+{d} days"}</small><br><b>{rs(base + daily * d)}</b></div>' for d in spans)
    top = base + daily * max(spans[-1], 1) or 1
    pts = [(30 + 340 * d / spans[-1], 105 - 85 * (base + daily * d) / top) for d in spans]
    path = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    curve_art = (f'<path d="{path}L370 110H30Z" fill="#b26bff" opacity=".2"/>' + flow(path, C[1])
                 + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="#fff"/><text x="{x:.0f}" y="128" fill="#aebbd8" font-size="12">{d}d</text>' for (x, y), d in zip(pts, spans)))
    extra = ('<div class="g m">' + box(f'<div style="display:flex;gap:6px;flex-wrap:wrap">{whatif}</div>', "#4f8cff", "What-if analysis")
             + box(f"<svg style='--h:110px' viewBox='0 0 400 135'>{curve_art}</svg>", "#b26bff", "Exposure against delay") + "</div>") if daily else ""
    src = [{"k": r["kind"], "s": r["source"]} for r in rows]
    scene(f'<div class="g k">{tops}</div><div class="g hero"><svg style="--h:380px" viewBox="0 0 900 400">{body}</svg></div>'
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
          + box(f'<div style="display:flex;justify-content:center">{ring}</div><div class="sc" style="max-height:100px">{keys}</div>', "#b26bff", "Time by task") + "</div>"
          + '<div class="g w">' + box(f'<div class="tl">{flowline}</div>', "#4f8cff", "Execution timeline") + box(f'<div class="sc" style="max-height:90px">{system}</div>', "#b26bff", "System activity") + "</div>"
          + '<div class="g t">' + box("".join(f'<div class="row"><span>✅ {n}</span></div>' for n in notes), "#b26bff", "Quality insights")
          + box(f"<table><tr><th>Run</th><th>Contract</th><th>Health</th><th>Time</th><th></th></tr>{table}</table>", "#4f8cff", "Recent runs")
          + box(f'<div style="display:flex;align-items:flex-end;min-height:160px">{cols}</div><small>Health score, with time</small>', "#b26bff", "Run comparison") + "</div>", 900)

def rag_scene(chat, sections):
    question = next((b for r, b in reversed(chat) if r == "user"), "")
    reply = chat[-1][1] if chat else "Ask a question below. The answer and its sources appear here."
    cited = [int(x) for x in dict.fromkeys(re.findall(r"\bS(\d+)\b", reply)) if int(x) < len(sections)] if chat else []
    words = set(re.findall(r"\w{4,}", question.lower()))
    body = art_defs() + "".join(flow(d, c) for d, c in (("M190 170C230 170 220 70 260 70", C[0]), ("M190 170C230 170 220 270 260 270", C[1]),
        ("M450 70C500 70 470 170 505 170", C[0]), ("M450 270C500 270 470 170 505 170", C[1]), ("M665 170H700", C[1]), ("M850 170H875", C[3])))
    def card(x, y, w, h, c, icon, name, sub):
        return (f'<g class="pulse" color="{c}"><rect x="{x}" y="{y - h / 2}" width="{w}" height="{h}" rx="16" fill="#0a1238" stroke="{c}" stroke-width="2.5"/>'
                f'<text x="{x + w / 2}" y="{y - 18}" font-size="24">{icon}</text><text x="{x + w / 2}" y="{y + 9}" fill="#fff" font-size="15" font-weight="bold">{name}</text>'
                f'<text x="{x + w / 2}" y="{y + 30}" fill="#b9c8ff" font-size="12">{escape(sub)}</text></g>')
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
          + '<div class="g m">' + box(f'<div style="height:150px;overflow:auto;white-space:pre-wrap">{escape(reply)}</div>', "#b26bff", "Answer")
          + box(f'<div style="height:150px;overflow:auto">{evidence or "<small>No cited sections yet.</small>"}</div>', "#4f8cff", "Evidence and citations") + "</div>"
          + box(f'<table style="width:100%;font-size:13px;text-align:left"><tr><th>#</th><th>Source</th><th>Question words found</th></tr>{rows}</table>', "#2ee6f0", "Closest sections by keyword")
          + "<small>Short contracts are read in full. Long ones use both search paths.</small>", 860)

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
    # money() runs on every rerun, so the one-file backdrop switch lives here
    if st.session_state.get("nav", "Overview") != "Overview":
        ui.html(cosmos_css())
    title, pick, late = st.columns([2, 1.2, 1.2])
    with title:
        ui.html(DECK_CSS)
        ui.html('<div class="deck head"><h3>🪙 Money Map</h3><p>Visualise payment flows, deposits, penalties and financial exposure.</p></div>')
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
                '<stop offset=".7" stop-color="#8b4dff"/><stop offset="1" stop-color="#e14bd8"/></linearGradient></defs>' + ribbons + waves + low)
    stars = uri("".join(f'<circle cx="{(i * 263) % 1600}" cy="{(i * 151 + i * i * 7) % 900}" r="{2.2 if i % 11 == 0 else 1}" '
                        f'fill="{("#7fe9ff", "#b794ff", "#fff")[i % 3]}" opacity="{.3 + (i % 4) * .15}"/>' for i in range(160)))
    a = "html body .stApp.stApp.stApp"
    return (f'<style>{a}{{background:radial-gradient(55vw 40vw at 58% 42%,#2f55e088,transparent 70%),radial-gradient(45vw 35vw at 100% 10%,#a12ff088,transparent 70%),'
            f'radial-gradient(50vw 40vw at 15% 100%,#6a22c977,transparent 70%),linear-gradient(160deg,#030718,#060a22 55%,#090620)!important;background-attachment:fixed!important}}'
            f'{a} [data-testid="stAppViewContainer"],{a} [data-testid="stMain"],{a} header[data-testid="stHeader"]{{background:transparent!important}}'
            f'{a} .fx,{a} .bgfx{{display:none!important}}'
            f'{a}::before,{a}::after{{content:""!important;display:block!important;position:fixed!important;inset:-3%!important;pointer-events:none;mask:none!important;-webkit-mask:none!important;will-change:transform}}'
            f'{a}::before{{background:{stars} center/cover!important;animation:twinkle 7s ease-in-out infinite alternate!important}}'
            f'{a}::after{{background:{waves} center/100% 100% no-repeat!important;animation:drift 18s ease-in-out infinite alternate!important}}'
            '@keyframes twinkle{from{opacity:.35}to{opacity:.85}}@keyframes drift{from{transform:translate3d(-1.5%,0,0)}to{transform:translate3d(1.5%,1%,0) scaleY(1.05)}}'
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
.g.b3{grid-template-columns:1fr 1.1fr 1fr}@media(max-width:700px){.g.b3{grid-template-columns:1fr}.ttl h2{font-size:22px}.ttl em{display:none}}</style>"""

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
            '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#3aa8ff" stop-opacity=".55"/><stop offset="1" stop-color="#3aa8ff" stop-opacity="0"/></linearGradient>'
            '<filter id="bloom" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')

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
else document.querySelectorAll('.hero svg').forEach(s=>{const h=s.parentElement;s.style.transition='transform .25s ease-out';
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
@media(max-width:700px){.k{grid-template-columns:1fr 1fr}.m,.t{grid-template-columns:1fr}.big{font-size:18px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""
# the frame grows to fit its content, so stacked phone layouts are not cut off
# shrink on desktop so a whole page fits the window; phones stack and scroll
FIT = """<script>const fit=()=>{try{const b=document.body;b.style.zoom=1;const h=b.offsetHeight;if(!h)return;
const z=parent.innerWidth>700?Math.max(.65,Math.min(1,(parent.innerHeight-90)/(h+16))):1;b.style.zoom=z;frameElement.style.height=Math.ceil((h+16)*z)+'px'}catch(e){}};
addEventListener('resize',fit);addEventListener('load',fit);setTimeout(fit,300)</script>"""

def scene(body, height, cosmic=True):
    components.html(CSS + (GLASS if cosmic else "") + body + FIT + (TILT if cosmic else ""), height=height, scrolling=True)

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
        items.append({"id": c["id"], "title": c["title"], "level": c.get("level", "Low"), "text": c.get("explanation") or c["text"][:400]})
    colour = {"High": "#ff5c8a", "Medium": "#ffc83d", "Low": "#2ef2a0"}
    icons = (("terminat", "⛔"), ("pay|fee|rent", "💰"), ("liabil|indemn", "🛡️"), ("confidential", "🔒"), ("disput|arbitrat|law", "⚖️"), ("property", "©️"))
    body = art_defs() + platform3d(450, 385)
    for rx, ry, tilt, c, s in ((370, 178, 0, "#8b5cff", 26), (300, 105, -14, "#2ee6f0", 19), (300, 105, 14, "#ff6be8", 23)):
        orbit = f"M{450 - rx} 235a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0"
        body += (f'<g transform="rotate({tilt} 450 235)"><path d="{orbit}" fill="none" stroke="{c}" stroke-opacity=".45"/>'
                 f'<circle r="4" fill="#fff" filter="url(#bloom)"><animateMotion dur="{s}s" repeatCount="indefinite" path="{orbit}"/></circle></g>')
    body += "".join(f'<circle class="pulse" cx="{(i * 137) % 900}" cy="{(i * 89) % 480}" r="1.8" fill="{C[i % 2]}" color="{C[i % 2]}"/>' for i in range(30))
    for c in clauses:
        x, y = pos[c["id"]]
        body += f'<path d="M450 235L{x:.0f} {y:.0f}" stroke="{colour[c.get("level", "Low")]}" stroke-width="1.5" opacity=".45"/>'
    for l in links:
        (x1, y1), (x2, y2) = pos[l["a"]], pos[l["b"]]
        body += f'<g class="e" data-a="{escape(l["a"])}" data-b="{escape(l["b"])}">' + flow(f"M{x1:.0f} {y1:.0f}Q450 235 {x2:.0f} {y2:.0f}", "#ff5c8a" if l["kind"] == "conflicts" else "#2ee6f0") + "</g>"
    body += document3d(450, 228)
    for c in clauses:
        x, y = pos[c["id"]]
        col = colour[c.get("level", "Low")]
        icon = next((i for p, i in icons if re.search(p, c["title"], re.I)), "🧩")
        name = c["title"] if len(c["title"]) <= 16 else c["title"][:15] + "…"
        orb = (f'<circle r="60" fill="{col}" opacity=".16" filter="url(#bloom)"/><circle r="50" fill="url(#o{col[1:]})" stroke="{col}" stroke-width="2.5"/>'
               f'<ellipse class="f spin" rx="62" ry="17" fill="none" stroke="{col}" opacity=".55" transform="rotate(-12)"/>'
               f'<text y="-2" font-size="30">{icon}</text><text y="27" fill="#fff" font-size="12.5" font-weight="bold" stroke="#050920" stroke-width="3" paint-order="stroke">{escape(name)}</text>')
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
    scene(title("🕸️", "Constellation", "Map hidden dependencies, clause clusters and conflict hotspots.", name and f"Contract: {name}")
          + f'<div class="g m"><div><div class="bt"><button data-v="Graph">Graph</button><button data-v="Matrix">Matrix</button><button data-v="Table">Table</button><span></span><button data-z=".15">+</button><button data-z="-.15">−</button></div>'
          + f'<div id=Graph class="v" style="overflow:auto"><div class="hero"><svg style="--h:430px" viewBox="0 0 900 480">{body}</svg></div></div><div id=Matrix class="v p sc" style="display:none;max-height:430px"></div><div id=Table class="v p sc" style="display:none;max-height:430px"></div></div>'
          + '<div>' + box('<div id=d class=sc style="max-height:215px"></div>', "#4f8cff", "Clause details") + '<div style=height:8px></div>' + box('<div id=rel class=sc></div>', "#b26bff", "Related clauses") + '</div></div>'
          + '<div class="g b3">' + box(f'<div class="g t" style="margin:0;text-align:center">{stats}</div>', "#4f8cff", "Graph insights")
          + box(f'<div style="display:flex;gap:12px;align-items:center">{ring}<div style="flex:1">{legend}</div></div>', "#2ee6f0", "Risk distribution")
          + box(f'<div style="display:flex;gap:6px">{chips}</div>', "#b26bff", "Cluster view") + '</div>'
          + box('<div id=fl style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"></div>', "#8b5cff", "Dependency flow")
          + "<style>.bt{display:flex;gap:6px}.bt span{flex:1}button{background:#0b1545;color:#fff;border:1px solid #6d7dff88;border-radius:9px;padding:5px 12px;cursor:pointer}button.on{background:#5b2fd0;box-shadow:0 0 12px #8b5cff}</style>"
          + f'<script>const N={js(items)},L={js(links)},H={js(colour)},$=s=>document.querySelectorAll(s);'
          + """const el=(t,x,p,c)=>{const e=document.createElement(t);e.textContent=x;if(c)e.className=c;p.append(e);return e};
function pick(id){const n=N.find(x=>x.id==id),rel=L.filter(l=>l.a==id||l.b==id),near=new Set(rel.flatMap(l=>[l.a,l.b])).add(id);
$('.n').forEach(g=>g.classList.toggle('dim',!near.has(g.dataset.id)));$('.e').forEach(g=>g.classList.toggle('dim',g.dataset.a!=id&&g.dataset.b!=id));
const d=document.getElementById('d'),r=document.getElementById('rel');d.textContent='';r.textContent='';
el('span',n.level+' risk',d,'tag').style.setProperty('--t',H[n.level]);el('b',n.title,d);el('p',n.text,d).style.fontSize='13px';
const dep=rel.filter(l=>l.kind!='topic').length;
[['Linked clauses',rel.length],['Dependency',dep>1?'High':dep?'Some':'None found'],['Cluster',n.cluster]].forEach(([k,v])=>{const w=el('div','',d,'row');el('span',k,w);el('b',v,w)});
rel.forEach(l=>{const o=l.a==id?l.b:l.a,row=el('div','',r,'r');row.title=l.reason;el('span',N.find(x=>x.id==o).title,row);el('b','›',row);row.onclick=()=>pick(o)});
if(!rel.length)el('small','No links found for this clause.',r);
const f=document.getElementById('fl');f.textContent='';el('b',n.title,f,'tag').style.setProperty('--t',H[n.level]);
rel.slice(0,4).forEach(l=>{const o=N.find(x=>x.id==(l.a==id?l.b:l.a));el('b','→',f);el('button',o.title,f).onclick=()=>pick(o.id)})}
const tb=(id,rows)=>{const t=el('table','',document.getElementById(id));t.style.cssText='width:100%;font-size:12px;border-collapse:collapse;text-align:left';
rows.forEach(r=>{const tr=el('tr','',t);r.forEach(v=>el('td',v,tr).style.cssText='padding:5px;border-bottom:1px solid #ffffff18')})};
tb('Matrix',[['',...N.map((x,i)=>i+1)],...N.map((a,i)=>[(i+1)+'. '+a.title,...N.map(b=>L.some(l=>(l.a==a.id&&l.b==b.id)||(l.b==a.id&&l.a==b.id))?'●':'·')])]);
tb('Table',[['Clause','Risk','Cluster','Links'],...N.map(n=>[n.title,n.level,n.cluster,L.filter(l=>l.a==n.id||l.b==n.id).length])]);
const view=v=>{$('.v').forEach(e=>e.style.display=e.id==v?'':'none');$('[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v==v))};
$('[data-v]').forEach(b=>b.onclick=()=>view(b.dataset.v));view('Graph');
let z=1;$('[data-z]').forEach(b=>b.onclick=()=>{z=Math.max(1,Math.min(1.75,z+ +b.dataset.z));const h=document.querySelector('.hero');h.style.width=z*100+'%';h.querySelector('svg').style.maxHeight=430*z+'px';document.getElementById('Graph').style.maxHeight='440px'});
$('.n').forEach(g=>g.onclick=()=>pick(g.dataset.id));if(N.length)pick(N[0].id)</script>""", 860, cosmic=True)

def money_scene(sections, rows, chart, days, cards):
    rs = lambda v: f"Rs. {v:,.0f}"
    parties = ("Licensor", "Licensee") if re.search("licensor", " ".join(sections), re.I) else ("First party", "Second party")
    colours = dict(zip(chart, (C[3], C[1], C[2], C[0], C[4], C[5])))
    total = sum(chart.values()) or 1
    icon = {"Payment": "💳", "Deposit": "🏦", "Penalty": "⚠️", "Damages": "💥", "Liability cap": "🛡️"}
    def card(x, y, name, sub, c, mark, key=""):
        return (f'<g class="n pulse" color="{c}" data-k="{key}"><rect x="{x}" y="{y - 34}" width="230" height="68" rx="16" fill="#0a1238" stroke="{c}" stroke-width="2.5"/>'
                f'<circle cx="{x + 38}" cy="{y}" r="25" fill="url(#o{c[1:]})" stroke="{c}" filter="url(#bloom)"/><text x="{x + 38}" y="{y + 9}" font-size="24">{mark}</text>'
                f'<text x="{x + 142}" y="{y - 5}" fill="#fff" font-size="17" font-weight="bold">{name}</text><text x="{x + 142}" y="{y + 19}" fill="#dbe6ff" font-size="15">{sub}</text></g>')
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
                   for (n, v), c, m in zip(cards, (C[0], C[1], C[2], C[4]), ("🪙", "🏦", "🕒", "🛡️")))
    daily = sum(r["amount"] for r in rows if r["per_day"])
    base = cards[3][1] - daily * days
    spans = sorted({0, 30, 60, days})
    whatif = "".join(f'<div class="p" style="--c:{C[1] if d == days else C[0]};flex:1;text-align:center"><small>{"On time" if not d else f"+{d} days"}</small><br><b>{rs(base + daily * d)}</b></div>' for d in spans)
    top = base + daily * max(spans[-1], 1) or 1
    pts = [(30 + 340 * d / spans[-1], 105 - 85 * (base + daily * d) / top) for d in spans]
    path = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    curve_art = (f'<path d="{path}L370 110H30Z" fill="#b26bff" opacity=".2"/>' + flow(path, C[1])
                 + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="#fff"/><text x="{x:.0f}" y="128" fill="#aebbd8" font-size="12">{d}d</text>' for (x, y), d in zip(pts, spans)))
    extra = ('<div class="g m">' + box(f'<div style="display:flex;gap:6px;flex-wrap:wrap">{whatif}</div>', "#4f8cff", "What-if analysis")
             + box(f"<svg style='--h:110px' viewBox='0 0 400 135'>{curve_art}</svg>", "#b26bff", "Exposure against delay") + "</div>") if daily else ""
    src = [{"k": r["kind"], "s": r["source"]} for r in rows]
    scene(f'<div class="g k">{tops}</div><div class="g hero"><svg style="--h:380px" viewBox="0 0 900 400">{body}</svg></div>'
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
          + box(f'<div style="display:flex;justify-content:center">{ring}</div><div class="sc" style="max-height:100px">{keys}</div>', "#b26bff", "Time by task") + "</div>"
          + '<div class="g w">' + box(f'<div class="tl">{flowline}</div>', "#4f8cff", "Execution timeline") + box(f'<div class="sc" style="max-height:90px">{system}</div>', "#b26bff", "System activity") + "</div>"
          + '<div class="g t">' + box("".join(f'<div class="row"><span>✅ {n}</span></div>' for n in notes), "#b26bff", "Quality insights")
          + box(f"<table><tr><th>Run</th><th>Contract</th><th>Health</th><th>Time</th><th></th></tr>{table}</table>", "#4f8cff", "Recent runs")
          + box(f'<div style="display:flex;align-items:flex-end;min-height:160px">{cols}</div><small>Health score, with time</small>', "#b26bff", "Run comparison") + "</div>", 900)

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
