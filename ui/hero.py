"""Overview banner artwork."""
from html import escape
from random import Random
from ui.status import statuses
import base64
import re

ICON = {  # 48x48 line icons
    "layers": "M24 6L44 16 24 26 4 16ZM6 25l18 9 18-9M6 34l18 9 18-9",
    "hands": "M3 14l9-4 8 4 8-4 9 1 8 5M3 30l6 1 11 10q3 3 6 0l11-10 8-2M12 10L9 31M37 11l2 20M20 14l-7 9q3 5 9 1l5-4 11 11M24 32l6 6M29 28l6 6",
    "scales": "M24 6v36M13 43h22M9 12h30M11 12L3 28h16ZM37 12l-8 16h16ZM3 28q8 11 16 0M29 28q8 11 16 0",
    "people": "M18 8a8 8 0 1 0 .1 0M4 42v-4q0-12 14-12t14 12v4ZM32 10a7 7 0 0 1 0 14M36 28q9 2 9 12v2h-7",
}

def _icon(name, x, y, color, size=44):
    return (f"<path transform='translate({x - size / 2} {y - size / 2}) scale({size / 48})' d='{ICON[name]}' fill='none' "
            f"stroke='{color}' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/>")

def _text(x, y, value, size=14, color="#f4f8ff", weight=600, extra=""):
    return f"<text x='{x}' y='{y}' font-size='{size}' font-weight='{weight}' fill='{color}' {extra}>{escape(value)}</text>"

# shrinks the contract animation around its own centre; 1 = original size
SHRINK = "translate(757 252) scale(.76) translate(-757 -252)"

def contract_art():
    """The holographic contract, drawn with SVG shapes."""
    out = []
    for r, ry, c in ((215, 30, "#1fb6ee"), (170, 22, "#35e6ff"), (120, 15, "#ffc83d")):
        out.append(f"<ellipse cx='757' cy='382' rx='{r}' ry='{ry}' fill='{c}' fill-opacity='.06' stroke='{c}' stroke-width='2' filter='url(#g)'/>")
    for pts, c in (("606,140 722,126 682,346 566,332", "#2b8fe0"), ("636,128 752,112 708,356 592,338", "#35c8f0"),
                   ("850,126 952,140 908,348 812,338", "#6d6bf0")):
        out.append(f"<polygon points='{pts}' fill='{c}' fill-opacity='.16' stroke='{c}' stroke-width='1.6' filter='url(#g)'/>")
    out.append("<g class='float'><g transform='matrix(.92 -.11 -.29 .98 724 112)'>"
               "<rect width='170' height='250' rx='12' fill='#0b3560' fill-opacity='.93' stroke='#8fe8ff' stroke-width='2.5' filter='url(#g)'/>")
    out.append(_text(24, 34, "CONTRACT", 18, weight=800, extra="font-style='italic'"))
    for n, y in enumerate((56, 72, 88, 148, 196, 210)):
        out.append(f"<rect x='38' y='{y}' width='{112 - (n % 3) * 18}' height='5' rx='2' fill='#7fd4ff' opacity='.75'/>"
                   f"<path d='M20 {y + 2}l4 4 7-8' fill='none' stroke='#5fffd0' stroke-width='2'/>")
    for y in (108, 166):
        out.append(f"<rect x='28' y='{y}' width='126' height='17' rx='3' fill='url(#au)' filter='url(#g)'/>")
    out.append("<path d='M70 236q10-26 18-6t16-6q6 14 14 0t30-4' fill='none' stroke='#fff' stroke-width='2'/></g></g>")
    out.append("<g transform='rotate(-7 757 252)' fill='none' filter='url(#g)'>"
               "<ellipse class='orbit' cx='757' cy='252' rx='232' ry='54' stroke='#ffc83d' stroke-width='2' stroke-dasharray='260 14'/>"
               "<ellipse cx='757' cy='262' rx='205' ry='40' stroke='#ffd97a' stroke-width='1' opacity='.6'/></g>")
    return f"<g transform='{SHRINK}'>" + "".join(out) + "</g>"

def hero_fx():
    """Contract scan and agent pulses, drawn inside the banner SVG."""
    o = ["<style>.scan{animation:scanline 4.5s ease-in-out infinite alternate}@keyframes scanline{to{translate:0 226px}}"
         "@media(prefers-reduced-motion:reduce){.fx{display:none}}</style>"
         "<defs><linearGradient id='laser' x2='0' y2='1'><stop stop-color='#35e6ff' stop-opacity='0'/><stop offset='1' stop-color='#35e6ff' stop-opacity='.6'/></linearGradient></defs><g class='fx'><g transform='translate(231 0)'>"
         f"<g transform='{SHRINK}'><g class='float'><g transform='matrix(.92 -.11 -.29 .98 724 112)'><g class='scan'>"
         "<rect x='4' width='162' height='24' fill='url(#laser)'/><path d='M2 24h166' stroke='#d8fbff' stroke-width='2.5' filter='url(#g)'/></g></g></g></g>"]
    o.append("</g><g transform='translate(343 0)'>")  # agent pulses
    for n, (x, y, r, color) in enumerate(((1109, 182, 46, "#2ee6f0"), (1291, 188, 50, "#a66bff"), (1109, 323, 52, "#f2c14e"), (1290, 323, 50, "#25e0d0"))):
        dx, dy = 1198 - x, 251 - y
        d = (dx * dx + dy * dy) ** .5
        a, b = r / d, 1 - 33 / d  # from the agent's edge to the centre's edge
        o.append(f"<circle r='4' fill='{color}' filter='url(#g)'><animateMotion dur='2.8s' begin='-{n * .7}s' repeatCount='indefinite' "
                 f"path='M{x + dx * a:.0f} {y + dy * a:.0f}L{x + dx * b:.0f} {y + dy * b:.0f}'/></circle>")
    o.append("</g><g transform='translate(231 0)'>")
    # holographic edge: glass rim plus a soft cyan and gold light circling the document
    o.append("<style>.edge-run{animation:edgerun 7s linear infinite}@keyframes edgerun{to{stroke-dashoffset:-1000}}</style>"
             f"<g transform='{SHRINK}'><g class='float'><g transform='matrix(.92 -.11 -.29 .98 724 112)' fill='none' stroke-linecap='round'>"
             "<rect x='3' y='3' width='164' height='244' rx='10' stroke='#fff' stroke-opacity='.3'/>")
    for color, delay in (("#8ff4ff", 0), ("#ffd97a", -3.5)):
        for width, alpha in ((9, .25), (3, 1)):
            o.append(f"<rect class='edge-run' width='170' height='250' rx='12' pathLength='1000' stroke='{color}' stroke-width='{width}' "
                     f"stroke-opacity='{alpha}' stroke-dasharray='140 860' style='animation-delay:{delay}s' filter='url(#g)'/>")
    o.append("</g></g></g></g>")
    return "".join(o) + "</g>"

def hero_show():
    """Banner light show: aurora, data streaming through the contract to the agents, a scan burst and a comet on the rim."""
    rnd = Random(21)
    def move(attribute, values, seconds, begin=0, extra=""):
        return f"<animate attributeName='{attribute}' values='{values}' dur='{seconds}s' begin='{begin}s' repeatCount='indefinite' {extra}/>"
    o = ["<defs><linearGradient id='aur' x2='1'><stop stop-color='#35e6ff' stop-opacity='0'/><stop offset='.4' stop-color='#35e6ff' stop-opacity='.35'/>"
         "<stop offset='.7' stop-color='#a66bff' stop-opacity='.35'/><stop offset='1' stop-color='#ffc83d' stop-opacity='0'/></linearGradient>"
         "<filter id='soft' x='-20%' y='-80%' width='140%' height='260%'><feGaussianBlur stdDeviation='14'/></filter></defs><g class='fx'>"]
    for n, (a, b) in enumerate((("M0 390C300 300 600 460 950 370S1550 300 1851 380", "M0 360C350 450 650 290 950 390S1500 440 1851 330"),
                                ("M0 90C400 170 700 40 1100 110S1600 150 1851 70", "M0 130C350 40 750 170 1100 80S1550 50 1851 120"))):
        o.append(f"<path fill='none' stroke='url(#aur)' stroke-width='26' opacity='.5' filter='url(#soft)' d='{a}'>{move('d', f'{a};{b};{a}', 11 + n * 4)}</path>")
    streams = (("M735 215C820 120 880 330 985 232", "#35e6ff"), ("M735 232C830 330 880 130 985 240", "#a66bff"),
               ("M1110 232C1250 90 1380 330 1541 251", "#35e6ff"), ("M1110 244C1260 390 1390 160 1541 251", "#ffc83d"))
    for n, (path, color) in enumerate(streams):
        o.append(f"<path d='{path}' fill='none' stroke='{color}' stroke-width='1.2' stroke-opacity='.25'/>")
        for k in range(14):  # packets with a fading tail
            begin = -(k // 3 * 1.3 + k % 3 * .07 + n * .35)
            o.append(f"<circle r='{4.5 - (k % 3) * 1.2}' fill='{color}' opacity='{1 - (k % 3) * .3}'>"
                     f"<animateMotion dur='6.5s' begin='{begin:.2f}s' repeatCount='indefinite' path='{path}'/></circle>")
    for _ in range(34):  # twinkling stars
        x, y, size = rnd.randint(30, 1820), rnd.randint(70, 425), rnd.randint(4, 10)
        o.append(f"<path transform='translate({x} {y})' d='M0 -{size}L1.4 -1.4L{size} 0L1.4 1.4L0 {size}L-1.4 1.4L-{size} 0L-1.4 -1.4Z' fill='#fff' opacity='0'>"
                 f"{move('opacity', '0;.9;0;0', rnd.choice((3, 4, 5)), -rnd.random() * 5)}</path>")
    for color, begin in (("#8ff4ff", 0), ("#ffd97a", -4.5)):  # comets racing round the frame
        for width, alpha, length in ((12, .18, 130), (5, .5, 80), (2.5, 1, 45)):
            o.append(f"<rect x='3' y='42' width='1845' height='372' rx='40' fill='none' stroke='{color}' stroke-width='{width}' stroke-opacity='{alpha}' "
                     f"stroke-linecap='round' pathLength='1000' stroke-dasharray='{length} {1000 - length}'>"
                     f"{move('stroke-dashoffset', f'{length};{length - 1000}', 45, begin * 5)}</rect>")
    return "".join(o) + "</g>"

def radar_pulse():
    """Two soft rings spreading from the contract."""
    rings = "".join(f"<circle class='ping' cx='988' cy='252' r='270' fill='none' stroke='{c}' stroke-width='2' opacity='0' style='animation-delay:-{d}s'/>"
                    for c, d in (("#35e6ff", 0), ("#a66bff", 3.5)))
    return ("<style>.ping{transform-origin:988px 252px;animation:ping 7s ease-out infinite}@keyframes ping{from{transform:scale(.2);opacity:.2}to{transform:scale(1.2);opacity:0}}"
            "@media(prefers-reduced-motion:reduce){.ping{animation:none}}</style>" + rings)

def hero_bg():
    """Radar, magnetic field and holographic lines, drawn behind the banner artwork."""
    o = ["<style>.rad{transform-origin:757px 252px;animation:rad 6s linear infinite}@keyframes rad{from{transform:scale(.15);opacity:.1}to{transform:scale(1.5);opacity:0}}"
         ".sweep{transform-origin:757px 252px;animation:turn 9s linear infinite}.mag{animation:dash 2s linear infinite}"
         ".amb{animation:amb 18s ease-in-out infinite alternate}@keyframes amb{from{translate:-70px 0;opacity:.55}to{translate:90px 12px;opacity:1}}</style>"
         "<defs><radialGradient id='ac'><stop stop-color='#22d3ee' stop-opacity='.3'/><stop offset='1' stop-color='#22d3ee' stop-opacity='0'/></radialGradient>"
         "<radialGradient id='ag'><stop stop-color='#ffc83d' stop-opacity='.22'/><stop offset='1' stop-color='#ffc83d' stop-opacity='0'/></radialGradient></defs>"
         "<defs><clipPath id='frame'><rect x='3' y='42' width='1845' height='372' rx='40'/></clipPath></defs><g clip-path='url(#frame)'>",
         "<ellipse class='amb' cx='360' cy='180' rx='430' ry='210' fill='url(#ac)'/>"
         "<ellipse class='amb' cx='930' cy='340' rx='420' ry='200' fill='url(#ag)' style='animation-delay:-9s'/>"]
    for y in range(70, 438, 14):  # holographic scan lines
        o.append(f"<path d='M3 {y}H1848' stroke='#5fdcf2' stroke-opacity='.07'/>")
    for x in range(-440, 2040, 160):  # perspective floor
        o.append(f"<path d='M757 290L{x} 440' stroke='#35e6ff' stroke-opacity='.1'/>")
    o.append("<g transform='translate(231 0)'>")
    o.append("<path d='M757 252L1057 252A300 300 0 0 0 969 40Z' fill='#35e6ff' fill-opacity='.022'/>")
    o.append("</g>")
    return "".join(o) + "</g>"

def hero_banner(past):
    """Banner drawn to the supplied reference. One SVG keeps the proportions; the two buttons sit on top."""
    now = statuses(past)
    mid = "text-anchor='middle'"
    out = ["<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 39 1851 378' font-family=\"Inter,Roboto,'Segoe UI',Arial,sans-serif\">"
           "<style>.spin{transform-origin:1199px 252px;animation:turn 30s linear infinite}@keyframes turn{to{rotate:360deg}}.flow{animation:dash 1.4s linear infinite}@keyframes dash{to{stroke-dashoffset:-20}}.orbit{animation:orbit 9s linear infinite}@keyframes orbit{to{stroke-dashoffset:-548}}.float{animation:hover 4s ease-in-out infinite alternate}@keyframes hover{to{translate:0 -7px}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
           "<defs><linearGradient id='bg' x2='1'><stop stop-color='#06182c'/><stop offset='.5' stop-color='#030d1a'/><stop offset='1' stop-color='#051a2c'/></linearGradient>"
           "<linearGradient id='w' x2='0' y2='1'><stop offset='.3' stop-color='#fff'/><stop offset='1' stop-color='#a9bbd2'/></linearGradient>"
           "<linearGradient id='au' x2='0' y2='1'><stop stop-color='#ffe27a'/><stop offset='1' stop-color='#f2a71b'/></linearGradient>"
           "<filter id='g' x='-40%' y='-40%' width='180%' height='180%'><feGaussianBlur stdDeviation='4' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
           "</defs>"
           "<rect x='3' y='42' width='1845' height='372' rx='40' fill='url(#bg)' stroke='#1fb6ee' stroke-width='1.8' filter='url(#g)'/>",
           hero_bg(), "<g transform='translate(231 0)'>" + contract_art() + "</g>"]
    out.append("<g transform='translate(343 0)'>")
    for n in range(7):  # dotted light waves on the right edge
        out.append(f"<path d='M1000 {88 + n * 5}C1070 {165 - n * 4} 1110 {60 + n * 8} 1180 {82 + n * 3}M1250 {412 - n * 3}C1330 {405 - n * 8} 1330 {340 - n * 9} 1372 {320 - n * 10}' "
                   "fill='none' stroke='#2ec4f0' stroke-width='1.4' stroke-dasharray='1 6' opacity='.45'/>")
    out.append("</g><g transform='translate(0 22)'>")
    out.append(_text(66, 98, "AI-POWERED CONTRACT INTELLIGENCE", 14, "#3fdcf4", 700, "letter-spacing='2' textLength='420'"))
    font = "x='34' y='240' font-size='142' font-weight='900' font-style='italic' textLength='700' lengthAdjust='spacingAndGlyphs'"
    letters = lambda word, start: "".join(f"<tspan class='lt' style='animation-delay:{(start + n) * .11:.2f}s'>{ch}</tspan>" for n, ch in enumerate(word))
    out.append("<defs><linearGradient id='shine' gradientUnits='userSpaceOnUse' x1='0' x2='130'><stop stop-color='#fff' stop-opacity='0'/>"
               "<stop offset='.5' stop-color='#fff' stop-opacity='.95'/><stop offset='1' stop-color='#fff' stop-opacity='0'/>"
               "<animateTransform attributeName='gradientTransform' type='translate' values='-130 0;-130 0;780 0;780 0' keyTimes='0;.25;.65;1' dur='11s' repeatCount='indefinite'/></linearGradient></defs>")
    # title: solid gold and coral, with one soft light passing over it now and then
    out.append("<g class='fx'><defs><linearGradient id='tri' x2='1' y2='0'><stop offset='.08' stop-color='#ff9f40'/><stop offset='.32' stop-color='#ffbe7d'/>"
               "<stop offset='.5' stop-color='#fff'/><stop offset='.54' stop-color='#fff'/><stop offset='.68' stop-color='#9be8b4'/><stop offset='.92' stop-color='#4cc77e'/></linearGradient></defs>"
               f"<text {font} style='filter:drop-shadow(0 4px 0 #0b3a63)'><tspan fill='url(#tri)'>ContraDuo</tspan></text>"
               f"<text {font} fill='url(#shine)' opacity='.7'>ContraDuo</text></g>")
    out.append(_text(63, 246, "From complex contracts to clear decisions.", 19, "#f0f5ff", 500, "textLength='390'"))
    out.append("</g>")
    out.append("<g transform='translate(343 0)'>")
    out.append(_text(1202, 117, "AI AGENT CONSTELLATION", 12.5, "#3fdcf4", 600, mid + " letter-spacing='2.5'"))
    for r in (64, 88):
        out.append(f"<circle class='spin' cx='1199' cy='252' r='{r}' fill='none' stroke='#3aa9d8' stroke-width='1.4' stroke-dasharray='2 7' opacity='.75'>"
                   "</circle>")
    for x, y, r, color, icon, lines, key in (
            (1109, 182, 46, "#2ee6f0", "layers", ["Hybrid RAG"], "hybrid"),
            (1291, 188, 50, "#a66bff", "hands", ["Negotiation", "Agent"], "llm"),
            (1109, 323, 52, "#f2c14e", "scales", ["Independent", "Critic"], "llm"),
            (1290, 323, 50, "#25e0d0", "people", ["Human", "Review"], "human")):
        out.append(f"<path class='flow' d='M{x} {y}L1198 251' stroke='{color}' stroke-width='1.6' stroke-dasharray='4 6' opacity='.8'>"
                   "</path>"
                   f"<circle cx='{x}' cy='{y}' r='{r}' fill='#061a2c' stroke='{color}' stroke-width='1.8' filter='url(#g)'/>"
                   f"<circle cx='{x}' cy='{y}' r='{r - 3}' fill='{color}' opacity='.1'/>")
        out.append(_icon(icon, x, y - 17, color, 32))
        out += [_text(x, y + (18 if len(lines) == 1 else 13) + 15 * n, t, 12, extra=mid) for n, t in enumerate(lines)]
        out.append(f"<circle cx='{x + r * .71:.0f}' cy='{y - r * .71:.0f}' r='5' fill='{now[key][1]}' stroke='#04101f' stroke-width='2'/>")
    out.append("<circle cx='1198' cy='251' r='33' fill='#07182a' stroke='#c79a3c' stroke-width='1.6' filter='url(#g)'/>"
               "<g transform='rotate(-35 1198 251)' fill='none' stroke='#ffc83d' stroke-width='5'>"
               "<rect x='1182' y='245' width='19' height='12' rx='6'/><rect x='1195' y='245' width='19' height='12' rx='6'/></g>")
    out.append("</g>")
    art = "".join(out)
    shine = re.search(r"<defs><linearGradient id='shine'.*?</defs>", art).group(0)
    glint = re.search(r"<g class='fx'>.*?</g>", art).group(0)
    art = art.replace(shine, "").replace(glint, "") + "<style>*{animation:none!important}</style></svg>"
    live = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 39 1851 378' font-family=\"Inter,Roboto,'Segoe UI',Arial,sans-serif\">"
            + shine + hero_show() + glint + hero_fx().replace(" filter='url(#g)'", "") + "</svg>")
    still, moving = (base64.b64encode(x.encode()).decode() for x in (art, live))
    mini = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='540 135 430 290' font-family='Arial,sans-serif'>"
            "<defs><linearGradient id='au' x2='0' y2='1'><stop stop-color='#ffe27a'/><stop offset='1' stop-color='#f2a71b'/></linearGradient>"
            "<filter id='g' x='-40%' y='-40%' width='180%' height='180%'><feGaussianBlur stdDeviation='4' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter></defs>"
            + contract_art() + "</svg>")
    phone = (f'<div class="mhero"><img alt="" src="data:image/svg+xml;base64,{base64.b64encode(mini.encode()).decode()}">'
             '<b class="tri">ContraDuo</b><p>From complex contracts to clear decisions.</p></div>')
    return (phone + f'<div class="banner" role="img" aria-label="ContraDuo: AI-powered contract intelligence" '
            f'style="background-image:url(data:image/svg+xml;base64,{still})">'
            f'<div class="live" style="background-image:url(data:image/svg+xml;base64,{moving})"></div>'
            '<div class="bnr-fx" aria-hidden="true"><i class="morph"></i><i class="morph m2"></i><i class="sheen"></i></div></div>')
