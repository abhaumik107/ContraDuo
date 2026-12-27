"""Background and page effects."""
from math import cos
from math import dist
from math import sin
from random import Random
from ui.agents import _data
from ui.agents import _loop
import base64

TICKS = ("Contract Intelligence", "Risk Detection", "Clause Analysis", "Smart Negotiation", "Hybrid RAG", "Legal Insights",
         "Risk Scoring", "Compliance Check", "Document Review", "AI Agents", "Human-in-the-Loop", "Money Map",
         "Safe Share", "Visual Redline")

def backdrop():
    """Decoration only: fixed behind the content, never catches clicks."""
    dots = "".join(f'<i style="--x:{(n * 37 + 5) % 100}%;--t:{14 + n % 5 * 3}s;--d:-{n * 2.3:.1f}s;--c:{("#2ee6f0", "#a97bff")[n % 2]}"></i>'
                   for n in range(14))
    trails = "".join(f'<b style="--y:{y}%;--t:{t}s;--d:-{d}s;--c:{c}"></b>'
                     for y, t, d, c in ((14, 11, 2, "#2ee6f0"), (52, 15, 8, "#a97bff"), (83, 13, 5, "#e8bd63")))
    net = f'<u style="background-image:url(data:image/svg+xml;base64,{network()})"></u>'
    return f'<div class="fx" aria-hidden="true">{net}<img class="chrome" alt="" src="{liquid_chrome()}">{dots}{trails}</div>'

def ticker():
    run = "".join(f"<span>{t}</span>" for t in TICKS)
    return (f'<div class="ticker"><div class="view"><div class="run">{run}'
            f'<div style="display:contents" aria-hidden="true">{run}</div></div></div></div>')

def network():
    """Connected dots and light streaks as one still picture; CSS drifts the whole layer."""
    rnd = Random(7)
    pts = [(rnd.randrange(1600), rnd.randrange(900)) for _ in range(75)]
    lines = "".join(f"M{a[0]} {a[1]}L{b[0]} {b[1]}" for i, a in enumerate(pts) for b in pts[i + 1:] if dist(a, b) < 190)
    dots = "".join(f"<circle cx='{x}' cy='{y}' r='{2.4 if n % 4 else 3.4}' fill='{('#2ee6f0', '#a97bff')[n % 2]}'/>" for n, (x, y) in enumerate(pts))
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 900' preserveAspectRatio='xMidYMid slice'>"
           "<linearGradient id='t'><stop stop-color='#2ee6f0' stop-opacity='0'/><stop offset='1' stop-color='#2ee6f0'/></linearGradient>"
           f"<path d='{lines}' stroke='#5fb8f2' stroke-opacity='.28' fill='none'/><g opacity='.7'>{dots}</g>"
           "<g stroke='url(#t)' stroke-width='1.5' opacity='.35'><path d='M90 210l260 -.5M1080 130l220 -.5M620 790l300 -.5'/></g></svg>")
    return base64.b64encode(svg.encode()).decode()

def liquid_chrome():
    """Slow metallic blobs for the background."""
    def blob(cx, cy, r, seed):
        rnd = Random(seed)
        def shape():
            pts = [(cx + cos(k * .785) * r * f, cy + sin(k * .785) * r * f) for k, f in enumerate(rnd.uniform(.65, 1.35) for _ in range(8))]
            mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:] + pts[:1])]
            return (f"M{mids[-1][0]:.0f} {mids[-1][1]:.0f}" +
                    "".join(f"Q{q[0]:.0f} {q[1]:.0f} {m[0]:.0f} {m[1]:.0f}" for q, m in zip(pts, mids)) + "Z")
        frames = [shape() for _ in range(3)]
        frames.append(frames[0])
        return (f"<path fill='url(#m)' stroke='#fff' stroke-opacity='.5' stroke-width='2' d='{frames[0]}'>{_loop('d', frames, 16 + seed * 3)}</path>")
    stops = ("#0b1220", "#e8f1ff", "#4b5d7a", "#0d1628", "#9fe8ff", "#2a3550", "#fff", "#566a8c", "#10182a")
    grad = "".join(f"<stop offset='{i / 8}' stop-color='{c}'/>" for i, c in enumerate(stops))
    return _data("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 800' preserveAspectRatio='xMidYMid slice'>"
                 f"<linearGradient id='m' x1='0' y1='0' x2='.8' y2='1'>{grad}</linearGradient>"
                 f"{blob(1040, 170, 190, 1)}{blob(150, 620, 220, 2)}{blob(640, 700, 120, 3)}</svg>")

def dissolve(turn):
    """A pane of glass bursts into shards and glowing particles when the tab changes."""
    rnd = Random(turn)
    bits = ""
    for n in range(90):
        x, y = rnd.uniform(5, 95), rnd.uniform(5, 95)
        shape = "polygon(" + ",".join(f"{rnd.randint(0, 100)}% {rnd.randint(0, 100)}%" for _ in range(3)) + ")"
        bits += (f'<s class="{"" if n < 45 else "dot"}" style="--x:{x:.0f}%;--y:{y:.0f}%;--w:{rnd.randint(30, 110)}px;--shape:{shape};'
                 f'--dx:{(x - 50) * rnd.uniform(2, 6):.0f}px;--dy:{(y - 50) * rnd.uniform(2, 6) + 60:.0f}px;'
                 f'--r:{rnd.randint(-260, 260)}deg;--d:{rnd.random() * .15:.2f}s"></s>')
    tag = "div" if turn % 2 else "section"  # a new element each time, so the animation replays
    return f'<{tag} class="shatter" aria-hidden="true">{bits}</{tag}>'

def portal():
    """Energy portal shown above the upload box."""
    def turn(seconds, back=False):
        a, b = (360, 0) if back else (0, 360)
        return (f"<animateTransform attributeName='transform' type='rotate' from='{a} 360 130' to='{b} 360 130' "
                f"dur='{seconds}s' repeatCount='indefinite'/>")
    body = "<circle cx='360' cy='130' r='125' fill='url(#c)'/>"
    for n, (r, color, dash) in enumerate(((118, "#35e6ff", "160 50 20 50"), (102, "#a97bff", "4 12"), (88, "#ffd45c", "90 186"),
                                          (72, "#35e6ff", "40 20"), (56, "#ff4fd8", "110 66"))):
        body += (f"<g>{turn(6 + n * 2, n % 2)}<circle cx='360' cy='130' r='{r}' fill='none' stroke='{color}' stroke-width='{6 - n}' "
                 f"stroke-dasharray='{dash}' stroke-linecap='round' filter='url(#g)'/></g>")
    rnd = Random(5)
    for _ in range(46):  # particles drawn into the centre
        angle, delay = rnd.random() * 6.2832, rnd.random() * 3
        x, y = 360 + 230 * cos(angle), 130 + 130 * sin(angle)
        body += (f"<circle r='{rnd.choice((1.5, 2.2, 3))}' fill='{rnd.choice(('#bffcff', '#35e6ff', '#c9a6ff'))}' opacity='0'>"
                 f"<animate attributeName='cx' from='{x:.0f}' to='360' dur='3s' begin='-{delay:.1f}s' repeatCount='indefinite'/>"
                 f"<animate attributeName='cy' from='{y:.0f}' to='130' dur='3s' begin='-{delay:.1f}s' repeatCount='indefinite'/>"
                 f"<animate attributeName='opacity' values='0;1;1;0' dur='3s' begin='-{delay:.1f}s' repeatCount='indefinite'/></circle>")
    body += ("<g fill='none' stroke='#fff' stroke-width='3' stroke-linejoin='round'><path d='M346 108h20l10 10v34h-30z'/>"
             "<path d='M366 108v10h10M353 130h16M353 139h16'/></g>")
    art = _data("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 720 260'><defs>"
                "<radialGradient id='c'><stop stop-color='#35e6ff' stop-opacity='.55'/><stop offset='.45' stop-color='#4b2bd0' stop-opacity='.35'/><stop offset='1' stop-color='#4b2bd0' stop-opacity='0'/></radialGradient>"
                "<filter id='g' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='4' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
                f"</defs>{body}</svg>")
    return f'<img class="portal" alt="Energy portal for your contract" src="{art}">'
