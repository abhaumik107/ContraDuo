"""Background and page effects — Aquatic, Quantum & Surreal Edition."""
import base64
from math import cos, dist, sin
from random import Random
from ui.agents import _data, _loop

TICKS = (
    "Contract Intelligence", "Risk Detection", "Clause Analysis", "Smart Negotiation",
    "Hybrid RAG", "Legal Insights", "Risk Scoring", "Compliance Check",
    "Document Review", "AI Agents", "Human-in-the-Loop", "Money Map",
    "Safe Share", "Visual Redline",
)


def backdrop():
    """Effect 1 (Aquatic Quantum Backdrop): meteors, undulating depth wave grid,
    liquid chrome blobs, connected network, and floating bioluminescent motes."""
    dots = "".join(
        f'<i style="--x:{(n * 37 + 5) % 100}%;--t:{14 + n % 5 * 3}s;--d:-{n * 2.3:.1f}s;'
        f'--c:{("#2ee6f0", "#a97bff", "#ff4fd8", "#2ef2a0")[n % 4]}"></i>'
        for n in range(18)
    )
    trails = "".join(
        f'<b style="--y:{y}%;--t:{t}s;--d:-{d}s;--c:{c}"></b>'
        for y, t, d, c in (
            (14, 11, 2, "#2ee6f0"),
            (52, 15, 8, "#a97bff"),
            (83, 13, 5, "#e8bd63"),
        )
    )
    # Shooting diagonal plasma comets
    comets = "".join(
        f'<em class="comet" style="--cx:{cx}%;--cy:{cy}%;--ct:{ct}s;--cd:-{cd}s;--cc:{cc}"></em>'
        for cx, cy, ct, cd, cc in (
            (12, 8, 7.5, 1.0, "#2ee6f0"),
            (55, 4, 9.2, 4.3, "#ff4fd8"),
            (80, 22, 8.4, 2.7, "#a97bff"),
            (30, 35, 10.5, 6.1, "#ffc83d"),
        )
    )
    # Undulating horizon wave grid at the bottom
    grid = (
        '<div class="q-grid" aria-hidden="true">'
        '<i></i><i></i><i></i><i></i>'
        '</div>'
    )
    net = f'<u style="background-image:url(data:image/svg+xml;base64,{network()})"></u>'
    fx_css = (
        "<style>"
        ".fx .comet{position:fixed;left:var(--cx);top:var(--cy);width:140px;height:2.5px;"
        "background:linear-gradient(90deg,transparent,var(--cc),#fff);border-radius:99px;"
        "box-shadow:0 0 10px var(--cc),0 0 22px var(--cc);"
        "transform:rotate(32deg) translateX(-180px);opacity:0;pointer-events:none;"
        "animation:fxComet var(--ct) linear var(--cd) infinite}"
        "@keyframes fxComet{0%{transform:rotate(32deg) translateX(-180px);opacity:0}"
        "8%{opacity:1}32%{transform:rotate(32deg) translateX(680px);opacity:0}100%{opacity:0}}"
        ".fx .q-grid{position:fixed;left:-30%;right:-30%;bottom:-6%;height:34vh;pointer-events:none;"
        "background:linear-gradient(rgba(46,230,240,.22) 1.5px,transparent 1.5px) 0 0/100% 38px,"
        "linear-gradient(90deg,rgba(169,123,255,.20) 1.5px,transparent 1.5px) 0 0/64px 100%;"
        "transform-origin:bottom;transform:perspective(280px) rotateX(60deg);"
        "-webkit-mask:linear-gradient(transparent,#000 72%);mask:linear-gradient(transparent,#000 72%);"
        "animation:fxGrid 3.2s linear infinite;opacity:.62}"
        "@keyframes fxGrid{to{background-position:0 38px,0 0}}"
        "@media(prefers-reduced-motion:reduce){.fx .comet,.fx .q-grid{animation:none!important;opacity:.2}}"
        "</style>"
    )
    return (
        f'{fx_css}<div class="fx" aria-hidden="true">'
        f'{net}<img class="chrome" alt="" src="{liquid_chrome()}">'
        f'{dots}{trails}{comets}{grid}</div>'
    )


def ticker():
    """Effect 2 (Bioluminescent Glitch Ticker): infinite marquee with a rare
    cyan/magenta chromatic flicker."""
    run = "".join(f"<span>{t}</span>" for t in TICKS)
    glitch_css = (
        "<style>"
        ".ticker .run span{animation:fxGlitch 9s infinite}"
        ".ticker .run span:nth-child(even){animation-delay:-4.5s}"
        "@keyframes fxGlitch{"
        "0%,92%,100%{text-shadow:none;transform:none}"
        "93%{text-shadow:-2px 0 #2ee6f0,2px 0 #ff4fd8;transform:translateX(1px)}"
        "94%{text-shadow:2px 0 #2ee6f0,-2px 0 #ff4fd8;transform:translateX(-1px)}"
        "95%{text-shadow:none;transform:none}}"
        "@media(prefers-reduced-motion:reduce){.ticker .run span{animation:none!important}}"
        "</style>"
    )
    return (
        f'{glitch_css}<div class="ticker"><div class="view"><div class="run">{run}'
        f'<div style="display:contents" aria-hidden="true">{run}</div></div></div></div>'
    )


def network():
    """Connected dots and light streaks as one still picture; CSS drifts the whole layer."""
    rnd = Random(7)
    pts = [(rnd.randrange(1600), rnd.randrange(900)) for _ in range(75)]
    lines = "".join(
        f"M{a[0]} {a[1]}L{b[0]} {b[1]}"
        for i, a in enumerate(pts)
        for b in pts[i + 1:]
        if dist(a, b) < 190
    )
    dots = "".join(
        f"<circle cx='{x}' cy='{y}' r='{2.4 if n % 4 else 3.4}' fill='{('#2ee6f0', '#a97bff')[n % 2]}'/>"
        for n, (x, y) in enumerate(pts)
    )
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 900' preserveAspectRatio='xMidYMid slice'>"
        "<linearGradient id='t'><stop stop-color='#2ee6f0' stop-opacity='0'/>"
        "<stop offset='1' stop-color='#2ee6f0'/></linearGradient>"
        f"<path d='{lines}' stroke='#5fb8f2' stroke-opacity='.28' fill='none'/>"
        f"<g opacity='.7'>{dots}</g>"
        "<g stroke='url(#t)' stroke-width='1.5' opacity='.35'>"
        "<path d='M90 210l260 -.5M1080 130l220 -.5M620 790l300 -.5'/></g></svg>"
    )
    return base64.b64encode(svg.encode()).decode()


def liquid_chrome():
    """Slow metallic blobs for the background."""
    def blob(cx, cy, r, seed):
        rnd = Random(seed)

        def shape():
            pts = [
                (cx + cos(k * 0.785) * r * f, cy + sin(k * 0.785) * r * f)
                for k, f in enumerate(rnd.uniform(0.65, 1.35) for _ in range(8))
            ]
            mids = [
                ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for a, b in zip(pts, pts[1:] + pts[:1])
            ]
            return (
                f"M{mids[-1][0]:.0f} {mids[-1][1]:.0f}"
                + "".join(
                    f"Q{q[0]:.0f} {q[1]:.0f} {m[0]:.0f} {m[1]:.0f}"
                    for q, m in zip(pts, mids)
                )
                + "Z"
            )

        frames = [shape() for _ in range(3)]
        frames.append(frames[0])
        return (
            f"<path fill='url(#m)' stroke='#fff' stroke-opacity='.5' stroke-width='2' d='{frames[0]}'>"
            f"{_loop('d', frames, 16 + seed * 3)}</path>"
        )

    stops = (
        "#0b1220", "#e8f1ff", "#4b5d7a", "#0d1628",
        "#9fe8ff", "#2a3550", "#fff", "#566a8c", "#10182a",
    )
    grad = "".join(f"<stop offset='{i / 8}' stop-color='{c}'/>" for i, c in enumerate(stops))
    return _data(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 800' preserveAspectRatio='xMidYMid slice'>"
        f"<linearGradient id='m' x1='0' y1='0' x2='.8' y2='1'>{grad}</linearGradient>"
        f"{blob(1040, 170, 190, 1)}{blob(150, 620, 220, 2)}{blob(640, 700, 120, 3)}</svg>"
    )


def dissolve(turn):
    """Effect 3 (Alternating Glass Shatter / Hyperdrive Warp Jump):
    Even turns shatter into shards; odd turns fire radial warp streaks from the center."""
    rnd = Random(turn)
    if turn % 2 == 1:
        # Hyperdrive warp streaks bursting from center
        streaks = "".join(
            f'<i class="ws" style="--ang:{rnd.uniform(0, 360):.1f}deg;'
            f'--len:{rnd.randint(90, 240)}px;--wd:{rnd.uniform(0, 0.14):.2f}s;'
            f'--wc:{("#2ee6f0", "#ff4fd8", "#a97bff", "#ffc83d")[n % 4]}"></i>'
            for n in range(44)
        )
        warp_css = (
            "<style>"
            ".warp{position:fixed;inset:0;pointer-events:none;z-index:9999;overflow:hidden}"
            ".warp .ws{position:absolute;left:50%;top:50%;width:var(--len);height:2.5px;"
            "background:linear-gradient(90deg,transparent,var(--wc),#fff);"
            "transform-origin:0 50%;opacity:0;border-radius:99px;"
            "animation:fxWarp .65s cubic-bezier(.16,1,.3,1) var(--wd) forwards}"
            "@keyframes fxWarp{"
            "0%{transform:rotate(var(--ang)) translateX(20px) scaleX(.2);opacity:0}"
            "25%{opacity:1}"
            "100%{transform:rotate(var(--ang)) translateX(55vw) scaleX(1.8);opacity:0}}"
            "@media(prefers-reduced-motion:reduce){.warp{display:none}}"
            "</style>"
        )
        return f'{warp_css}<div class="warp" aria-hidden="true">{streaks}</div>'

    # Classic glass-pane shatter
    bits = ""
    for n in range(90):
        x, y = rnd.uniform(5, 95), rnd.uniform(5, 95)
        shape = "polygon(" + ",".join(f"{rnd.randint(0, 100)}% {rnd.randint(0, 100)}%" for _ in range(3)) + ")"
        bits += (
            f'<s class="{"" if n < 45 else "dot"}" style="--x:{x:.0f}%;--y:{y:.0f}%;'
            f'--w:{rnd.randint(30, 110)}px;--shape:{shape};'
            f'--dx:{(x - 50) * rnd.uniform(2, 6):.0f}px;--dy:{(y - 50) * rnd.uniform(2, 6) + 60:.0f}px;'
            f'--r:{rnd.randint(-260, 260)}deg;--d:{rnd.random() * 0.15:.2f}s"></s>'
        )
    tag = "div" if (turn // 2) % 2 else "section"
    return f'<{tag} class="shatter" aria-hidden="true">{bits}</{tag}>'


def portal():
    """Effect 4 (Quantum Gyroscope Portal): 3D tilted orbital rings, pulsing sonar ring,
    and inward bioluminescent vortex particles above the upload box."""
    def turn(seconds, back=False):
        a, b = (360, 0) if back else (0, 360)
        return (
            f"<animateTransform attributeName='transform' type='rotate' from='{a} 360 130' "
            f"to='{b} 360 130' dur='{seconds}s' repeatCount='indefinite'/>"
        )

    body = "<circle cx='360' cy='130' r='125' fill='url(#c)'/>"

    # 3D tilted quantum gyroscope orbits
    for rx, ry, tilt, color, dur in (
        (175, 48, -22, "#2ee6f0", 9),
        (175, 48, 22, "#ff4fd8", 11),
        (155, 62, 62, "#a97bff", 13),
    ):
        orbit_path = f"M{360 - rx} 130a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0"
        body += (
            f"<g transform='rotate({tilt} 360 130)'>"
            f"<ellipse cx='360' cy='130' rx='{rx}' ry='{ry}' fill='none' stroke='{color}' "
            f"stroke-opacity='.42' stroke-width='2' stroke-dasharray='14 8'/>"
            f"<circle r='4.5' fill='#fff' filter='url(#g)'>"
            f"<animateMotion dur='{dur}s' repeatCount='indefinite' path='{orbit_path}'/></circle></g>"
        )

    # Expanding sonar shockwave ring
    body += (
        "<circle cx='360' cy='130' r='56' fill='none' stroke='#2ee6f0' stroke-width='2' opacity='0'>"
        "<animate attributeName='r' values='56;148' dur='3.2s' repeatCount='indefinite'/>"
        "<animate attributeName='opacity' values='.7;0' dur='3.2s' repeatCount='indefinite'/></circle>"
    )

    # Counter-rotating inner rings
    for n, (r, color, dash) in enumerate((
        (118, "#35e6ff", "160 50 20 50"),
        (102, "#a97bff", "4 12"),
        (88, "#ffd45c", "90 186"),
        (72, "#35e6ff", "40 20"),
        (56, "#ff4fd8", "110 66"),
    )):
        body += (
            f"<g>{turn(6 + n * 2, n % 2)}"
            f"<circle cx='360' cy='130' r='{r}' fill='none' stroke='{color}' "
            f"stroke-width='{6 - n}' stroke-dasharray='{dash}' stroke-linecap='round' filter='url(#g)'/></g>"
        )

    # Inward-pulled vortex particles
    rnd = Random(5)
    for _ in range(52):
        angle, delay = rnd.random() * 6.2832, rnd.random() * 3
        x, y = 360 + 235 * cos(angle), 130 + 130 * sin(angle)
        body += (
            f"<circle r='{rnd.choice((1.5, 2.2, 3))}' "
            f"fill='{rnd.choice(('#bffcff', '#35e6ff', '#c9a6ff', '#ff4fd8'))}' opacity='0'>"
            f"<animate attributeName='cx' from='{x:.0f}' to='360' dur='3s' begin='-{delay:.1f}s' repeatCount='indefinite'/>"
            f"<animate attributeName='cy' from='{y:.0f}' to='130' dur='3s' begin='-{delay:.1f}s' repeatCount='indefinite'/>"
            f"<animate attributeName='opacity' values='0;1;1;0' dur='3s' begin='-{delay:.1f}s' repeatCount='indefinite'/></circle>"
        )

    # Core document icon
    body += (
        "<g fill='none' stroke='#fff' stroke-width='3' stroke-linejoin='round'>"
        "<path d='M346 108h20l10 10v34h-30z'/>"
        "<path d='M366 108v10h10M353 130h16M353 139h16'/></g>"
    )
    art = _data(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 720 260'><defs>"
        "<radialGradient id='c'><stop stop-color='#35e6ff' stop-opacity='.55'/>"
        "<stop offset='.45' stop-color='#4b2bd0' stop-opacity='.35'/>"
        "<stop offset='1' stop-color='#4b2bd0' stop-opacity='0'/></radialGradient>"
        "<filter id='g' x='-30%' y='-30%' width='160%' height='160%'>"
        "<feGaussianBlur stdDeviation='4' result='b'/>"
        "<feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
        f"</defs>{body}</svg>"
    )
    return f'<img class="portal" alt="Energy portal for your contract" src="{art}">'
