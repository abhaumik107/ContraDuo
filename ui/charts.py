"""Constellation, activity chart and risk radar."""
from math import cos
from math import sin
from random import Random
from ui.styles import COLORS
import base64
import json
import streamlit as st

SKY = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;font-family:system-ui,sans-serif;color:#f7f4ec;background:transparent}
.wrap{display:flex;flex-wrap:wrap;gap:12px}
svg{flex:3 1 460px;height:540px;border-radius:20px;border:1px solid #ffffff30;background:radial-gradient(circle at 50% 50%,#2c2a26,#0e0e0c 75%);touch-action:none}
aside{flex:1 1 220px;height:508px;overflow:auto;padding:16px;border-radius:20px;border:1px solid #ffffff30;background:#201e1bd9}
h3{margin:0 0 6px}p{margin:6px 0;line-height:1.5;color:#f7f4ec;font-size:.92rem}
.link{border-left:3px solid var(--c);padding:6px 10px;margin:10px 0;border-radius:6px;background:#ffffff0d;cursor:pointer}
.star{fill:#fff;animation:tw 3s ease-in-out infinite alternate}
.node{cursor:grab;transition:opacity .35s}.node circle{transition:r .25s}.node text{fill:#f7f4ec;font-size:13px;text-anchor:middle;pointer-events:none}
.node:focus{outline:none}.node:focus .core,.node:hover .core{stroke:#fff;stroke-width:3}
.edge{transition:opacity .35s;stroke-linecap:round}.conflicts{stroke-dasharray:10 8;animation:flow 1s linear infinite}.depends{stroke-dasharray:2 9;animation:flow 1.6s linear infinite}
.dim{opacity:.28}.wave{fill:none;stroke-width:2;animation:wave .9s ease-out forwards}
.key{font-size:.8rem;color:#a8a092;margin:8px 4px 0}
@keyframes tw{from{opacity:.1}to{opacity:.8}}@keyframes flow{to{stroke-dashoffset:-36}}@keyframes wave{to{r:90;opacity:0}}
.core{filter:drop-shadow(0 0 9px currentColor)}.node .core{filter:drop-shadow(0 0 10px #ffd57a)}.edge.depends{stroke:#2ef2d0;filter:drop-shadow(0 0 6px #2ef2d0)}.edge.conflicts{filter:drop-shadow(0 0 6px #ff7a6b)}
svg,aside{box-shadow:0 0 22px #2ef2d033}.link:hover{box-shadow:0 0 16px #2ef2d066}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media(max-width:690px){svg{flex-basis:100%;width:100%;height:270px;touch-action:pan-y}aside{flex-basis:100%;height:230px}.node text{font-size:22px}}
</style><div class="wrap"><svg viewBox="0 0 800 540" role="img" aria-label="Map of linked clauses"></svg><aside></aside></div>
<div class="key">Red dashes: conflict. Teal dots: dependency. Faint line: same topic. Bigger star: higher risk. Click or drag a star.</div>
<script>
const D = __DATA__, NS = "http://www.w3.org/2000/svg", svg = document.querySelector("svg"), panel = document.querySelector("aside");
const COL = {conflicts:"#ff4d6d", depends:"#2ef2d0", _old:"#f7f4ec", topic:"#a97bff"};
const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent && parent.appendChild(e); return e; };
for (let i = 0; i < 110; i++) el("circle", {class:"star", cx:Math.random()*800, cy:Math.random()*540, r:(i%3)*.5+.5, style:`animation-delay:${(i%17)/6}s`}, svg);
const N = D.nodes.map((n, i) => { const a = 2*Math.PI*i/D.nodes.length - Math.PI/2, k = i%2 ? .68 : 1;
  return {...n, x:400 + 310*k*Math.cos(a), y:265 + 200*k*Math.sin(a), r:9 + n.score*1.7}; });
const by = Object.fromEntries(N.map(n => [n.id, n]));
const E = D.links.map(l => ({...l, line: el("line", {class:"edge " + l.kind, stroke:COL[l.kind], "stroke-width":l.kind=="topic"?1.5:3, opacity:l.kind=="topic"?.45:.95}, svg)}));
const place = () => { E.forEach(e => { const a = by[e.a], b = by[e.b]; e.line.setAttribute("x1",a.x); e.line.setAttribute("y1",a.y); e.line.setAttribute("x2",b.x); e.line.setAttribute("y2",b.y); });
  N.forEach(n => n.g.setAttribute("transform", `translate(${n.x},${n.y})`)); };
const add = (tag, text, cls) => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; panel.appendChild(e); return e; };
function select(n) {
  const near = new Set([n.id]), mine = E.filter(e => e.a == n.id || e.b == n.id);
  mine.forEach(e => { near.add(e.a); near.add(e.b); });
  N.forEach(m => m.g.classList.toggle("dim", mine.length > 0 && !near.has(m.id)));
  E.forEach(e => e.line.classList.toggle("dim", mine.length > 0 && !mine.includes(e)));
  const w = el("circle", {class:"wave", r:n.r, stroke:n.color}, n.g); setTimeout(() => w.remove(), 900);
  panel.textContent = ""; add("h3", n.title).style.color = n.color; add("p", `${n.level} risk, ${n.score}/10`); add("p", n.why);
  add("p", mine.length ? `Touches ${near.size - 1} other clause(s):` : "No links found to other clauses.");
  mine.forEach(e => { const o = by[e.a == n.id ? e.b : e.a], box = add("div", "", "link"); box.style.setProperty("--c", COL[e.kind]);
    const t = document.createElement("b"); t.textContent = o.title; const why = document.createElement("p"); why.textContent = e.reason; box.append(t, why); box.onclick = () => select(o); });
}
let drag = null;
N.forEach(n => { n.g = el("g", {class:"node", tabindex:0}, svg);
  el("circle", {r:n.r*2.1, fill:n.color, opacity:.13}, n.g); el("circle", {class:"core", r:n.r, fill:n.color}, n.g);
  el("text", {y:n.r + 17}, n.g).textContent = n.title.length > (innerWidth < 690 ? 14 : 24) ? n.title.slice(0, innerWidth < 690 ? 13 : 23) + "\u2026" : n.title;
  n.g.addEventListener("pointerdown", ev => { drag = n; svg.setPointerCapture(ev.pointerId); select(n); });
  n.g.addEventListener("keydown", ev => { if (ev.key == "Enter" || ev.key == " ") { ev.preventDefault(); select(n); } }); });
svg.addEventListener("pointermove", ev => { if (!drag) return; const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(svg.getScreenCTM().inverse());
  drag.x = Math.max(20, Math.min(780, p.x)); drag.y = Math.max(20, Math.min(505, p.y)); place(); });
svg.addEventListener("pointerup", () => drag = null);
place();
const linked = N.filter(n => E.some(e => e.a == n.id || e.b == n.id));
if (N.length) select((linked.length ? linked : N).reduce((a, b) => b.score > a.score ? b : a));
</script>"""

def constellation(clauses, links):
    nodes = [{"id": c["id"], "title": c["title"], "score": c["score"], "level": c["level"],
              "color": COLORS[c["level"]], "why": c["explanation"]} for c in clauses]
    # "<" is escaped so contract or model text can never close the script tag
    data = json.dumps({"nodes": nodes, "links": links}).replace("<", "\\u003c")
    st.iframe(SKY.replace("__DATA__", data), height=600)

def line_chart(days, counts):
    top = max(counts) or 1
    pts = [(20 + i * 360 / (len(counts) - 1), 290 - 250 * n / top) for i, n in enumerate(counts)]
    path = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    step = 1 if len(days) <= 7 else 5
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 320' font-family='sans-serif' font-size='11'>"
           "<defs><linearGradient id='a' x2='0' y2='1'><stop stop-color='#2ee6f0' stop-opacity='.55'/><stop offset='1' stop-color='#2ee6f0' stop-opacity='0'/></linearGradient></defs>"
           + "".join(f"<path d='M20 {y}H380' stroke='#5fdcf2' stroke-opacity='.15'/>" for y in (40, 123, 207, 290))
           + f"<polygon points='20,290 {path} 380,290' fill='url(#a)'/><polyline points='{path}' fill='none' stroke='#2ee6f0' stroke-width='3' stroke-dasharray='1200'><animate attributeName='stroke-dashoffset' from='1200' to='0' dur='2s'/></polyline>"
           + "".join(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='3.5' fill='#fff'/>" for x, y in pts)
           + "".join(f"<text x='{pts[i][0]:.0f}' y='312' fill='#93a9c6' text-anchor='middle'>{days[i]:%a}</text>" for i in range(0, len(days), step))
           + f"<text x='20' y='18' fill='#eaf2ff'>{sum(counts)} reviews started · peak {max(counts)} a day</text></svg>")
    return f'<img style="width:100%" alt="Reviews per day" src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}">'

RADAR_CSS = """<style>
.radarbox{display:block;width:100%;max-width:460px;margin:6px auto}
.zones{display:flex;justify-content:space-between;gap:8px}
.zones div{flex:1;text-align:center;padding:8px 4px;border-radius:12px;border:1px solid color-mix(in srgb,var(--c) 55%,transparent);background:color-mix(in srgb,var(--c) 12%,transparent)}
.stApp .zones b{display:block;font-size:2.3rem!important;line-height:1.15;font-weight:800;color:var(--c)!important;text-shadow:none!important}
.stApp .zones span{display:block;font-weight:700;font-size:1rem;color:#fff}.stApp .zones small{font-size:.9rem;color:#c5d6ee}
</style>"""

ZONES = (("High", 78), ("Medium", 114), ("Low", 150))  # riskiest clauses sit nearest the centre

def radar_art(levels):
    """Original holographic radar: each dot is a clause, each coloured arc is that level's share."""
    def turn(seconds, start=0, end=360):
        return (f"<animateTransform attributeName='transform' type='rotate' from='{start} 200 200' to='{end} 200 200' "
                f"dur='{seconds}s' repeatCount='indefinite'/>")
    def ring(r, color, extra=""):
        return f"<circle cx='200' cy='200' r='{r}' fill='none' stroke='{color}' {extra}/>"
    body = "".join(f"<path d='M{v} 0V400M0 {v}H400' stroke='#5fdcf2' stroke-opacity='.08'/>" for v in range(20, 400, 30))
    body += "<circle cx='200' cy='200' r='190' fill='url(#core)'/>"
    body += "<path d='M200 8V392M8 200H392' stroke='#8fefff' stroke-opacity='.28'/>"
    body += "<g>" + turn(60) + ring(188, "#8fefff", "stroke-width='6' stroke-dasharray='1.5 8' opacity='.55'") + "</g>"
    body += "<g>" + turn(24, 360, 0) + ring(172, "#19e3ff", "stroke-width='5' stroke-linecap='round' stroke-dasharray='230 120 60 670' filter='url(#g)'") + "</g>"
    body += "<g>" + turn(34) + ring(132, "#fff", "stroke-opacity='.4' stroke-dasharray='90 40 4 40'") + "</g>"
    for name, r in ZONES:
        color, share = COLORS[name], levels.count(name) / len(levels) if levels else 0
        body += ring(r, color, "stroke-opacity='.22' stroke-width='10'")
        if share:
            length = 6.2832 * r * share
            body += (f"<circle cx='200' cy='200' r='{r}' fill='none' stroke='{color}' stroke-width='6' stroke-linecap='round' "
                     f"transform='rotate(-90 200 200)' stroke-dasharray='{length:.0f} 2000' filter='url(#g)'>"
                     f"<animate attributeName='stroke-dasharray' from='0 2000' to='{length:.0f} 2000' dur='1.6s'/></circle>")
    # sweep: a fading wedge with a bright leading edge
    body += ("<g>" + turn(5) + "<path d='M200 200L200 20A180 180 0 0 1 356 110Z' fill='url(#sweep)'/>"
             "<path d='M200 200L356 110' stroke='#bffcff' stroke-width='2.5' filter='url(#g)'/></g>")
    rnd = Random(7)
    for name, r in ZONES:
        for _ in range(min(levels.count(name), 24)):
            angle, radius = rnd.random() * 6.2832, r - 12 + rnd.random() * 10
            x, y = 200 + radius * cos(angle), 200 + radius * sin(angle)
            body += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4' fill='{COLORS[name]}' filter='url(#g)'/>"
            if name == "High":  # high-risk clauses send out a pulse
                delay = f"{rnd.random() * 2:.1f}s"
                body += (f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4' fill='none' stroke='{COLORS[name]}' stroke-width='2'>"
                         f"<animate attributeName='r' from='4' to='18' dur='2s' begin='{delay}' repeatCount='indefinite'/>"
                         f"<animate attributeName='opacity' from='1' to='0' dur='2s' begin='{delay}' repeatCount='indefinite'/></circle>")
    for degrees in (0, 90, 180, 270):
        body += f"<path transform='rotate({degrees} 200 200)' d='M192 6L200 20L208 6M192 -2L200 12L208 -2' fill='none' stroke='#ffe45c' stroke-width='3'/>"
    body += ("<circle cx='200' cy='200' r='58' fill='#04101f' stroke='#ffe45c' stroke-width='3.5' filter='url(#g)'/>"
             f"<text x='200' y='212' text-anchor='middle' font-family='sans-serif' font-size='54' font-weight='800' fill='#fff'>{len(levels)}</text>"
             "<text x='200' y='236' text-anchor='middle' font-family='sans-serif' font-size='17' font-weight='700' fill='#ffe45c'>clauses</text>")
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 -4 400 408'><defs>"
            "<radialGradient id='core'><stop stop-color='#123a66' stop-opacity='.9'/><stop offset='1' stop-color='#050d1f' stop-opacity='.2'/></radialGradient>"
            "<linearGradient id='sweep' x1='0' y1='0' x2='1' y2='1'><stop stop-color='#2ee6f0' stop-opacity='0'/><stop offset='1' stop-color='#2ee6f0' stop-opacity='.45'/></linearGradient>"
            "<filter id='g' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='3' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
            f"</defs>{body}</svg>")

def risk_radar(levels, contracts):
    cells = ""
    for name, _ in ZONES:
        count = levels.count(name)
        share = f"{100 * count / len(levels):.0f}%" if levels else "–"
        cells += (f'<div style="--c:{COLORS[name]}"><b>{share}</b><span>{name} risk</span>'
                  f'<small>{count} clause{"" if count == 1 else "s"}</small></div>')
    art = base64.b64encode(radar_art(levels).encode()).decode()
    # the style block goes last: a leading one would make this container absolutely positioned
    return (f'<div class="panel"><h4>Risk Distribution</h4><span class="mute">Across {contracts} contract{"" if contracts == 1 else "s"}</span>'
            f'<img class="radarbox" alt="Radar of clause risk levels" src="data:image/svg+xml;base64,{art}">'
            f'<div class="zones">{cells}</div></div>' + RADAR_CSS)
