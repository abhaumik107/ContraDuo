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



FX_CSS = """<style>
.st-key-fxlayer2{position:absolute!important;height:0!important}
.cf{position:absolute;inset:0;pointer-events:none;overflow:hidden;border-radius:inherit;z-index:2}
.cf-host{position:relative!important}
/* global: light shaft, energy streams, reactor loader */
#cf-bg{position:fixed;inset:0;pointer-events:none;z-index:999960;mix-blend-mode:screen;opacity:.35;overflow:hidden}
#cf-bg i{position:absolute;left:-40%;width:40%;height:1px;top:var(--y);background:linear-gradient(90deg,transparent,#2ee6f0,#9d6bff,transparent);animation:cfrun var(--t) linear infinite}
#cf-bg b{position:absolute;top:-20%;left:55%;width:18%;height:140%;transform:rotate(24deg);background:linear-gradient(90deg,transparent,#6fa8ff1c,transparent);animation:cfsway 14s ease-in-out infinite alternate}
@keyframes cfrun{to{translate:350vw 0}}@keyframes cfsway{to{translate:-14vw 0}}@keyframes cfspin{to{rotate:360deg}}
.stApp [data-testid="stSpinner"] i{border:3px double #2ee6f0!important;border-bottom-color:#ff4fd8!important;border-radius:50%;box-shadow:0 0 10px #2ee6f0}
.cf-mat{position:fixed;left:0;right:0;top:0;height:90px;pointer-events:none;z-index:999990;background:linear-gradient(transparent,#2ee6f055,#fff8,transparent);animation:cfmat .6s ease-in forwards}
@keyframes cfmat{to{translate:0 100vh;opacity:0}}
/* card hover: glass shimmer */
.cf-shim::before,.cf-scan::before,.cf-insight::before{content:"";position:absolute;top:0;bottom:0;left:-40%;width:30%;background:linear-gradient(100deg,transparent,#bff8ff30,#ff9df015,transparent)}
.cf-host:hover>.cf-shim::before{animation:cfsweep .9s ease-out}
@keyframes cfsweep{to{left:120%}}
/* A hero: portal, orbits, scanning beam */
.cf-hero i{position:absolute;left:74%;top:50%;width:var(--s);aspect-ratio:1;translate:-50% -50%;border-radius:50%;border:1px dashed var(--c);opacity:.35;animation:cfspin var(--t) linear infinite;transform:scaleY(.55)}
.cf-hero i:first-child{border:0;background:radial-gradient(circle,transparent 45%,#2ee6f055 60%,#9d4dff44 66%,transparent 72%);transform:none}
.cf-scan::before{width:14%;animation:cfsweep 7s linear infinite}
/* B agents: reactor ring around each icon */
[class*="st-key-agent"] [data-testid="stIconMaterial"]{--a:#2ee6f0;border-radius:50%;outline:2px dashed var(--a);outline-offset:3px;animation:cfring 3s ease-in-out infinite}
.st-key-agent1 [data-testid="stIconMaterial"]{--a:#a97bff}.st-key-agent2 [data-testid="stIconMaterial"]{--a:#ff4fd8}.st-key-agent3 [data-testid="stIconMaterial"]{--a:#e8bd63}
@keyframes cfring{50%{outline-offset:6px;box-shadow:0 0 12px var(--a)}}
[class*="st-key-agent"] button:hover{box-shadow:0 0 18px #2ee6f088!important}
/* flowing trails from hero to agents */
.cf-trail{height:2px;background:repeating-linear-gradient(90deg,transparent 0 40px,#2ee6f0 40px 70px,transparent 70px 110px);opacity:.5;animation:cfdash 3s linear infinite}
@keyframes cfdash{to{background-position:220px 0}}
/* C risk areas: radar wave on hover, linking line */
[class*="st-key-risk"]{position:relative}
[class*="st-key-risk"]::before{content:"";position:absolute;left:50%;top:50%;width:40px;height:40px;margin:-20px;border-radius:50%;border:2px solid #ff4fd8;opacity:0;pointer-events:none}
[class*="st-key-risk"]:hover::before{animation:cfwave 1.4s ease-out infinite}
@keyframes cfwave{0%{opacity:.8;scale:.5}100%{opacity:0;scale:5}}
/* D KPI charging rings */
.cf-ring{position:absolute;right:8px;top:50%;width:34px;height:34px;margin-top:-17px;border-radius:50%;pointer-events:none;background:conic-gradient(var(--c,#2ee6f0) var(--p),#ffffff14 0);-webkit-mask:radial-gradient(transparent 58%,#000 60%);mask:radial-gradient(transparent 58%,#000 60%);animation:cfcharge 1.6s ease-out forwards}
@property --p{syntax:"<percentage>";inherits:false;initial-value:0%}
@keyframes cfcharge{to{--p:100%}}
/* E radar/risk chart: energy sweep, build-in, hover glow */
.cf-sweep::before{content:"";position:absolute;left:50%;top:50%;width:70%;aspect-ratio:1;translate:-50% -50%;border-radius:50%;background:conic-gradient(transparent 75%,#2ee6f026);animation:cfspin 6s linear infinite}
.radarbox circle[stroke-width="6"]{animation:cfin 1.2s ease-out both}.radarbox circle:hover{filter:drop-shadow(0 0 6px #fff)}
@keyframes cfin{from{opacity:0}}
/* F activity chart */
.cf-flow{fill:none;stroke:#fff;stroke-width:2;stroke-dasharray:4 30;animation:cfflow 1.6s linear infinite;pointer-events:none}
@keyframes cfflow{to{stroke-dashoffset:-34}}
.st-key-activity circle{transform-box:fill-box;transform-origin:center;transition:scale .2s}.st-key-activity circle:hover{scale:2;filter:drop-shadow(0 0 5px #2ee6f0)}
.cf-laser::before{content:"";position:absolute;left:0;right:0;top:0;height:2px;background:#8ff8ff;box-shadow:0 0 14px #2ee6f0;animation:cflaser 1.8s ease-in-out 2 both;opacity:0}
@keyframes cflaser{10%,90%{opacity:.8}100%{top:100%;opacity:0}}
/* G mission control HUD, I system circuits */
.cf-hud{background:linear-gradient(90deg,#2ee6f0 18px,transparent 0) 0 0/60px 1px repeat-x,linear-gradient(90deg,#9d6bff 18px,transparent 0) 0 100%/60px 1px repeat-x,linear-gradient(#2ee6f0 18px,transparent 0) 0 0/1px 60px repeat-y,linear-gradient(#9d6bff 18px,transparent 0) 100% 0/1px 60px repeat-y;animation:cfhud 4s linear infinite;opacity:.7}
@keyframes cfhud{to{background-position:60px 0,-60px 100%,0 -60px,100% 60px}}
.cf-arc{border:1px solid transparent;border-image:linear-gradient(120deg,#2ee6f0,transparent 30% 70%,#a97bff) 1;animation:cfarc 5s steps(1) infinite}
@keyframes cfarc{0%,100%{opacity:.35}46%{opacity:.9}48%{opacity:.2}50%{opacity:.8}}
.cf-pulse{animation:cfpulse .9s ease-out}@keyframes cfpulse{30%{box-shadow:0 0 26px #2ee6f0}}
/* H daily insight */
.cf-insight::before{animation:cfsweep 9s ease-in-out infinite}
.insight .tag i{display:inline-block;animation:cfblink 2.4s ease-in-out infinite}@keyframes cfblink{50%{scale:1.35;text-shadow:0 0 10px #ffe2a1}}
@media(max-width:900px){#cf-bg,.cf-hero,.cf-trail{display:none}}
@media(prefers-reduced-motion:reduce){#cf-bg,.cf,.cf-trail,.cf-mat{display:none!important}.cf-ring{--p:100%;animation:none}.cf-flow,.insight .tag i,[class*="st-key-agent"] [data-testid="stIconMaterial"],[class*="st-key-risk"]::before{animation:none!important}}
</style>"""

FX_JS = """<script>
(() => {
  if (window.__cf) return;
  window.__cf = true;
  const el = (cls, html = "") => { const e = document.createElement("div"); e.className = cls; e.innerHTML = html; return e; };
  const add = (sel, cls, html) => document.querySelectorAll(sel).forEach(h => {
    const key = cls.split(" ").pop();
    if (h.querySelector(":scope>." + key)) return;
    h.classList.add("cf-host");
    h.appendChild(el(cls, html));
  });
  const bg = el("", [12,38,64,88].map((y,n) => `<i style="--y:${y}%;--t:${11+n*3}s"></i>`).join("") + "<b></b>");
  bg.id = "cf-bg";
  document.body.appendChild(bg);
  let tab = "", status = null;
  setInterval(() => {
    add(".banner", "cf cf-hero", [[190,"#2ee6f0",20],[240,"#a97bff",26],[300,"#ff4fd8",34]].map(([s,c,t]) => `<i style="--s:${s}px;--c:${c};--t:${t}s"></i>`).join(""));
    add(".banner", "cf cf-scan");
    add(".st-key-banner", "cf-trail");
    add(".kpi:not(.spark)", "cf-ring");
    add(".kpi,.panel,.sysbox,.insight,.st-key-activity,.st-key-recent", "cf cf-shim");
    add(".panel", "cf cf-sweep");
    add(".st-key-activity", "cf cf-laser");
    add(".st-key-recent", "cf cf-hud");
    add(".sysbox", "cf cf-arc");
    add(".insight", "cf cf-insight");
    document.querySelectorAll(".st-key-activity polyline:not(.cf-flow)").forEach(p => {
      if (p.parentNode.querySelector(".cf-flow")) return;
      const c = p.cloneNode();
      ["stroke","stroke-width","stroke-dasharray","style"].forEach(a => c.removeAttribute(a));
      c.setAttribute("class", "cf-flow");
      p.after(c);
    });
    const now = document.querySelector('[role=tab][aria-selected="true"]')?.textContent || "";
    if (tab && now !== tab) { const m = el("cf-mat"); document.body.appendChild(m); setTimeout(() => m.remove(), 1500); }
    tab = now;
    const box = document.querySelector(".sysbox"), text = box && box.textContent;
    if (box && status && text !== status) { box.classList.remove("cf-pulse"); void box.offsetWidth; box.classList.add("cf-pulse"); }
    if (text) status = text;
  }, 600);
})();
</script>"""


# Part 2: the other modules, completion burst, filter sweep and panel assembly.
FX_CSS += """<style>
/* Clause review: scanning beam, risk borders and pulse, progress flow */
.stApp .doc{position:relative;overflow:hidden}
.stApp .doc::after{content:"";position:absolute;left:0;right:0;top:0;height:2px;background:#8ff8ff;box-shadow:0 0 12px #2ee6f0;opacity:.6;pointer-events:none;animation:cflaser 4s linear infinite}
[class*="st-key-cl_"] [data-testid="stExpander"]{border-left:3px solid var(--r,#2ef2a0)!important}
[class*="st-key-cl_High"]{--r:#ff4d6d}[class*="st-key-cl_Medium"]{--r:#ff8a1f}
[class*="st-key-cl_High"] summary{animation:cfrisk 3s ease-in-out infinite}
@keyframes cfrisk{50%{box-shadow:inset 0 0 18px #ff4d6d55}}
.journey .bar i{background-image:linear-gradient(90deg,transparent,#fff9,transparent)!important;background-size:80px 100%!important;animation:cfdash 2s linear infinite}
.cf-bit{position:fixed;width:6px;height:6px;border-radius:50%;pointer-events:none;z-index:999995;animation:cfbit 1.1s ease-out forwards}
@keyframes cfbit{to{translate:var(--x) var(--y);scale:0;opacity:0}}
/* connection line between system indicators */
.cf-arc::after{content:"";position:absolute;left:6px;top:12%;bottom:12%;width:2px;background:linear-gradient(#2ee6f0,#a97bff,#2ee6f0) 0 0/2px 60px;animation:cfwire 3s linear infinite}
@keyframes cfwire{to{background-position:0 60px}}
@media(prefers-reduced-motion:reduce){.stApp .doc::after,.cf-bit{display:none}[class*="st-key-cl_"] summary,.journey .bar i,.cf-arc::after{animation:none!important}}
</style>"""
# join the two style blocks: text after </style> on the same line shows up on the page
FX_CSS = FX_CSS.replace("</style><style>", "\n")

# Constellation, Money map, Performance and Hybrid RAG are drawn in iframes, so their styles go inside each one
FRAME_CSS = """
.p{animation:hud .6s ease-out both;transition:box-shadow .2s,translate .2s}
.p:hover{translate:0 -3px;box-shadow:0 0 18px #2ee6f055}
@keyframes hud{from{opacity:0;clip-path:inset(48% 0 48% 0)}to{opacity:1;clip-path:inset(-20px)}}
.f,.edge:not(.topic){stroke-dasharray:10 8;animation:run 1.4s linear infinite}.f.spin{animation:run 3s linear infinite}
@keyframes run{to{stroke-dashoffset:-36}}
g.n:hover,.node:hover{filter:drop-shadow(0 0 10px #8ff8ff)}
g.e:not(.dim):hover{filter:drop-shadow(0 0 6px #fff)}
.kp .ic{position:relative}.kp .ic::after{content:"";position:absolute;inset:-5px;border-radius:50%;border:2px solid transparent;border-top-color:#2ee6f0;border-bottom-color:#a97bff;animation:spin2 4s linear infinite}
@keyframes spin2{to{rotate:360deg}}
.col,.bar i{animation:grow 1s ease-out both}@keyframes grow{from{scale:1 0}}.bar i{animation-name:growx;transform-origin:left}@keyframes growx{from{scale:0 1}}
svg polyline{stroke-dasharray:1600;animation:draw 1.8s ease-out both}@keyframes draw{from{stroke-dashoffset:1600}}
svg circle:hover{filter:drop-shadow(0 0 8px #fff)}
.hero{position:relative;overflow:hidden}
.hero::after,body.sweep::after{content:"";position:absolute;top:0;bottom:0;left:-30%;width:22%;pointer-events:none;background:linear-gradient(100deg,transparent,#8ff8ff22,transparent);animation:sw 6s linear infinite}
body.sweep::after{position:fixed;animation:sw .6s ease-out}@keyframes sw{to{left:120%}}
.think{position:fixed;right:14px;top:10px;width:26px;height:26px;border-radius:50%;pointer-events:none;border:3px double #2ee6f0;border-bottom-color:#ff4fd8;animation:spin2 1.4s linear infinite}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.think{display:none}}
"""

FX_JS += """<script>
(() => {
  if (window.__cf2 || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  window.__cf2 = true;
  const css = __CSS__;
  const sweep = d => { d.body.classList.remove("sweep"); void d.body.offsetWidth; d.body.classList.add("sweep"); };
  const burst = (x, y) => {
    for (let i = 0, n = innerWidth < 900 ? 14 : 32; i < n; i++) {
      const b = document.createElement("i"), a = 6.283 * i / n, r = 60 + Math.random() * 90;
      b.className = "cf-bit";
      b.style.cssText = `left:${x}px;top:${y}px;background:${["#2ee6f0","#a97bff","#ff4fd8","#ffd57a"][i % 4]};--x:${Math.cos(a) * r}px;--y:${Math.sin(a) * r}px`;
      document.body.appendChild(b);
      setTimeout(() => b.remove(), 1200);
    }
  };
  let burstAt = 0, picks = null;
  setInterval(() => {
    document.querySelectorAll("iframe").forEach(f => {
      try {
        const d = f.contentDocument;
        if (!d || !d.body || d.getElementById("cf2")) return;
        const s = d.createElement("style");
        s.id = "cf2"; s.textContent = css; d.head.appendChild(s);
        d.addEventListener("click", e => { if (e.target.closest("[data-f],[data-v],[data-k]")) sweep(d); });
        if (/retriev/i.test(d.body.textContent) && d.querySelector("animateMotion")) {
          const t = d.createElement("div"); t.className = "think"; d.body.appendChild(t);
        }
      } catch (e) {}
    });
    const done = document.querySelector(".console.done") || [...document.querySelectorAll('[data-testid="stToast"]')].find(t => t.textContent.includes("Approved."));
    if (done && Date.now() - burstAt > 60000) {
      const r = done.getBoundingClientRect();
      if (r.width) { burst(r.left + r.width / 2, r.top + Math.min(r.height / 2, 120)); burstAt = Date.now(); }
    }
    // filter change in the main page: one light sweep, not full screen
    const now = [...document.querySelectorAll('[data-testid="stSelectbox"]')].map(s => s.textContent).join("|");
    if (picks !== null && now !== picks && now.split("|").length === picks.split("|").length) {
      const m = document.createElement("div"); m.className = "cf-mat"; document.body.appendChild(m); setTimeout(() => m.remove(), 700);
    }
    picks = now;
  }, 700);
})();
</script>""".replace("__CSS__", repr(FRAME_CSS))


# Cinematic Overview entrance: once per browser tab, click to skip.
# Drawn on a canvas and timed by the clock, so WOW_JS's slow-motion setting does not stretch it.
FX_JS += """<script>
(() => {
  if (window.__cfIntro || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  window.__cfIntro = true;
  try { if (sessionStorage.getItem("cfIntro")) return; } catch (e) {}
  let tries = 0;
  const wait = setInterval(() => {
    if (++tries > 40) return clearInterval(wait);
    if (!document.querySelector(".banner")) return;
    clearInterval(wait);
    try { sessionStorage.setItem("cfIntro", "1"); } catch (e) {}
    play();
  }, 150);
  function play() {
    const c = document.createElement("canvas"), W = c.width = innerWidth, H = c.height = innerHeight, g = c.getContext("2d");
    c.style.cssText = "position:fixed;inset:0;z-index:1000000;cursor:pointer;transition:opacity .4s";
    document.body.appendChild(c);
    // sample the logo's pixels so particles can gather into it
    const size = Math.min(W / 7, 110), o = document.createElement("canvas"), og = o.getContext("2d");
    o.width = W; o.height = H;
    og.font = `800 ${size}px system-ui`; og.textAlign = "center"; og.textBaseline = "middle"; og.fillText("ContraDuo", W / 2, H * .3);
    const px = og.getImageData(0, 0, W, H).data, dots = [], step = W < 700 ? 5 : 4;
    for (let y = 0; y < H; y += step) for (let x = 0; x < W; x += step)
      if (px[(y * W + x) * 4 + 3] > 128) dots.push({x, y, sx: Math.random() * W, sy: Math.random() * H});
    const t0 = performance.now(), cx = W / 2, cy = H * .62;
    let ended = false;
    const clamp = v => Math.max(0, Math.min(1, v));
    const ring = (r, a, colour, squash = 1, w = 2) => { g.globalAlpha = a; g.strokeStyle = colour; g.lineWidth = w; g.beginPath(); g.ellipse(cx, cy, r, r * squash, 0, 0, 7); g.stroke(); };
    const end = () => {
      if (ended) return;
      ended = true;
      c.style.opacity = 0; c.style.pointerEvents = "none";
      setTimeout(() => c.remove(), 450);
      assemble();
    };
    c.onclick = end;
    setTimeout(end, 2500);
    (function frame(now) {
      const t = (now - t0) / 1000;
      g.globalAlpha = 1; g.fillStyle = "#02040d"; g.fillRect(0, 0, W, H);
      // golden particles form the logo
      const k = 1 - Math.pow(1 - clamp((t - .15) / 1.1), 3);
      g.globalAlpha = clamp(t / .3); g.fillStyle = "#ffd57a";
      dots.forEach(d => g.fillRect(d.sx + (d.x - d.sx) * k, d.sy + (d.y - d.sy) * k, 2.5, 2.5));
      // intelligence core ignites
      const core = clamp((t - .9) / .5);
      if (core) {
        const r = 70 * core, glow = g.createRadialGradient(cx, cy, 0, cx, cy, r * 1.8);
        glow.addColorStop(0, "#fff"); glow.addColorStop(.25, "#2ee6f0"); glow.addColorStop(.6, "#7a4dff66"); glow.addColorStop(1, "transparent");
        g.globalAlpha = core; g.fillStyle = glow; g.beginPath(); g.arc(cx, cy, r * 1.8, 0, 7); g.fill();
        [0, 1, 2].forEach(i => { g.save(); g.translate(cx, cy); g.rotate(t * (i % 2 ? -1.6 : 1.6) + i); g.translate(-cx, -cy); ring(r * (1.3 + i * .35), core * .8, ["#2ee6f0", "#a97bff", "#ff4fd8"][i], .35); g.restore(); });
      }
      // energy waves
      [0, .22, .44].forEach(d => { const w = clamp((t - 1.4 - d) / .9); if (w && w < 1) ring(w * Math.max(W, H), 1 - w, "#2ee6f0", 1, 3); });
      if (!ended || c.isConnected) requestAnimationFrame(frame);
    })(t0);
  }
  // panels materialise one by one, the risk chart turns into place, then "SYSTEM ONLINE"
  function assemble() {
    const slow = .45;  // matches SLOW in theme.py
    document.querySelectorAll('.banner,[class*="st-key-agent"],[class*="st-key-risk"],.kpi,.panel,.st-key-activity,.insight,.st-key-recent,.sysbox').forEach((el, i) =>
      el.animate([{opacity: 0, translate: "0 24px", filter: "brightness(2.5)"}, {opacity: 1, translate: "0 0", filter: "none"}],
                 {duration: 450 * slow, delay: Math.min(i, 14) * 70 * slow, fill: "backwards"}));
    document.querySelector(".radarbox")?.animate([{rotate: "-180deg", scale: .6}, {rotate: "0deg", scale: 1}], {duration: 1100 * slow, delay: 400 * slow, fill: "backwards", easing: "ease-out"});
    setTimeout(() => {
      const s = document.createElement("div");
      s.textContent = "● SYSTEM ONLINE";
      s.style.cssText = "position:fixed;right:18px;bottom:18px;z-index:999999;pointer-events:none;padding:6px 14px;border:1px solid #2ef2a0;border-radius:99px;background:#04101fdd;color:#2ef2a0;font:700 12px system-ui;letter-spacing:.12em;box-shadow:0 0 14px #2ef2a066";
      document.body.appendChild(s);
      setTimeout(() => s.remove(), 2200);
    }, 1200);
  }
})();
</script>"""
