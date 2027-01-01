"""Agent timeline, globe and working animation."""
from contextlib import contextmanager
from datetime import datetime
from functools import lru_cache
from html import escape
from math import atan2
from math import cos
from math import hypot
from math import sin
from random import Random
from time import perf_counter
from ui.common import ICONS
from ui.common import STAGES
from ui.common import cards
import base64
import streamlit as st

STATE_LOOK = {"Waiting": ("#6f86a8", "…"), "Active": ("#ffffff", "●"), "Completed": ("#2dffb3", "✓"), "Failed": ("#ff5c74", "✕")}

AGENTS = (("research", "Hybrid RAG", "Hybrid RAG", "Searching the legal playbook"),
          ("negotiate", "Negotiation", "Negotiation Agent", "Drafting counter-clauses"),
          ("critic", "Critic", "Independent Critic", "Checking the proposals"),
          ("human", "Human review", "Human Review", "Applying your decisions"))

def orchestrate(status, times):
    """Redraw from real changes in the workflow status. Nothing here is timed or invented."""
    live = st.session_state.get("orch")
    if not live:
        return
    index = {a[0]: i for i, a in enumerate(AGENTS)}
    first = live["seen"] is None
    old = live["seen"] or {}
    for node, state in status.items():
        if old.get(node) == state or (first and state == "Completed"):
            continue
        name = STAGES.get(node, node)
        if state == "Running":
            live["flow"] = (index.get(live["last"]), index.get(node))
            text = f"{name} started"
        elif state == "Completed":
            live["last"] = node
            took = times.get(node, 0) - live["times"].get(node, 0)
            text = f"{name} finished" + (f" in {took:.1f}s" if took > 0 else "")
        elif state == "Failed":
            text = f"{name} failed"
        else:
            live["last"] = node
            text = f"{name} paused, waiting for your decision"
        live["log"].append(f"{live.get('now') or datetime.now():%H:%M:%S} IST  {text}")
    live["seen"], live["times"] = dict(status), dict(times)
    if not live.get("draw", True):
        return
    states, cards = {}, ""
    for node, short, title, doing in AGENTS:
        raw = status.get(node)
        state = {"Running": "Active", "Completed": "Completed", "Failed": "Failed"}.get(raw, "Waiting")
        note = {"Active": doing, "Completed": "Finished", "Failed": "Stopped with an error"}.get(
            state, "Waiting for your decision" if node == "human" and raw == "Pending" else "Not started")
        states[short] = state
        cards += (f'<div style="--s:{STATE_LOOK[state][0]}"><b>{title}</b><em>{STATE_LOOK[state][1]} {state}</em><small>{note}</small></div>')
    flow = live["flow"] if status.get(AGENTS[live["flow"][1]][0] if live["flow"][1] is not None else "") == "Running" else None
    log = "".join(f"<li>{escape(line)}</li>" for line in reversed(live["log"][-6:]))
    live["failed"] = "Failed" in status.values()
    live["globe"].markdown(globe(states, flow, perf_counter() - live["start"]), unsafe_allow_html=True)
    live["slot"].markdown(f'<div class="orch">{cards}</div><ul class="orchlog" aria-live="polite">{log}</ul>', unsafe_allow_html=True)

PATHS = {"ingest": "M2 0h14l8 8v26H2zM7 14h12M7 20h12M7 26h8", "extract": "M3 6a5 5 0 1010 0 5 5 0 10-10 0M3 28a5 5 0 1010 0 5 5 0 10-10 0M12 10l20 18M12 24L32 6",
         "research": "M18 0l18 9-18 9L0 9zM0 18l18 9 18-9M0 27l18 9 18-9", "negotiate": "M0 10l9-6 9 5 9-5 9 6-4 14-9 9-5-3-5 3-9-9zM18 9l-7 9 5 3 6-5 9 9",
         "critic": "M5 12h26v20H5zM18 12V4M15 4h6M11 20h1M24 20h1M13 26h10M0 18v8M36 18v8", "human": "M11 9a7 7 0 1014 0 7 7 0 10-14 0M4 34c1-18 27-18 28 0z",
         "finalise": "M18 0l16 9v18l-16 9-16-9V9zM2 9l16 9 16-9M18 18v18"}
SPOTS = ((88, 112), (244, 112), (400, 112), (556, 112), (478, 254), (322, 254), (166, 254))  # row 1 left to right, row 2 back

def board(status, times):
    """The pipeline as a two-row quest map, drawn from the real workflow status."""
    def text(x, y, value, size, colour="#fff", anchor="middle"):
        return f"<text x='{x}' y='{y}' font-size='{size}' font-weight='800' fill='{colour}' text-anchor='{anchor}'>{escape(value)}</text>"
    def rail(k, colour, width, extra=""):
        (px, py), (x, y) = SPOTS[k - 1], SPOTS[k]
        d = f"M{px} {py}C640 {py} 640 {y} {x} {y}" if py != y else f"M{px} {py}L{x} {y}"
        return f"<path d='{d}' fill='none' stroke='{colour}' stroke-width='{width}' stroke-linecap='round' {extra}/>"
    cleared = sum(status.get(k) == "Completed" for k in STAGES)
    body = ("<rect x='3' y='3' width='634' height='334' rx='24' fill='#050a22' stroke='url(#edge)' stroke-width='3'/>"
            + text(26, 38, "AGENT QUEST", 18, "#7ff0ff", "start") + text(614, 38, f"{cleared}/{len(STAGES)} CLEARED", 15, "#ffd45c", "end")
            + "<rect x='26' y='48' width='588' height='10' rx='5' fill='#1b2250'/>"
            + (f"<rect x='26' y='48' width='{588 * cleared / len(STAGES):.0f}' height='10' rx='5' fill='url(#edge)'/>" if cleared else ""))
    flow = "<animate attributeName='stroke-dashoffset' from='28' to='0' dur='1s' repeatCount='indefinite'/>"
    for k, key in enumerate(STAGES):  # all rails first, so they run behind the badges
        if not k:
            continue
        body += rail(k, "#2a3160", 10)
        state = status.get(key, "Pending")
        if state != "Pending":
            body += rail(k, {"Completed": "#2ef2a0", "Running": "#38e8ff", "Failed": "#ff4d79"}.get(state, "#8a93c4"), 8)
        if state == "Running":
            body += rail(k, "#fff", 4, "stroke-dasharray='2 26'").replace("/>", f">{flow}</path>")
    for k, (key, label) in enumerate(STAGES.items()):
        x, y = SPOTS[k]
        state = status.get(key, "Pending")
        colour = {"Completed": "#2ef2a0", "Running": "#38e8ff", "Failed": "#ff4d79"}.get(state, "#8a93c4")
        hexagon = f"M{x} {y - 37}l32 18.5v37L{x} {y + 37}l-32-18.5v-37z"
        if state == "Running":
            body += (f"<circle cx='{x}' cy='{y}' r='42' fill='none' stroke='{colour}' stroke-width='3'>"
                     "<animate attributeName='r' values='40;50;40' dur='1.8s' repeatCount='indefinite'/>"
                     "<animate attributeName='opacity' values='1;.2;1' dur='1.8s' repeatCount='indefinite'/></circle>")
        body += (f"<path d='{hexagon}' fill='#0d1440'/><path d='{hexagon}' fill='{colour if state != 'Pending' else '#111a48'}' fill-opacity='{.25 if state != 'Pending' else 1}' "
                 f"stroke='{colour}' stroke-width='3.5' stroke-linejoin='round' filter='url(#glow)'/><path d='{hexagon}' fill='#0d1440' fill-opacity='.55'/>"
                 f"<path transform='translate({x - 13} {y - 13}) scale(.72)' d='{PATHS[key]}' fill='none' stroke='{'#fff' if state != 'Pending' else '#8a93c4'}' "
                 "stroke-width='3.4' stroke-linecap='round' stroke-linejoin='round'/>")
        body += f"<circle cx='{x - 30}' cy='{y - 28}' r='11' fill='#050a22' stroke='{colour}' stroke-width='2'/>" + text(x - 30, y - 23.5, str(k + 1), 12)
        if state in ("Completed", "Failed"):
            mark = "M-5 0l3.5 3.5 7-7" if state == "Completed" else "M-4 -4l8 8M4 -4l-8 8"
            body += (f"<circle cx='{x + 29}' cy='{y + 24}' r='11' fill='{colour}'/><path transform='translate({x + 29} {y + 24})' d='{mark}' "
                     "fill='none' stroke='#04130c' stroke-width='3' stroke-linecap='round'/>")
        word = {"Completed": "CLEARED", "Running": "IN PLAY", "Failed": "FAILED"}.get(state, "LOCKED")
        body += text(x, y + 56, {"finalise": "Export"}.get(key, label), 15)
        body += text(x, y + 73, word + (f" · {times[key]:.1f}s" if key in times else ""), 12, colour)
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 640 340' font-family='Segoe UI,Arial,sans-serif'><defs>"
            "<linearGradient id='edge' gradientUnits='userSpaceOnUse' x1='0' x2='640'><stop stop-color='#2ef2a0'/><stop offset='.5' stop-color='#38e8ff'/><stop offset='1' stop-color='#d45bff'/></linearGradient>"
            "<filter id='glow' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='3' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
            f"</defs>{body}</svg>")

def timeline(status, times, slot=None):
    orchestrate(status, times)
    said = escape(", ".join(f"{label}: {status.get(k, 'Pending')}" for k, label in STAGES.items()))
    (slot or st).markdown(f'<img alt="{said}" style="display:block;width:100%;max-width:760px;margin:.4rem auto" src="{_data(board(status, times))}">',
                          unsafe_allow_html=True)

def live_view(label, history):
    """The working artwork and pipeline, rebuilt from the steps a background review has taken."""
    st.markdown(STAGE_CSS, unsafe_allow_html=True)
    board_slot = st.empty()  # the quest board comes first, so progress is visible without scrolling
    left, right = st.columns(2)
    live = st.session_state["orch"] = {"globe": right.empty(), "slot": st.empty(), "seen": None, "times": {}, "last": None,
                                       "flow": (None, None), "log": [], "failed": False, "start": perf_counter()}
    left.markdown(f'<div class="holo" role="status"><div style="background-image:url(data:image/svg+xml;base64,{materialize()})"></div>'
                  f'<b>{escape(label)}</b></div>', unsafe_allow_html=True)
    try:
        for status, times, when in history:
            live["now"] = when
            live["draw"] = False
            orchestrate(status, times)
        live["draw"], live["start"] = True, perf_counter()
        timeline(history[-1][0], history[-1][1], board_slot)
    finally:
        st.session_state.pop("orch", None)

def _data(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def _loop(attribute, values, seconds):
    return f"<animate attributeName='{attribute}' values='{';'.join(values)}' dur='{seconds}s' repeatCount='indefinite'/>"

def globe(states=None, flow=None, elapsed=0):
    """A turning globe whose four linked nodes are the agents."""
    frames, tilt = 48, .42
    def project(lat, lon, k):
        a = lon + 6.2832 * k / frames
        x, y, z = cos(lat) * sin(a), sin(lat), cos(lat) * cos(a)
        return 380 + 160 * x, 190 - 160 * (y * cos(tilt) - z * sin(tilt)), y * sin(tilt) + z * cos(tilt)
    def dot(lat, lon, r, color):
        path = [project(lat, lon, k) for k in range(frames + 1)]
        return (f"<circle r='{r}' fill='{color}'>{_loop('cx', [f'{p[0]:.0f}' for p in path], 30)}"
                f"{_loop('cy', [f'{p[1]:.0f}' for p in path], 30)}{_loop('opacity', ['1' if p[2] > 0 else '.15' for p in path], 30)}</circle>")
    def anim(attribute, values, seconds):  # own timing, so it does not move in step with the 30s turn
        return f"<animate attributeName='{attribute}' values='{values}' dur='{seconds}s' repeatCount='indefinite'/>"
    rnd = Random(3)
    body = "<circle cx='380' cy='190' r='178' fill='url(#halo)'/><circle cx='380' cy='190' r='160' fill='url(#sea)' stroke='#35e6ff' stroke-width='1.5'/>"
    for x, y, r, color, sec in ((352, 165, 105, "#35e6ff", 4.3), (412, 222, 85, "#a97bff", 6.7)):  # pulsing depth
        body += f"<circle cx='{x}' cy='{y}' r='{r}' fill='{color}' opacity='.14' filter='url(#soft)'>{anim('r', f'{r * .7:.0f};{r};{r * .7:.0f}', sec)}{anim('opacity', '.07;.22;.07', sec)}</circle>"
    for row in range(-5, 6):  # dotted grid
        lat = row * .27
        for col in range(int(26 * cos(lat))):
            body += dot(lat, col * 6.2832 / int(26 * cos(lat)), 1.8, "#5cc4f5")
    for _ in range(13):  # clusters that read as land
        lat, lon = rnd.uniform(-.8, .9), rnd.random() * 6.2832
        for _ in range(18):
            body += dot(lat + rnd.gauss(0, .11), lon + rnd.gauss(0, .15), 2.8, "#8ffcff")
    agents = (("Hybrid RAG", .55, 0, "#2ee6f0"), ("Negotiation", -.15, 1.6, "#b98cff"), ("Critic", .25, 3.2, "#ffd45c"), ("Human review", -.5, 4.7, "#2dffb3"))
    for turn, ry, color, sec, way in ((-18, 46, "#35e6ff", 11, 1), (24, 58, "#a97bff", 17, -1), (72, 38, "#7ff6ff", 23, 1)):
        orbit = f"M195 190a185 {ry} 0 1 0 370 0a185 {ry} 0 1 0 -370 0"
        body += (f"<g transform='rotate({turn} 380 190)'><path d='{orbit}' fill='none' stroke='{color}' stroke-opacity='.4' stroke-dasharray='120 14 3 14'>"
                 f"{anim('stroke-dashoffset', f'0;{-302 * way}', sec)}</path><circle r='3.5' fill='#fff' filter='url(#bloom)'><animateMotion dur='{sec * .6:.1f}s' "
                 f"repeatCount='indefinite' keyPoints='{'0;1' if way > 0 else '1;0'}' keyTimes='0;1' calcMode='linear' path='{orbit}'/></circle></g>")
    states, arcs = states or {}, []
    for i, (_, lat, lon, color) in enumerate(agents):  # arcs from each agent to the next
        _, lat2, lon2, _ = agents[(i + 1) % 4]
        ends = [(cos(u) * sin(v), sin(u), cos(u) * cos(v)) for u, v in ((lat, lon), (lat2, lon2))]
        paths = []
        for k in range(frames + 1):
            pts = []
            for j in range(9):
                t = j / 8
                v = [a * (1 - t) + b * t for a, b in zip(*ends)]  # shortest way over the surface
                x, y, _ = project(atan2(v[1], hypot(v[0], v[2])), atan2(v[0], v[2]), k)
                lift = 1 + .22 * sin(3.1416 * t)
                pts.append(f"{380 + (x - 380) * lift:.0f} {190 + (y - 190) * lift:.0f}")
            paths.append("M" + "L".join(pts))
        # an arc only moves while a real handoff along it is in progress
        step = 1 if flow == (i, (i + 1) % 4) else -1 if flow == ((i + 1) % 4, i) else 0
        body += (f"<path fill='none' stroke='{color}' stroke-width='1.8' stroke-opacity='{.9 if step else .3}' stroke-dasharray='7 6' d='{paths[0]}'>"
                 f"{_loop('d', paths, 30)}</path>")
        if not step:  # a small, occasional spark; a real handoff keeps its dense stream below
            body += (f"<path fill='none' stroke='{color}' stroke-width='5' stroke-linecap='round' stroke-dasharray='.1 400' d='{paths[0]}' filter='url(#bloom)'>"
                     f"{_loop('d', paths, 30)}{anim('stroke-dashoffset', '400;0', (5.3, 6.9, 8.1, 9.7)[i])}</path>")
        if step:  # round dashes read as particles, and follow the arc as the globe turns
            body += (f"<path fill='none' stroke='#fff' stroke-width='7' stroke-linecap='round' stroke-dasharray='.1 26' d='{paths[0]}'>{_loop('d', paths, 30)}"
                     f"<animate attributeName='stroke-dashoffset' from='{26 if step > 0 else 0}' to='{0 if step > 0 else 26}' dur='.7s' repeatCount='indefinite'/></path>")
    for name, lat, lon, color in agents:
        path = [project(lat, lon, k) for k in range(frames + 1)]
        seen = _loop('opacity', ['1' if p[2] > -.1 else '.2' for p in path], 30)
        state = states.get(name)
        if state:
            ring, mark = STATE_LOOK[state]
            pulse = "<animate attributeName='r' values='13;22;13' dur='1.4s' repeatCount='indefinite'/>" if state == "Active" else ""
            body += (f"<circle r='14' fill='none' stroke='{ring}' stroke-width='3'>{pulse}{_loop('cx', [f'{p[0]:.0f}' for p in path], 30)}"
                     f"{_loop('cy', [f'{p[1]:.0f}' for p in path], 30)}</circle>")
            seen = _loop('opacity', ['1' if p[2] > -.1 else '.55' for p in path], 30)
        body += (f"<circle r='17' fill='{color}' fill-opacity='.35' filter='url(#bloom)'>{_loop('cx', [f'{p[0]:.0f}' for p in path], 30)}"
                 f"{_loop('cy', [f'{p[1]:.0f}' for p in path], 30)}{anim('r', '13;20;13', 2.6 + lat)}</circle>")
        body += dot(lat, lon, 9.5, color)
        body += (f"<text font-family='sans-serif' font-size='15' font-weight='700' fill='#fff' stroke='#04101f' stroke-width='4' paint-order='stroke' text-anchor='middle'>"
                 f"{name}{' ' + STATE_LOOK[state][1] if state else ''}{_loop('x', [f'{p[0]:.0f}' for p in path], 30)}{_loop('y', [f'{p[1] - 14:.0f}' for p in path], 30)}{seen}</text>")
    # keep the rotation where it was when the picture is redrawn for a new event
    body = body.replace("dur='30s'", f"dur='30s' begin='-{elapsed % 30:.2f}s'")
    art = _data("<svg xmlns='http://www.w3.org/2000/svg' viewBox='80 0 600 380'><defs>"
                "<filter id='bloom' x='-80%' y='-80%' width='260%' height='260%'><feGaussianBlur stdDeviation='3' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
                "<filter id='soft' x='-60%' y='-60%' width='220%' height='220%'><feGaussianBlur stdDeviation='22'/></filter>"
                "<radialGradient id='halo'><stop offset='.8' stop-color='#35e6ff' stop-opacity='.35'/><stop offset='1' stop-color='#a97bff' stop-opacity='0'/></radialGradient>"
                "<radialGradient id='sea' cx='.35' cy='.3'><stop stop-color='#123f78'/><stop offset='1' stop-color='#030a18'/></radialGradient>"
                f"</defs>{body}</svg>")
    return f'<div class="globebox"><h4>{"Live AI Orchestration" if states else "AI Agent Network"}</h4><img class="globe" alt="Rotating globe linking the four agents" src="{art}"></div>'

@lru_cache(maxsize=1)
def materialize():
    """Particles fly together into a holographic contract on a light table. Drawn in code, no scripts."""
    rnd = Random(11)
    targets = [(x, y) for y in range(78, 268, 16) for x in range(236, 366 - (y % 48), 9)]
    targets += [(x, y) for x in (215, 385) for y in range(40, 292, 9)] + [(x, y) for y in (40, 292) for x in range(215, 386, 9)]
    bits = "".join(
        f"<circle class='p' cx='{x}' cy='{y}' r='{rnd.choice((1.4, 1.9, 2.5))}' fill='{rnd.choice(('#7ff6ff', '#35c8ff', '#ff6fe0'))}' "
        f"style='--x:{rnd.randint(-260, 260)}px;--y:{rnd.randint(20, 320 - y if y < 290 else 40)}px;animation-delay:{rnd.random() * .9:.2f}s'/>"
        for x, y in targets)
    sparks = "".join(f"<circle class='s' cx='{rnd.randint(120, 480)}' cy='{rnd.randint(290, 335)}' r='1.8' fill='#7ff6ff' "
                     f"style='animation-delay:-{rnd.random() * 3:.2f}s'/>" for _ in range(40))
    rows, lit = "", ""
    for y in range(78, 268, 16):
        line = f"<rect x='236' y='{y}' width='{128 - (y % 48)}' height='4' rx='2'"
        rows += line + "/>"
        # the beam goes down then up in 4.8s, so each line flashes at the moment it is crossed
        down = (y - 42) / 472
        up = 1 - down
        times = (0, down - .03, down, min(down + .1, .5), up - .03, up, up + .06, 1)
        lit += (line + " opacity='0'><animate attributeName='opacity' values='0;0;1;.15;.15;1;0;0' begin='2s' dur='4.8s' "
                f"keyTimes='{';'.join(f'{t:.3f}' for t in times)}' repeatCount='indefinite'/></rect>")
    motes = "".join(f"<circle class='m' cx='{rnd.choice((rnd.randint(130, 190), rnd.randint(410, 470)))}' cy='{rnd.randint(50, 290)}' r='{rnd.choice((1.2, 1.8, 2.4))}' "
                    f"fill='{rnd.choice(('#7ff6ff', '#a97bff'))}' style='animation-duration:{rnd.uniform(4, 8):.1f}s;animation-delay:-{rnd.random() * 8:.1f}s'/>" for _ in range(18))
    rings = "".join(f"<ellipse class='r' cx='300' cy='318' rx='{rx}' ry='{rx * .12:.0f}' fill='none' stroke='{c}' stroke-width='1.6' style='animation-duration:{d}s'/>"
                    for rx, c, d in ((105, "#7ff6ff", 2.7), (160, "#35c8ff", 3.9), (215, "#a97bff", 5.3)))
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 360'><style>"
           ".p{animation:in 1.6s cubic-bezier(.2,.8,.2,1) both}@keyframes in{from{translate:var(--x) var(--y);opacity:0}}"
           ".d{animation:show 1s 1.5s both}@keyframes show{from{opacity:0}}"
           ".s{animation:up 3s linear infinite}@keyframes up{from{opacity:.9}to{translate:0 -120px;opacity:0}}"
           ".scan{animation:scan 2.4s 2s linear infinite alternate both}@keyframes scan{to{translate:0 236px}}"
           ".m{animation:mote ease-in-out infinite alternate}@keyframes mote{from{opacity:.1}to{opacity:.85;translate:0 -26px}}"
           ".r{animation:ring ease-in-out infinite alternate}@keyframes ring{from{opacity:.15}to{opacity:.75}}.lit{fill:#fff;filter:drop-shadow(0 0 4px #35e6ff)}"
           "@media(prefers-reduced-motion:reduce){*{animation:none!important}.lit{display:none}}</style>"
           "<defs><linearGradient id='h' x2='1' y2='1'><stop stop-color='#2ee6f0' stop-opacity='.28'/><stop offset='.55' stop-color='#1d6fd0' stop-opacity='.16'/>"
           "<stop offset='1' stop-color='#ff4fd8' stop-opacity='.24'/></linearGradient>"
           "<linearGradient id='b' x1='0' y1='1' x2='0' y2='0'><stop stop-color='#35e6ff' stop-opacity='.35'/><stop offset='1' stop-color='#35e6ff' stop-opacity='0'/></linearGradient>"
           "<linearGradient id='t' x1='0' y1='0' x2='0' y2='1'><stop stop-color='#35e6ff' stop-opacity='0'/><stop offset='.5' stop-color='#35e6ff' stop-opacity='.55'/><stop offset='1' stop-color='#35e6ff' stop-opacity='0'/></linearGradient></defs>"
           "<g transform='translate(0 14)'><polygon points='185,292 415,292 365,120 235,120' fill='url(#b)'/>"
           "<polygon points='150,292 450,292 385,150 215,150' fill='url(#b)'/>"
           "<g fill='#0b6fa8' fill-opacity='.2' stroke='#4ff0ff'><polygon points='105,292 495,292 570,342 30,342' stroke-width='3'/>"
           "<polygon points='160,302 440,302 480,330 120,330' stroke-width='1.2'/></g></g>"
           f"{rings}{motes}{sparks}<g transform='translate(300 163) scale(1.2) translate(-300 -166)'>"
           "<g class='d'><rect x='215' y='40' width='170' height='252' rx='6' fill='url(#h)' stroke='#7ff6ff' stroke-width='2'/>"
           f"<text x='236' y='66' font-family='Arial' font-size='17' font-weight='700' fill='#fff'>CONTRACT</text><g fill='#bff8ff' opacity='.8'>{rows}</g></g>"
           f"<g class='lit'>{lit}</g>{bits}<g class='scan'><rect x='205' y='30' width='190' height='30' fill='url(#t)'/>"
           "<rect x='198' y='44' width='204' height='3' rx='1.5' fill='#dffcff' style='filter:drop-shadow(0 0 6px #00f6ff)'/></g></g></svg>")
    return base64.b64encode(svg.encode()).decode()

STAGE_CSS = """<style>
.stApp.stApp [data-testid="stHorizontalBlock"]:has(.holo){gap:0!important;border-radius:18px;overflow:hidden;margin:.6rem 0;
 background:radial-gradient(ellipse at 25% 55%,#2ee6f01c,transparent 55%),radial-gradient(ellipse at 75% 55%,#9d6bff20,transparent 55%),#040b18;box-shadow:inset 0 0 40px #0008,0 0 18px #2ee6f022}
.stApp.stApp.stApp [data-testid="stHorizontalBlock"]:has(.holo) :is(.holo,.globebox){border:0!important;border-radius:0;background:transparent!important;box-shadow:none!important;margin:0}
.stApp.stApp [data-testid="stHorizontalBlock"]:has(.holo) .holo{display:flex;flex-direction:column;justify-content:center;align-items:center}
.stApp.stApp [data-testid="stHorizontalBlock"]:has(.holo) .holo div{filter:drop-shadow(0 0 10px #2ee6f044)}
@media(min-width:641px){
.stApp.stApp.stApp [data-testid="stHorizontalBlock"]:has(.holo) .holo::before{background-size:18px 1px,1px 18px,0 0,0 0,18px 1px,1px 18px,0 0,0 0,auto;-webkit-mask-image:linear-gradient(90deg,#000 75%,transparent);mask-image:linear-gradient(90deg,#000 75%,transparent)}
.stApp.stApp.stApp [data-testid="stHorizontalBlock"]:has(.holo) .globebox::before{background-size:0 0,0 0,18px 1px,1px 18px,0 0,0 0,18px 1px,1px 18px,auto,auto;-webkit-mask-image:linear-gradient(90deg,transparent,#000 25%);mask-image:linear-gradient(90deg,transparent,#000 25%)}}
</style>"""

@contextmanager
def working(label):
    """Show the agent artwork while AI work runs, then clear it."""
    art = st.empty()
    with art.container():
        st.markdown(STAGE_CSS, unsafe_allow_html=True)
        left, right = st.columns(2)
        slot, ball = left.empty(), right.empty()
    live = st.session_state["orch"] = {"globe": ball, "slot": st.empty(), "seen": None, "times": {}, "last": None,
                                       "flow": (None, None), "log": [], "failed": False, "start": perf_counter()}
    slot.markdown(f'<div class="holo" role="status"><div style="background-image:url(data:image/svg+xml;base64,{materialize()})"></div>'
                  f'<b>{escape(label)}</b></div>', unsafe_allow_html=True)
    ball.markdown(globe(), unsafe_allow_html=True)
    # bring the two visuals into view; the number makes each run execute the script again
    st.html(f"<script>/*{live['start']}*/setTimeout(()=>document.querySelector('.holo')?.scrollIntoView("
            "{behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'}),150)</script>",
            unsafe_allow_javascript=True)
    try:
        yield
    finally:
        st.session_state.pop("orch", None)
        if live["failed"]:  # a failure stays visible
            slot.empty()
        else:
            live["slot"].empty()
            art.empty()
