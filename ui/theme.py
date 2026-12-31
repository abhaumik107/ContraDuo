"""Dashboard stylesheets."""
import base64

EXTRA = """<style>
.step{text-align:center}.step em{display:block;font-size:1.8rem;font-style:normal}
.step.Pending em{filter:grayscale(1);opacity:.45}
.stamp{display:inline-block;margin:4px 0 10px;padding:5px 14px;border:3px double currentColor;border-radius:8px;transform:rotate(-4deg);font:800 .85rem 'Cormorant Garamond',Georgia,serif;animation:stamp .5s ease-out}
@keyframes stamp{from{transform:scale(2.2) rotate(-14deg);opacity:0}}
.guide{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-bottom:14px}
.guide details{padding:12px 16px;border-radius:14px;background:#23211ef2;border:1px solid #ffe27a66}
.guide summary{cursor:pointer;color:#f7f4ec;font-weight:600}.guide details p{margin:8px 0 0}
.guide details[open]{box-shadow:0 0 26px #ffe27a66}
@media(prefers-reduced-motion:reduce){.stamp{animation:none}}
</style>"""

DASH_CSS = """<style>
.stApp{background:radial-gradient(900px 500px at 70% 0,#0b3a5a66,transparent 65%),#040a14;color:#eaf2ff}
.block-container{max-width:1500px;padding:1rem 2rem}
header[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:linear-gradient(#071222,#040a14);border-right:1px solid #1d3654}
[data-testid="stSidebar"] button{justify-content:flex-start;background:transparent;border:1px solid transparent;color:#eaf2ff}
[data-testid="stSidebar"] button>div{justify-content:flex-start}
[data-testid="stSidebar"] button[kind="primary"]{border-color:#e8bd63;background:#e8bd6322;box-shadow:0 0 12px #e8bd6344;color:#ffe2a1}
[data-testid="stExpander"],.card,.panel,.health,.journey,.doc{background:#0a1628cc;border:1px solid #25476a;border-radius:12px}
.logo{font-size:1.6rem;font-weight:700}.logo span{color:#e8bd63}
.hero{display:grid;grid-template-columns:1.4fr 1fr auto;gap:20px;align-items:center;padding:24px 34px;margin:0;border:1px solid #2bc8e8;border-radius:22px;background:linear-gradient(115deg,#071427,#0b2a4a 60%,#071427);box-shadow:0 0 24px #2bc8e833}
.hero h1{font-size:3.2rem;font-style:italic;padding:0;margin:0}.hero h1 span{color:#e8bd63}
.hero small{color:#5fdcf2;letter-spacing:.12em}.hero p{color:#eaf2ff}
.art{position:relative;height:170px}
.art i{position:absolute;left:30%;top:10px;width:110px;height:145px;border:1px solid #5fdcf2;border-radius:8px;background:repeating-linear-gradient(#5fdcf299 0 4px,transparent 4px 18px) center/70% 65% no-repeat,#0d2b4dbb;transform:skewY(-6deg);box-shadow:0 0 18px #2bc8e866}
.art i:nth-child(1){margin-left:-36px;opacity:.4}.art i:nth-child(2){margin-left:-18px;opacity:.65}
.art b{position:absolute;inset:55px 8% 35px;border:2px solid #e8bd63;border-radius:50%;transform:rotate(-8deg)}
.hero ul{list-style:none;margin:0;padding:0}.hero li::before{content:"✓ ";color:#2ef2d0}
[class*="st-key-agent"] button,[class*="st-key-hero"] button{min-height:44px;width:100%;border-radius:12px;border:1px solid var(--c,#5fdcf2);background:color-mix(in srgb,var(--c,#5fdcf2) 14%,#081426);color:#fff;transition:transform .2s,box-shadow .2s}
[class*="st-key-agent"] button{min-height:82px}
[class*="st-key-agent"] button:hover,[class*="st-key-hero"] button:hover{transform:translateY(-3px);box-shadow:0 6px 22px color-mix(in srgb,var(--c,#5fdcf2) 45%,transparent);color:#fff}
.st-key-agent1{--c:#a97bff}.st-key-agent2{--c:#e8bd63}.st-key-agent3{--c:#2ef2d0}
.st-key-hero0{--c:#e8bd63}
.risks{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;align-items:start}
.risks details,.kpi{border:1px solid var(--c);border-radius:12px;padding:14px 16px;background:color-mix(in srgb,var(--c) 10%,#081426)}
.risks summary{cursor:pointer;font-weight:700}.risks p{margin:8px 0 0}
[role="tab"]{padding:8px 14px;border-radius:10px}[role="tab"][aria-selected="true"]{background:#2bc8e822}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:8px 0}.kpi b{display:block;font-size:1.7rem}
.panel{padding:16px;min-height:240px}.panel h4{margin:0;padding:0}
.empty{text-align:center;color:#93a9c6;padding:45px 0}.empty span{display:block;font-size:2.4rem}
.donut{width:130px;height:130px;border-radius:50%;margin:16px auto;mask:radial-gradient(transparent 44px,#000 45px)}
.bars{display:flex;gap:3px;align-items:flex-end;height:150px;margin-top:20px}.bars i{flex:1;background:linear-gradient(#5fdcf2,#1a5c8f);border-radius:4px 4px 0 0}
.mute{color:#93a9c6}.card{border-top:3px solid var(--c)}.card b{color:var(--c)}
.gauge,.ring{width:96px;height:96px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--c,var(--ringc)) calc(var(--v)*1%),#ffffff1c 0)}
.gauge b,.ring b{display:grid;place-items:center;width:74px;height:74px;border-radius:50%;background:#0a1628}
.health{display:flex;gap:20px;align-items:center;padding:18px}.journey{padding:14px}.journey .row{display:flex;justify-content:space-between}
.bar{height:8px;background:#ffffff1c;border-radius:8px}.bar i{display:block;height:100%;background:#2ef2d0;border-radius:8px}
.meter{display:flex;gap:4px;margin:6px 0}.meter i{flex:1;height:10px;background:#ffffff1c}
.doc mark{background:#ff4d6d40;color:inherit}
.st-key-hero0 button{background:linear-gradient(100deg,#e8bd63,#ffe2a1);color:#14100a}
.st-key-hero0 button:hover{color:#14100a}
[class*="st-key-agent"] button::after{content:"›";font-size:1.8rem;margin-left:auto}
@media(max-width:900px){.hero,.risks,.kpis{grid-template-columns:1fr 1fr}.art{display:none}}
@media(max-width:600px){.hero,.risks,.kpis{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){button{transition:none!important}}
</style>"""

# ---- Final layout layer: must load after styles.HOLO ----
LAYOUT = """<style>
:root{--panel:30rem;--tile:4.6rem!important}
.block-container{padding-top:1rem!important}
[data-testid="stAppDeployButton"],#MainMenu,[data-testid="stToolbarActions"]{display:none!important}
.st-key-topbar button{min-height:2.4rem!important}
.art{margin:0!important}
[data-testid="stMarkdownContainer"]:has(.panel,.kpis,.empty,.banner,.mini){margin-bottom:0!important}
.kpi,.panel,.st-key-activity,.st-key-recent{box-sizing:border-box;border:1px solid #5fdcf244!important;background:linear-gradient(160deg,#0b1d33,#061020)!important;box-shadow:0 10px 24px #0007!important;animation:none!important;border-radius:3px}
.kpi{border-left:3px solid var(--c)!important;height:calc((var(--panel) - 27px)/4)!important;min-height:0!important}
.panel,.st-key-activity,.st-key-recent{height:var(--panel)!important;min-height:0!important;padding:.9rem!important}
.st-key-recent{overflow-y:auto!important}
.panel::after,.st-key-activity::after,.st-key-recent::after{opacity:.25}
.panel .dial{float:none;width:100%;margin:.8rem 0}
.donut{width:9rem!important;height:9rem!important;margin:0 auto!important}
.legend{float:none;width:100%;margin:0;font-size:.85rem}
.st-key-activity img{max-height:17rem!important}
.st-key-recent>div:has(.st-key-quick),.st-key-quick{margin-top:auto}
.st-key-recent .st-key-quick button{min-height:2.5rem!important;border:1px solid #5fdcf244;border-radius:3px}
.st-key-recent .empty.fill{min-height:11rem}
/* quick actions: constellation colours, glow and motion */
.st-key-quick{position:relative;padding-top:.7rem}
.st-key-quick::before{content:"";position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,#2ee6f0,#a66bff,#f2c14e,#25dcc8,transparent) 0 0/200% 100%;animation:flowline 4s linear infinite}
@keyframes flowline{to{background-position:200% 0}}
[class*="st-key-quick_New"]{--q:#2ee6f0;--d:0s}[class*="st-key-quick_Ask"]{--q:#a66bff;--d:.1s}
[class*="st-key-quick_Money"]{--q:#f2c14e;--d:.2s}[class*="st-key-quick_Export"]{--q:#25dcc8;--d:.3s}
[class*="st-key-quick_"]{animation:arrive .7s var(--d) backwards}
.st-key-recent .st-key-quick [class*="st-key-quick_"] button{position:relative;overflow:hidden;border:1px solid color-mix(in srgb,var(--q) 65%,transparent);background:linear-gradient(140deg,color-mix(in srgb,var(--q) 18%,#081426),#081426);box-shadow:inset 0 0 14px color-mix(in srgb,var(--q) 18%,transparent);transition:translate .3s cubic-bezier(.2,.8,.2,1),scale .3s,box-shadow .3s}
.st-key-quick button:hover,.st-key-quick button:focus-visible{translate:0 -4px;scale:1.03;box-shadow:0 8px 22px color-mix(in srgb,var(--q) 55%,transparent),inset 0 0 18px color-mix(in srgb,var(--q) 35%,transparent)!important}
.st-key-quick button:active{scale:.97}
.st-key-quick button::after{content:"";position:absolute;top:0;bottom:0;width:35%;left:-60%;transform:skewX(-20deg);background:linear-gradient(90deg,transparent,#ffffff33,transparent);animation:shine 4.5s var(--d) ease-in-out infinite}
.st-key-quick [data-testid="stIconMaterial"]{color:var(--q);filter:drop-shadow(0 0 6px var(--q));animation:float 2.4s var(--d) ease-in-out infinite alternate}
@keyframes float{to{translate:0 -3px}}
.st-key-recent button[kind]{transition:translate .25s,background .25s}
.st-key-recent [class*="st-key-open"] button:hover{translate:5px 0;background:#2ee6f014}
.empty.fill{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.3rem;padding:0;min-height:calc(var(--panel) - 10rem)}
.empty.fill span{width:4rem;height:4rem;display:grid;place-items:center;border:1px dashed #5fdcf266;border-radius:50%;font-size:1.8rem;margin-bottom:.5rem}
.st-key-banner{position:relative;container-type:inline-size;gap:0!important}
.banner{width:100%;aspect-ratio:1851/378;background-size:100% 100%;user-select:none;-webkit-tap-highlight-color:transparent}
[data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"]>style:only-child){display:none}
.st-key-banner{max-width:calc(46vh * 1388 / 356);margin:0 auto}
.st-key-banner .st-key-cta0,.st-key-banner .st-key-cta1{position:absolute;top:70.6%;height:12.8%;z-index:2}
.st-key-banner .st-key-cta0{left:1.84%;width:12.22%!important}.st-key-banner .st-key-cta1{left:15.22%;width:11.89%!important}
.st-key-banner [class*="st-key-cta"] :is(div,button){height:100%;width:100%}
.st-key-banner [class*="st-key-cta"] button{min-height:0!important;padding:0 .4cqw;border-radius:.8cqw!important;background:#061526;border:1px solid #c9d8ee99;color:#fff;transition:translate .25s,box-shadow .25s}
.st-key-banner .st-key-cta0 button{background:linear-gradient(180deg,#ffd45c,#f2ae25);border-color:#ffe08a;color:#14100a}
.st-key-banner [class*="st-key-cta"] button p{font-size:max(11px,.75cqw)!important;font-weight:700;white-space:nowrap}
.st-key-banner [class*="st-key-cta"] button:hover{translate:0 -3px;box-shadow:0 0 20px #2ee6f077}
.st-key-topbar [data-baseweb="input"],.st-key-topbar [data-baseweb="base-input"]{border-radius:999px!important;background:#06162a!important}
.st-key-topbar [data-baseweb="input"]{border:1px solid #2b6f95!important}
.st-key-topbar button{border-radius:999px!important;min-height:2.8rem;min-width:2.8rem;border:1px solid #2b6f95;background:#06162a;color:#fff;white-space:nowrap;padding:0 .8rem}
.st-key-topbar button:hover{box-shadow:0 0 14px #2ee6f066}
.mini{border-top:1px solid #5fdcf244;padding-top:.6rem}.mini>div{display:grid;grid-template-columns:1fr 1fr;gap:.4rem;margin-top:.5rem}
.mini span{border:1px solid #5fdcf233;padding:.35rem .5rem;font-size:.75rem}.mini i{font-style:normal}.mini small{display:block}
@media(max-width:900px){.panel,.st-key-activity,.st-key-recent,.kpi{height:auto!important}.empty.fill{min-height:12rem}
.st-key-banner [class*="st-key-cta"]{position:static!important;width:100%!important;height:3rem!important;margin-top:.4rem}
.st-key-banner [class*="st-key-cta"] button p{font-size:.9rem!important}}
</style>"""

# ---- Subtle effects: hover and static grid. No sizes or spacing are changed here ----
GRID = ("<svg xmlns='http://www.w3.org/2000/svg' width='48' height='48'><path d='M48 0H0V48' fill='none' stroke='#5fdcf2' stroke-opacity='.08'/></svg>")

VISUALS = """<style>
[data-testid="stAppViewContainer"]{background-image:url("data:image/svg+xml;base64,GRIDDATA")}
[class*="st-key-agent"] button,[class*="st-key-risk"] [data-testid="stExpander"],.kpi,.panel,.st-key-activity,.st-key-recent{transition:translate .25s,box-shadow .25s,border-color .25s}
.kpi,.panel,.st-key-activity,.st-key-recent{border:1px solid transparent!important;border-radius:10px!important;background:linear-gradient(160deg,#0b1d33e0,#061020e0) padding-box,linear-gradient(130deg,#2ee6f088,#a66bff55 45%,#25476a55 65%,#f2c14e77) border-box!important}
.kpi{border-left:3px solid var(--c)!important}
/* shorter analytics row; the metric cards follow --panel */
:root{--panel:26rem}
.panel{display:flex;flex-direction:column}
.panel .dial{margin:auto 0}
.st-key-activity img{max-height:calc(var(--panel) - 8rem)!important}
/* light glassmorphism: see-through surface, soft blur, top highlight */
.kpi,.panel,.st-key-activity,.st-key-recent{background:linear-gradient(160deg,#16395c8c,#08142873) padding-box,linear-gradient(130deg,#2ee6f088,#a66bff55 45%,#25476a55 65%,#f2c14e77) border-box!important}
.kpi,.panel,.st-key-activity,.st-key-recent,[class*="st-key-agent"] button,[class*="st-key-risk"] [data-testid="stExpander"]{-webkit-backdrop-filter:blur(10px) saturate(140%);backdrop-filter:blur(10px) saturate(140%);box-shadow:inset 0 1px 0 #ffffff24,0 10px 24px #0006!important}
[class*="st-key-agent"] button{background:linear-gradient(160deg,#ffffff14,#ffffff05),color-mix(in srgb,var(--c,#5fdcf2) 14%,#08142699)}
[class*="st-key-agent"] button,[class*="st-key-agent"] button>div,[class*="st-key-agent"] button>div>span{display:flex!important;align-items:center;justify-content:flex-start!important;gap:.7rem}
[class*="st-key-agent"] button{padding:.4rem .9rem!important}
[class*="st-key-agent"] button>div{flex:1;min-width:0}
[class*="st-key-agent"] button [data-testid="stIconMaterial"]{position:static!important;transform:none!important;translate:none!important;margin:0!important;flex:none}
[class*="st-key-agent"] button [data-testid="stMarkdownContainer"]{position:static!important;transform:none!important;margin:0!important;padding:0!important;flex:1;min-width:0}
[class*="st-key-agent"] button p{text-align:left!important;margin:0!important;padding:0!important}
.st-key-recent>div:has(.sysbox),.st-key-recent div:has(>div .sysbox),.st-key-recent div:has(>.sysbox){flex:1 0 auto;display:flex;flex-direction:column}
.sysbox{flex:1;display:flex;flex-direction:column;gap:.45rem;border-top:1px solid #5fdcf233;padding-top:.6rem}
.sysbox h4{margin:0!important;padding:0!important;font-size:1rem!important}
.sysrow{flex:1;display:flex;align-items:center;gap:.7rem;min-height:2.7rem;padding:.3rem .7rem;border:1px solid #5fdcf226;border-radius:10px;background:linear-gradient(100deg,color-mix(in srgb,var(--s) 13%,transparent),#ffffff08 60%);box-shadow:inset 0 1px 0 #ffffff14}
.sysrow>i{font-style:normal;width:2rem;height:2rem;flex:none;display:grid;place-items:center;border-radius:8px;color:var(--s);background:color-mix(in srgb,var(--s) 16%,transparent)}
.sysrow>div{flex:1;min-width:0;line-height:1.2}.sysrow b{display:block;font-size:.85rem}.sysrow small{color:#93a9c6;font-size:.72rem}
.sysrow>em{font-style:normal;font-size:.72rem;white-space:nowrap;color:var(--s);border:1px solid color-mix(in srgb,var(--s) 45%,transparent);border-radius:999px;padding:.1rem .55rem}
.sysrow>em::before{content:"● "}
/* two separate boxes: Recent Reviews (teal) above, System Intelligence (violet and gold) below */
@media(min-width:901px){
.stMain .st-key-recent{height:calc(var(--panel) - 16rem)!important;min-height:0!important;overflow-y:auto!important}
.stMain .sysbox{height:calc(16rem - 1rem);box-sizing:border-box}}
.stMain .sysbox{gap:.3rem;padding:.6rem .7rem;border-radius:12px;border:1px solid transparent;background:linear-gradient(155deg,#3a1f66cc,#1c1236e6 60%,#3b2a12cc) padding-box,linear-gradient(135deg,#a97bff,#6b4fb0 45%,#e8bd63) border-box;box-shadow:inset 0 1px 0 #ffffff24,0 10px 24px #0007,0 0 14px #a97bff33}
.stMain .sysbox h4{color:#ffe2a1!important}
.stMain .sysrow{min-height:0;padding:.15rem .55rem;border-color:#a97bff40}
.stMain .sysrow>i{width:1.7rem;height:1.7rem}
@media(hover:hover){
[class*="st-key-agent"] button:hover,[class*="st-key-risk"] [data-testid="stExpander"]:hover,.kpi:hover,.panel:hover,.st-key-activity:hover,.st-key-recent:hover{border-color:#5fdcf2!important;box-shadow:0 10px 24px #0008,0 0 14px #2ee6f066!important}}
@media(prefers-reduced-motion:reduce){[class*="st-key-"],[class*="st-key-"] *,.kpi,.panel{transition:none!important;translate:none!important}}
.banner{position:relative}
.banner .live{position:absolute;inset:0;background-size:100% 100%;pointer-events:none;will-change:transform}
.stApp *,.stApp::before,.stApp::after,.stApp *::before,.stApp *::after{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.stApp::before,.stApp::after,[data-testid="stAppViewContainer"]::before,[data-testid="stAppViewContainer"]::after,.stApp .kpi,.stApp .panel,.stApp .st-key-activity,.stApp .st-key-recent,.stApp .kpi::after,.stApp .panel::after,.stApp .st-key-activity::after,.stApp .st-key-recent::after,.stApp [class*="st-key-agent"],.stApp [class*="st-key-agent"] button,.stApp [class*="st-key-agent"] button::before,.stApp [class*="st-key-risk"],.stApp [class*="st-key-hero"] button::before,.stApp .donut{animation:none!important}
.st-key-agent0,.st-key-risk3{--c:#22d3c5!important}.st-key-agent1,.st-key-risk2{--c:#9d6bff!important}.st-key-agent2,.st-key-risk1{--c:#e9b44c!important}.st-key-agent3{--c:#22c7e8!important}.st-key-risk0{--c:#ff5c7a!important}
.stApp [class*="st-key-agent"] button{background:linear-gradient(115deg,color-mix(in srgb,var(--c) 38%,#06101f),color-mix(in srgb,var(--c) 10%,#06101f) 65%,color-mix(in srgb,var(--c) 24%,#06101f))!important;border:1px solid var(--c)!important;box-shadow:0 0 12px color-mix(in srgb,var(--c) 40%,transparent),inset 0 -2px 0 var(--c)!important}
.stApp [class*="st-key-risk"] [data-testid="stExpander"]{background:linear-gradient(115deg,color-mix(in srgb,var(--c) 22%,#06101f),#06101f 70%)!important;border:1px solid color-mix(in srgb,var(--c) 70%,transparent)!important;box-shadow:0 0 10px color-mix(in srgb,var(--c) 28%,transparent)!important}
.stApp .kpi,.stApp .panel,.stApp .st-key-activity,.stApp .st-key-recent{--e:#1f8fb8;background:linear-gradient(165deg,#0b1a2e,#050d1a 70%,#071a2a) padding-box,linear-gradient(160deg,var(--e),#16324f 45%,var(--e)) border-box!important;border:1px solid transparent!important;box-shadow:inset 0 -24px 32px -24px color-mix(in srgb,var(--e) 55%,transparent),0 8px 18px #0008!important}
.stApp .kpi{--e:var(--c);border-left:1px solid var(--c)!important}
.stApp .st-key-recent{background:linear-gradient(165deg,#0b1a2e,#050d1a) padding-box,linear-gradient(175deg,#1f8fb8,#16324f 50%,#e9b44c) border-box!important}
/* short one-time and hover transitions; they stop on their own, so they cost little */
@media(prefers-reduced-motion:no-preference){
.stMain [class*="st-key-agent"] button,.stMain [class*="st-key-risk"] [data-testid="stExpander"],.stMain .kpi,.stMain .panel,.stMain .st-key-activity,.stMain .st-key-recent,.stMain .sysbox{animation:settle .55s cubic-bezier(.2,.8,.2,1) backwards!important;transition:translate .25s ease,box-shadow .25s ease,filter .25s ease,border-color .25s ease!important}
.stMain [class*="st-key-risk"] [data-testid="stExpander"],.stMain .panel{animation-delay:.08s!important}
.stMain .st-key-activity{animation-delay:.14s!important}.stMain .st-key-recent,.stMain .sysbox{animation-delay:.2s!important}
.stMain .donut{animation:fillin .9s ease-out .15s backwards!important}}
@keyframes settle{from{opacity:0;translate:0 14px}}
@keyframes fillin{from{opacity:0;rotate:-120deg;scale:.85}}
</style>""".replace("GRIDDATA", base64.b64encode(GRID.encode()).decode())

# ---- Animated backdrop, news ticker and wider layout. Loads last ----
FINAL = """<style>
.stApp .block-container{max-width:none!important;padding:.6rem 1.1rem 1rem!important;position:relative;z-index:0}
.stElementContainer:has(.fx){position:absolute!important;height:0}
.fx{position:fixed;inset:0;z-index:-1;pointer-events:none;overflow:hidden;background:radial-gradient(60% 45% at 85% 8%,#12a8d63a,transparent 70%),radial-gradient(55% 50% at 8% 75%,#7b4ddb30,transparent 70%),radial-gradient(45% 40% at 60% 100%,#0fbfae26,transparent 70%)}
.fx::before{content:"";position:absolute;inset:-48px 0 0 -48px;background:linear-gradient(#5fdcf21c 1px,transparent 1px) 0 0/48px 48px,linear-gradient(90deg,#a97bff1a 1px,transparent 1px) 0 0/48px 48px;animation:fxgrid 9s linear infinite}
.fx i{position:absolute;bottom:-10px;left:var(--x);width:5px;height:5px;border-radius:50%;background:var(--c);box-shadow:0 0 10px 3px var(--c);opacity:0;animation:fxrise var(--t) var(--d) linear infinite}
.fx b{position:absolute;top:var(--y);left:0;width:22vw;height:1px;background:linear-gradient(90deg,transparent,var(--c));opacity:.5;translate:-30vw;animation:fxtrail var(--t) var(--d) linear infinite}
.fx u{position:absolute;inset:-60px;background-size:cover;animation:fxnet 38s ease-in-out infinite alternate}
@keyframes fxnet{from{translate:-40px -22px}to{translate:40px 30px}}
.insight{box-sizing:border-box;padding:.7rem .85rem;border-radius:12px;border:1px solid transparent;background:linear-gradient(160deg,#101f3dee,#060f20f2) padding-box,linear-gradient(130deg,#a97bffaa,#2ee6f066 55%,#a97bff44) border-box;box-shadow:0 0 12px #7b4ddb2e;animation:insightin .9s ease-out}
.insight .tag{font-size:.72rem;font-weight:700;letter-spacing:.14em;color:#cbb6ff}.insight .tag i{font-style:normal;color:#b26bff}
.insight b{display:block;margin:.35rem 0 .2rem;font-size:.95rem;line-height:1.25}
.insight p{margin:0 0 .4rem!important;font-size:.8rem;line-height:1.4;color:#b9c8df}
.insight small{font-size:.65rem;letter-spacing:.1em;color:#2ee6f0}
.stElementContainer:has(.insight) [data-testid="stMarkdownContainer"]{margin-bottom:0!important}
@keyframes insightin{from{opacity:0}}
@keyframes fxgrid{to{translate:48px 48px}}
@keyframes fxrise{15%,75%{opacity:.6}to{translate:30px -105vh}}
@keyframes fxtrail{40%,to{translate:110vw}}
.ticker{display:flex;overflow:hidden;border:1.5px solid #2ee6f0;border-radius:999px;background:linear-gradient(90deg,#1b0b3f,#3a0f55 50%,#0a2350);animation:neonedge 6s ease-in-out infinite alternate}
.ticker .view{flex:1;overflow:hidden;padding:.6rem 0;-webkit-mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent);mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent)}
.ticker .run{display:flex;width:max-content;animation:tick 45s linear infinite}
.ticker:hover .run{animation-play-state:paused}
.ticker span{--n:#2ee6f0;white-space:nowrap;font-size:1rem;font-weight:700;letter-spacing:.04em;color:#fff;text-shadow:0 0 5px color-mix(in srgb,var(--n) 60%,transparent)}
.ticker span:nth-child(4n+2){--n:#b26bff}.ticker span:nth-child(4n+3){--n:#ff4fd8}.ticker span:nth-child(4n){--n:#ffc83d}
.ticker span::after{content:"✦";color:var(--n);margin:0 1.4rem}
@keyframes neonedge{0%{border-color:#2ee6f0;box-shadow:0 0 6px #2ee6f044}50%{border-color:#b26bff;box-shadow:0 0 6px #b26bff44}100%{border-color:#ff4fd8;box-shadow:0 0 6px #ff4fd844}}
@keyframes tick{to{transform:translateX(-50%)}}
.stApp .st-key-banner{max-width:none!important}
.stMain [class*="st-key-agent"] button{min-height:6.2rem!important}
.stMain [class*="st-key-risk"] [data-testid="stExpander"] summary{min-height:4.6rem}
:root{--panel:32rem}
@media(min-width:901px){.stMain .st-key-recent{height:calc(var(--panel) - 15rem)!important}
.stMain .sysbox{height:calc(15rem - 1rem)}}
.st-key-topbar button{min-height:2.2rem!important}
/* analytics row: one card style, level bottoms, calmer backdrop */
.fx u{opacity:.55}.fx i{box-shadow:0 0 6px 1px var(--c);scale:.8}.fx b{opacity:.3}
.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight){box-sizing:border-box;border:1px solid transparent!important;border-radius:12px!important;background:linear-gradient(165deg,#0d1c33f5,#061020f5) padding-box,linear-gradient(140deg,#2ee6f077,#8a63d255 45%,#1b3553 68%,#e8bd6377) border-box!important;box-shadow:0 6px 16px #0006!important}
.stApp .stMain .kpi{box-shadow:0 6px 16px #0006!important}
.stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox) h4{margin:0!important;padding:0!important;font-size:1.15rem!important;line-height:1.5}
@media(min-width:901px){.stMain [data-testid="stColumn"]{min-width:0}}
.stApp .stMain .panel::after{display:none}
.stMain .panel .dial{margin:auto 0;width:100%}
.stMain .donut{width:min(17rem,80%)!important;height:auto!important;aspect-ratio:1;margin:0 auto!important}
.stMain .dial b{font-size:2.4rem;line-height:1.1}
.stMain .insight{display:flex;flex-direction:column;justify-content:space-between;padding:.85rem 1rem;overflow-y:auto}
.stMain .insight b{margin:0;font-size:1.05rem}.stMain .insight p{margin:0!important;font-size:.86rem}
@media(min-width:901px){
:root{--ins:10.5rem}
.stMain [data-testid="stColumn"]:is(:has(.st-key-activity),:has(.st-key-recent))>[data-testid="stVerticalBlock"]{gap:.6rem!important}
.stApp .stMain .panel{height:calc(var(--panel) - .4rem)!important}
.stApp .stMain .kpi{height:calc((var(--panel) - .4rem - 27px)/4)!important}
.stApp .stMain .st-key-activity{height:calc(var(--panel) - var(--ins) - 1rem)!important;overflow:hidden}
.stApp .stMain .insight{height:var(--ins)}
.stApp .stMain .st-key-activity img{height:calc(var(--panel) - var(--ins) - 9rem)!important;max-height:none!important;width:100%;object-fit:contain}
.stMain .st-key-activity .empty.fill{min-height:calc(var(--panel) - var(--ins) - 9rem)}}
/* taller graph, level bottoms: the top card in each stacked column fills what is left */
:root{--panel:36rem}
@media(min-width:901px){
:root{--ins:9rem}
.stApp .stMain [data-testid="stColumn"]:is(:has(.st-key-activity),:has(.st-key-recent))>[data-testid="stVerticalBlock"]{height:calc(var(--panel) - .4rem)!important;flex:none!important;display:flex;flex-direction:column}
.stApp .stMain [data-testid="stColumn"] [data-testid="stVerticalBlock"]>:is(:has(.st-key-activity),:has(.st-key-recent)),
.stApp .stMain :is(.st-key-activity,.st-key-recent){flex:1 1 0!important;height:auto!important;min-height:0!important;display:flex;flex-direction:column}
.stApp .stMain [data-testid="stColumn"] [data-testid="stVerticalBlock"]>:is(:has(.insight),:has(.sysbox)){flex:none!important}
.stApp .stMain .st-key-activity img{height:calc(var(--panel) - var(--ins) - 9rem)!important}
.stMain .donut{width:min(20rem,84%)!important}}
/* neon, futuristic edges */
.fx u{opacity:.85}.fx i{scale:1;box-shadow:0 0 10px 3px var(--c)}.fx b{opacity:.5}
.st-key-activity{--e:#b26bff}.st-key-recent{--e:#25f0d0}.panel{--e:#2ee6f0}.insight{--e:#ff4fd8}.sysbox{--e:#ffc83d}
.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,.kpi){--e2:var(--e,var(--c));border:1.5px solid var(--e2)!important;background:linear-gradient(165deg,color-mix(in srgb,var(--e2) 12%,#071326),#050d1c 45%,color-mix(in srgb,var(--e2) 8%,#050d1c))!important;box-shadow:0 0 7px var(--e2),0 0 20px color-mix(in srgb,var(--e2) 40%,transparent),inset 0 0 16px color-mix(in srgb,var(--e2) 18%,transparent)!important}
.stApp .stMain .kpi{--e2:var(--c);border-left-width:4px!important}
.stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox) h4,.stMain .insight .tag,.stMain .section h4{color:#fff!important;text-shadow:0 0 8px var(--e,#2ee6f0)}
.stMain .kpi b{text-shadow:0 0 10px var(--c)}
.stMain .donut{filter:drop-shadow(0 0 10px #2ee6f088)}
.stMain .st-key-activity img{filter:drop-shadow(0 0 6px #2ee6f099)}
.stMain :is([class*="st-key-agent"] button,[class*="st-key-risk"] [data-testid="stExpander"]){box-shadow:0 0 8px var(--c),0 0 22px color-mix(in srgb,var(--c) 45%,transparent),inset 0 0 16px color-mix(in srgb,var(--c) 22%,transparent)!important}
[data-testid="stSidebar"]{border-right:1.5px solid #2ee6f0!important;box-shadow:0 0 18px #2ee6f066}
[data-testid="stSidebar"] :is([data-testid="stExpander"],.status){border-color:#2ee6f099!important;box-shadow:0 0 10px #2ee6f044!important}
[data-testid="stSidebar"] button:hover{box-shadow:0 0 12px #2ee6f0aa!important}
.ticker{box-shadow:0 0 8px #b26bff,0 0 22px #b26bff66!important}
.stApp .st-key-banner .banner{border-radius:1.95cqw;box-shadow:0 0 26px #2ee6f055}
/* HUD style: cut corners, soft edges, light that moves inside each card */
.st-key-agent0,.st-key-risk3{--e:#25f0d0}.st-key-agent1,.st-key-risk2{--e:#b26bff}.st-key-agent2,.st-key-risk1{--e:#ffc83d}.st-key-agent3{--e:#2ee6f0}.st-key-risk0{--e:#ff4655}
.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,.kpi,[class*="st-key-agent"] button,[class*="st-key-risk"] [data-testid="stExpander"]){
--n:var(--e2,var(--e,var(--c,#2ee6f0)));border:0!important;border-radius:0!important;
clip-path:polygon(0 0,calc(100% - 18px) 0,100% 18px,100% 100%,18px 100%,0 calc(100% - 18px));
background:
 linear-gradient(#ff4655,#ff4655) 0 0/34px 3px no-repeat,
 linear-gradient(var(--n),var(--n)) 100% 100%/46px 2px no-repeat,
 linear-gradient(115deg,transparent 40%,color-mix(in srgb,var(--n) 20%,transparent) 50%,transparent 60%) 0 0/300% 100% no-repeat,
 radial-gradient(closest-side,color-mix(in srgb,var(--n) 26%,transparent),transparent) 0 0/75% 90% no-repeat,
 linear-gradient(165deg,#0b172b,#050c1a)!important;
box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--n) 45%,transparent),inset 0 0 22px color-mix(in srgb,var(--n) 12%,transparent)!important;
animation:hud 9s ease-in-out infinite!important;transition:translate .25s,filter .25s}
@keyframes hud{0%{background-position:0 0,100% 100%,120% 0,0 0,0 0}50%{background-position:0 0,100% 100%,-20% 0,100% 100%,0 0}100%{background-position:0 0,100% 100%,120% 0,0 0,0 0}}
.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,.kpi,[class*="st-key-agent"] button,[class*="st-key-risk"] [data-testid="stExpander"]):hover{filter:brightness(1.18) saturate(1.15);box-shadow:inset 0 0 0 1px var(--n),inset 0 -3px 0 var(--n),inset 0 0 30px color-mix(in srgb,var(--n) 26%,transparent)!important}
.stApp .stMain :is([class*="st-key-agent"],[class*="st-key-risk"],.st-key-quick) button:active{scale:.97}
.stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox) h4,.stMain .insight .tag{text-transform:uppercase;letter-spacing:.12em;text-shadow:none!important}
.stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox) h4::before{content:"//";color:#ff4655;margin-right:.5rem}
.stMain [class*="st-key-agent"] button p,.stMain [class*="st-key-risk"] summary p{letter-spacing:.04em}
.st-key-banner [class*="st-key-cta"] button{border-radius:0!important;clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,14px 100%,0 calc(100% - 14px));text-transform:uppercase;letter-spacing:.08em}
.stMain .donut{animation:breathe 4s ease-in-out infinite alternate!important}
@keyframes breathe{from{filter:drop-shadow(0 0 4px #2ee6f055)}to{filter:drop-shadow(0 0 14px #b26bffaa)}}
[data-testid="stSidebar"]{box-shadow:0 0 8px #2ee6f033!important}
.ticker{box-shadow:0 0 8px #b26bff55!important}
@media(prefers-reduced-motion:reduce){.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,.kpi,button,[data-testid="stExpander"],.donut){animation:none!important}}
/* readability: rounded corners, visible borders, larger and brighter text (px, so small screens stay legible) */
.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,.kpi,[class*="st-key-agent"] button,[class*="st-key-risk"] [data-testid="stExpander"]){clip-path:none!important;border-radius:14px!important;border:2px solid color-mix(in srgb,var(--n) 85%,transparent)!important;box-shadow:0 0 6px color-mix(in srgb,var(--n) 35%,transparent),inset 0 0 18px color-mix(in srgb,var(--n) 10%,transparent)!important;
background:linear-gradient(115deg,transparent 40%,color-mix(in srgb,var(--n) 16%,transparent) 50%,transparent 60%) 0 0/300% 100% no-repeat,radial-gradient(closest-side,color-mix(in srgb,var(--n) 18%,transparent),transparent) 0 0/75% 90% no-repeat,linear-gradient(165deg,#0b172b,#050c1a)!important}
@keyframes hud{0%{background-position:120% 0,0 0,0 0}50%{background-position:-20% 0,100% 100%,0 0}100%{background-position:120% 0,0 0,0 0}}
.st-key-banner [class*="st-key-cta"] button{clip-path:none;border-radius:12px!important;text-transform:none;letter-spacing:0}
.stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox) h4{font-size:18px!important;text-transform:none;letter-spacing:.01em;color:#fff!important}
.stMain .insight .tag{font-size:13px;color:#fff!important}
.stMain .insight b{font-size:15.5px!important}.stMain .insight p{font-size:13.5px!important;color:#e3ecfa!important}.stMain .insight small{font-size:12px}
.stMain .kpi div{font-size:13.5px;color:#e3ecfa}.stMain .kpi b{font-size:22px;color:#fff;text-shadow:none}
.stMain .panel .mute,.stMain .legend,.stMain .dial>div:last-child{font-size:14px!important;color:#e3ecfa!important}
.stMain .st-key-recent button p{font-size:13.5px!important;color:#f2f6ff!important;line-height:1.35}
.stMain .sysrow b{font-size:13.5px}.stMain .sysrow small{font-size:12px;color:#c3d1e8}.stMain .sysrow>em{font-size:12px}
.stMain [class*="st-key-agent"] button p{font-size:13.5px!important;color:#fff!important}
.stMain [class*="st-key-agent"] button p strong{font-size:17px}
.stMain [class*="st-key-risk"] summary p{font-size:16px!important}
.stMain .section h4{font-size:17px!important}.stMain .section span{font-size:13px;color:#d5e1f5}
[data-testid="stSidebar"] button p{font-size:14px!important}
:root{--panel:max(36rem,450px)}
@media(min-width:901px){:root{--ins:155px}
.stApp .stMain .sysbox{height:215px!important}
.stMain .donut{width:min(20rem,78%)!important}}
/* holographic touches on every page */
.holo{margin:.6rem 0;padding:10px;text-align:center;border-radius:16px;border:1.5px solid #2ee6f088;background:radial-gradient(ellipse at 50% 80%,#0b4a6e66,#040b18 70%)}
.holo div{width:100%;max-width:600px;aspect-ratio:600/360;margin:0 auto;background-size:contain;background-repeat:no-repeat}
.holo b{display:inline-block;margin-top:6px;font-size:16px;color:#dffcff}
.stMain [role="tabpanel"]{animation:appear .7s ease-out backwards}
@keyframes appear{from{opacity:0;filter:blur(8px) brightness(2) hue-rotate(60deg)}}
.fx::after{content:"";position:absolute;left:0;right:0;top:0;height:140px;background:linear-gradient(transparent,#2ee6f012 45%,#ff4fd814 55%,transparent);animation:sweep 9s linear infinite}
@keyframes sweep{from{translate:0 -160px}to{translate:0 110vh}}
.stMain :is([data-testid="stForm"],[data-testid="stFileUploaderDropzone"],[data-testid="stExpander"]):not([class*="st-key-risk"] *){background-image:linear-gradient(120deg,#2ee6f012,transparent 35%,#ff4fd810 70%,#2ee6f012);background-size:250% 100%;animation:holo 8s ease-in-out infinite alternate}
@keyframes holo{to{background-position:100% 0}}
@media(hover:hover){.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,.kpi,[class*="st-key-agent"] button):hover{z-index:2}
.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,.kpi,[class*="st-key-agent"] button){transition:transform .3s cubic-bezier(.2,.9,.2,1.3),translate .25s,filter .25s}}
@media(prefers-reduced-motion:reduce){.fx::after,.stMain [role="tabpanel"]{animation:none}}
</style>"""

# Agents are large glowing cards; risk areas are slim, quiet classification tiles
ROWS_CSS = """<style>
.risklabel{display:flex;align-items:center;gap:.8rem;margin:.9rem 0 .1rem;font-size:13px;font-weight:700;letter-spacing:.22em;color:#b7cbe6}
.risklabel::after{content:"";flex:1;height:1px;background:#25476a}
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button{height:6.4rem!important;min-height:6.4rem!important;border-width:1.5px!important;border-radius:14px!important;box-shadow:0 0 14px color-mix(in srgb,var(--c,#2ee6f0) 45%,transparent),inset 0 0 22px color-mix(in srgb,var(--c,#2ee6f0) 14%,transparent)!important;transition:translate .2s,box-shadow .2s!important}
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button:hover{translate:0 -4px;transform:none!important;box-shadow:0 0 26px color-mix(in srgb,var(--c,#2ee6f0) 75%,transparent),inset 0 0 28px color-mix(in srgb,var(--c,#2ee6f0) 22%,transparent)!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"]{margin:0!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] [data-testid="stExpander"]{background:#08162a!important;border:1px solid #223e5e!important;border-left:3px solid var(--c)!important;border-radius:6px!important;box-shadow:none!important;backdrop-filter:none!important;animation:none!important;transform:none!important;translate:none!important;clip-path:none!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] [data-testid="stExpander"]:hover{border-color:#3a6690!important;border-left-color:var(--c)!important;background:#0b1d35!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] details{min-height:0!important;height:auto!important;border:0!important;background:transparent!important;box-shadow:none!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] summary{height:52px!important;min-height:52px!important;padding:0 .8rem!important;justify-content:flex-start!important;background:transparent!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] summary p{font-size:17px!important;font-weight:700!important;letter-spacing:0!important;color:#f1f6ff!important;text-shadow:none!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] [data-testid="stExpanderDetails"] p{font-size:15px!important;line-height:1.5!important;color:#d7e3f4!important}
</style>"""

TOPBAR_CSS = """<style>
.stApp.stApp .st-key-topbar button{width:38px!important;height:38px!important;min-height:38px!important;min-width:38px!important;padding:0!important;border-radius:50%!important;border:2px solid #fff6!important;color:#fff!important;transition:scale .2s}
.stApp.stApp .st-key-topbar button:hover{scale:1.1}
.stApp.stApp .st-key-topbar button p{font-size:13px!important;font-weight:800!important;white-space:nowrap}
.stApp.stApp .st-key-topbar button [data-testid="stIconMaterial"]{display:none}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(2) button{background:linear-gradient(135deg,#ffcf4a,#ff4f8b)!important;box-shadow:0 0 10px #ff6f8b99!important}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(3) button{background:linear-gradient(135deg,#19e3ff,#7a4dff)!important;box-shadow:0 0 10px #6a7dff99!important}
@media(min-width:901px){.stApp.stApp .st-key-topbar{width:46px!important}}
.stApp.stApp .st-key-topbar button{width:44px!important;height:44px!important;min-width:44px!important;min-height:44px!important;position:relative;overflow:visible;backdrop-filter:blur(8px)}
.stApp.stApp .st-key-topbar button p{font-size:17px!important}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(2) button{background:radial-gradient(circle at 30% 25%,#1d3a66,#07142b 70%)!important;border:2px solid #f1cf82!important;box-shadow:0 0 14px #f1cf8266,inset 0 0 10px #f1cf8233!important}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(3) button{background:linear-gradient(145deg,#2ee6f0,#1668c7 55%,#0a1c45)!important;border:2px solid #9ff6ff!important;box-shadow:0 0 14px #2ee6f088!important}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(3) button p{font-size:14px!important;letter-spacing:.04em;color:#fff!important;text-shadow:0 1px 3px #000a}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(4) button{background:radial-gradient(circle at 30% 25%,#1d3a66,#07142b 70%)!important;border:2px solid #f1cf82!important;box-shadow:0 0 14px #f1cf8266,inset 0 0 10px #f1cf8233!important}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(4) button p{font-size:20px!important;color:#ffe2a1!important}
.stApp.stApp .st-key-topbar button div[aria-hidden="true"]{display:none!important}
.stApp.stApp .st-key-topbar button>div{width:100%;height:100%;margin:0!important;padding:0!important;gap:0!important;display:flex!important;align-items:center!important;justify-content:center!important}\n'
             '.stApp.stApp .st-key-topbar button>div *{display:flex;align-items:center;justify-content:center;margin:0!important;padding:0!important}
.stApp.stApp .st-key-topbar button p{margin:0!important;line-height:1!important;text-align:center}
.stApp.stApp .st-key-topbar button:hover{rotate:-6deg}
</style>"""

LUXE_CSS = """<style>
@property --gold{syntax:'<angle>';inherits:false;initial-value:0deg}
.stApp .st-key-banner .banner{box-shadow:0 30px 70px #000c,0 0 40px #d8b46a33!important}
.stApp .st-key-banner .banner::after{content:"";position:absolute;inset:0;padding:2px;border-radius:1.95cqw;pointer-events:none;background:conic-gradient(from var(--gold),transparent 0 60%,#b8893c 72%,#fff3c4 78%,#b8893c 84%,transparent 94%);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:goldrun 45s linear infinite}
@keyframes goldrun{to{--gold:360deg}}
.stApp .stMain .section h4{background:linear-gradient(100deg,#b8893c 20%,#fff3c4 40%,#d8b46a 60%);background-size:250% 100%;-webkit-background-clip:text;background-clip:text;color:transparent!important;text-shadow:none!important;animation:foil 6s linear infinite}
@keyframes foil{to{background-position:-250% 0}}
.stApp.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent){box-shadow:inset 0 1px 0 #ffe7ad99,inset 0 40px 60px -40px #d8b46a40,0 20px 45px #000b!important}
.stApp.stApp .stMain .kpi b{font-size:2.2rem;background:linear-gradient(180deg,#fff 20%,#f1cf82);-webkit-background-clip:text;background-clip:text;color:transparent}
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button{background:linear-gradient(180deg,#ffffff1f,transparent 45%),linear-gradient(140deg,color-mix(in srgb,var(--c,#2ee6f0) 30%,#0a1630),#08112a 70%)!important}
::-webkit-scrollbar{width:8px}::-webkit-scrollbar-thumb{background:linear-gradient(#f3d58c,#8a662a);border-radius:8px}
@media(prefers-reduced-motion:reduce){.stApp .st-key-banner .banner::after,.stApp .stMain .section h4{animation:none}}
</style>"""

BG_FX = """<style>
.bgfx{position:fixed;inset:0;z-index:-1;overflow:hidden;pointer-events:none}
.bgfx i{position:absolute;display:block}
.bgfx .orb{width:55vmax;height:55vmax;border-radius:50%;filter:blur(50px);mix-blend-mode:screen;animation:orb 11s ease-in-out infinite alternate}
.bgfx .o1{left:-18vmax;top:-20vmax;background:radial-gradient(circle,#00e5ffaa,transparent 65%)}
.bgfx .o2{right:-20vmax;top:5vh;background:radial-gradient(circle,#9d4dffaa,transparent 65%);animation-duration:14s;animation-delay:-5s}
.bgfx .o3{left:28vw;bottom:-32vmax;background:radial-gradient(circle,#ffb52e88,transparent 65%);animation-duration:17s;animation-delay:-9s}
@keyframes orb{50%{transform:translate(14vw,10vh) scale(1.3)}to{transform:translate(-10vw,18vh) scale(.85)}}
.bgfx .beam{top:-40vh;left:-30vw;width:14vw;height:180vh;background:linear-gradient(90deg,transparent,#7ff6ff40,transparent);transform:rotate(24deg);animation:beamrun 7s ease-in-out infinite}
.bgfx .b2{background:linear-gradient(90deg,transparent,#ffd57a38,transparent);animation-delay:-3.5s;width:9vw}
@keyframes beamrun{to{translate:160vw 0}}
.bgfx .dust{inset:-200px 0 0;background:radial-gradient(2.5px 2.5px at 30px 40px,#8ff8ff,transparent),radial-gradient(2px 2px at 140px 130px,#ffd77a,transparent),radial-gradient(3px 3px at 90px 180px,#c79bff,transparent);background-size:200px 200px;animation:rise 8s linear infinite}
@keyframes rise{to{translate:0 200px}}
@media(prefers-reduced-motion:reduce){.bgfx i{animation:none}}
</style><div class="bgfx" aria-hidden="true"><i class="orb o1"></i><i class="orb o2"></i><i class="orb o3"></i><i class="dust"></i><i class="beam"></i><i class="beam b2"></i></div>"""

CYBER_CSS = """<style>
.bnr-fx{position:absolute;inset:0;overflow:hidden;border-radius:1.95cqw;pointer-events:none;mix-blend-mode:screen}
.bnr-fx i{position:absolute;display:block}
.bnr-fx .radar,.bnr-fx .morph{left:53.4%;top:51%;translate:-50% -50%;aspect-ratio:1;border-radius:50%}
.bnr-fx .radar{width:34%;background:conic-gradient(from 0deg,#00f6ff55,transparent 22%),repeating-radial-gradient(circle,transparent 0 11%,#35e6ff55 11.4%,transparent 12%);-webkit-mask:radial-gradient(closest-side,#000 55%,transparent);mask:radial-gradient(closest-side,#000 55%,transparent);animation:radarturn 4s linear infinite}
.bnr-fx .radar::after{content:"";position:absolute;inset:0;border-radius:50%;border:2px solid #00f6ff;animation:ping 2.2s ease-out infinite}
@keyframes radarturn{to{rotate:360deg}}
@keyframes ping{from{scale:.15;opacity:1}to{scale:1.05;opacity:0}}
.bnr-fx .morph{width:26%;border:1.5px solid #ff2bd6aa;box-shadow:0 0 18px #ff2bd666,inset 0 0 18px #ff2bd644;animation:morph 7s ease-in-out infinite alternate}
.bnr-fx .m2{width:31%;border-color:#8b6bffaa;box-shadow:0 0 18px #8b6bff66;animation-duration:9s;animation-direction:alternate-reverse}
@keyframes morph{0%{border-radius:62% 38% 46% 54%/55% 48% 52% 45%;rotate:0deg}50%{border-radius:38% 62% 63% 37%/41% 58% 42% 59%;scale:1.12}100%{border-radius:55% 45% 33% 67%/63% 35% 65% 37%;rotate:140deg}}
.bnr-fx .sheen{inset:0;background:linear-gradient(115deg,transparent 35%,#00f6ff2e 45%,#ff2bd633 50%,#fcee0a26 55%,transparent 65%) 0 0/250% 100%,repeating-linear-gradient(transparent 0 3px,#8ff8ff14 3px 4px);animation:sheen 5s linear infinite}
@keyframes sheen{from{background-position:150% 0,0 0}to{background-position:-100% 0,0 40px}}
.stApp::after{content:""!important;display:block!important;position:fixed;inset:0;z-index:999;pointer-events:none;background:repeating-linear-gradient(transparent 0 3px,#00f6ff09 3px 4px)}
.stApp .stMain .section h4,.stApp .stMain .risklabel{animation:glitch 4s steps(1) infinite;text-transform:uppercase;letter-spacing:.14em}
.stApp .stMain .risklabel{color:#fcee0a}
@keyframes glitch{0%,92%,100%{filter:none;translate:0}93%{filter:drop-shadow(3px 0 #ff2bd6) drop-shadow(-3px 0 #00f6ff);translate:-3px 0}95%{filter:drop-shadow(-3px 0 #ff2bd6) drop-shadow(3px 0 #fcee0a);translate:3px 0}97%{filter:none;translate:0}}
.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent){position:relative}
.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent)::before{content:""!important;display:block!important;position:absolute;inset:0;pointer-events:none;--a:#fcee0a;--b:#ff2bd6;background:linear-gradient(var(--a),var(--a)) 0 0/22px 2px,linear-gradient(var(--a),var(--a)) 0 0/2px 22px,linear-gradient(var(--b),var(--b)) 100% 100%/22px 2px,linear-gradient(var(--b),var(--b)) 100% 100%/2px 22px;background-repeat:no-repeat}
@media(prefers-reduced-motion:reduce){.bnr-fx{display:none}.stApp .stMain .section h4,.stApp .stMain .risklabel{animation:none}}
</style>"""

# Radar sized by banner height (the banner is very wide) and clipped to it; neon HUD for the dashboard
HUD_CSS = """<style>
.stApp .st-key-banner .banner{overflow:hidden!important;contain:paint}
.stApp .bnr-fx{clip-path:inset(0 round 1.95cqw)}
.stApp .bnr-fx .radar{width:auto;height:88%;opacity:.6}
.stApp .bnr-fx .morph{width:auto;height:64%;opacity:.7}.stApp .bnr-fx .m2{height:74%}
.stApp .bnr-fx .radar::after{animation-duration:3.2s;border-width:1px}
@keyframes ping{from{scale:.2;opacity:.7}to{scale:.95;opacity:0}}
.stApp.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent,.sysbox,.insight){border-radius:0!important;clip-path:polygon(18px 0,100% 0,100% calc(100% - 18px),calc(100% - 18px) 100%,0 100%,0 18px)!important;background:repeating-linear-gradient(135deg,transparent 0 9px,#00f6ff0a 9px 10px),linear-gradient(160deg,#0b1530,#04070f 60%,#1a0620) padding-box!important;border:1px solid #00f6ff99!important;box-shadow:inset 0 0 26px #00f6ff33,inset 0 -3px 0 #ff2bd6!important}
.stApp.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight){position:relative}
.stApp.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent,.sysbox,.insight)::after{content:""!important;display:block!important;position:absolute;left:0;right:0;top:0;bottom:0;height:auto;pointer-events:none;background:linear-gradient(transparent 46%,#00f6ff2b 49.5%,#fcee0a99 50%,transparent 51%) 0 0/100% 250% no-repeat!important;animation:hudscan 4.5s linear infinite!important}
@keyframes hudscan{from{background-position:0 -40%}to{background-position:0 140%}}
.stApp.stApp .stMain .kpi b{font-family:Consolas,'Courier New',monospace;background:none;-webkit-text-fill-color:#00f6ff;text-shadow:0 0 12px #00f6ff,3px 0 #ff2bd666}
.stApp .stMain .donut{filter:drop-shadow(0 0 8px #00f6ff) drop-shadow(0 0 20px #ff2bd699)!important}
.stApp .stMain .st-key-activity img{filter:drop-shadow(0 0 6px #00f6ff) saturate(1.5)}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] [data-testid="stExpander"]{border-radius:0!important;clip-path:polygon(0 0,calc(100% - 16px) 0,100% 16px,100% 100%,16px 100%,0 calc(100% - 16px))!important;background:linear-gradient(90deg,color-mix(in srgb,var(--c) 30%,#050a16),#060b18 60%)!important;box-shadow:inset 0 -2px 0 var(--c)!important}
@media(prefers-reduced-motion:reduce){.stApp.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent,.sysbox,.insight)::after{display:none!important}}
</style>"""

# Frosted glass (still mostly opaque, so text stays readable) and neon light in the gaps between rows
GLASS_CSS = """<style>
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button{background:linear-gradient(135deg,#ffffff2e,#ffffff08 40%,transparent),linear-gradient(140deg,color-mix(in srgb,var(--c,#2ee6f0) 32%,#0a1630e6),#08112ad9 70%)!important;backdrop-filter:blur(14px) saturate(170%)!important;-webkit-backdrop-filter:blur(14px) saturate(170%)!important}
.stApp.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent,.sysbox,.insight){background:linear-gradient(135deg,#ffffff1f,#ffffff05 35%,transparent) padding-box,linear-gradient(160deg,#0d1a38d9,#050a14cc 60%,#1c0826d9) padding-box!important;backdrop-filter:blur(14px) saturate(170%)!important;-webkit-backdrop-filter:blur(14px) saturate(170%)!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] [data-testid="stExpander"]{background:linear-gradient(135deg,#ffffff1f,transparent 40%),linear-gradient(90deg,color-mix(in srgb,var(--c) 30%,#050a16e6),#060b18d9 60%)!important;backdrop-filter:blur(12px) saturate(160%)!important;-webkit-backdrop-filter:blur(12px) saturate(160%)!important}
.stApp .stMain .risklabel::after,.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity)::before{content:"";height:2px;border-radius:2px;background:linear-gradient(90deg,transparent,#00f6ff,#ff2bd6,#fcee0a,transparent) 0 0/360px 100%;box-shadow:0 0 8px #00f6ff,0 0 18px #ff2bd6aa;animation:flow 3s linear infinite}
.stApp .stMain .risklabel::after{flex:1}
.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity){position:relative;padding-top:.7rem}
.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity)::before{position:absolute;left:0;right:0;top:0}
@keyframes flow{to{background-position:360px 0}}
@media(prefers-reduced-motion:reduce){.stApp .stMain .risklabel::after,.stApp .stMain [data-testid="stHorizontalBlock"]::before{animation:none!important}}
</style>"""

# Depth: tilt, lift, raised edges and extruded headings
DEPTH_CSS = """<style>
.stApp .stMain .st-key-banner{transition:transform .5s cubic-bezier(.2,.8,.2,1);transform-style:preserve-3d;filter:drop-shadow(0 22px 24px #000d)}
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button{border-bottom:6px solid color-mix(in srgb,var(--c,#2ee6f0) 75%,#000)!important;transition:transform .25s,box-shadow .25s!important;animation:hover3d 5s ease-in-out infinite alternate!important}
@keyframes hover3d{from{translate:0 0}to{translate:0 -5px}}
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button:active{translate:0 3px;border-bottom-width:2px!important}
.stApp.stApp .stMain :is(.kpi,.panel,.st-key-activity,.st-key-recent,.sysbox,.insight){filter:drop-shadow(6px 9px 0 #00f6ff1f) drop-shadow(0 16px 16px #000d);transition:transform .3s cubic-bezier(.2,.9,.2,1.3)!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"]{filter:drop-shadow(0 8px 8px #000c);transition:transform .25s}
.stApp .stMain .donut{transform:perspective(600px) rotateX(26deg);filter:drop-shadow(0 7px 0 #0a4a63) drop-shadow(0 14px 14px #000c) drop-shadow(0 0 12px #00f6ff)!important}
@media(hover:hover){
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button:hover{filter:brightness(1.25)}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"]:hover{filter:brightness(1.2) drop-shadow(0 0 10px #00f6ff66)}
}
@media(prefers-reduced-motion:reduce){.stApp.stApp .stMain :is(button,.kpi,.panel,.st-key-banner){animation:none!important;transform:none!important}}
</style>"""

# One calm heading style: no glitch, no extrusion; a slim gradient bar marks each title
HEAD_CSS = """<style>
.stApp.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox) h4{display:flex;align-items:center;gap:.7rem;font-family:inherit!important;font-size:15px!important;font-weight:700!important;letter-spacing:.14em!important;text-transform:uppercase!important;color:#eef6ff!important;text-shadow:none!important;animation:none!important}
.stApp.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox) h4::before{content:""!important;flex:none;width:3px;height:18px;margin:0;border-radius:3px;background:linear-gradient(#38e8ff,#8b6bff);box-shadow:0 0 10px #38e8ffaa}
.stApp.stApp .stMain .section h4,.stApp.stApp .stMain .risklabel{animation:none!important;filter:none!important;translate:0!important;text-shadow:none!important}
.stApp.stApp .stMain .section h4{font-size:16px!important;letter-spacing:.16em!important;background:linear-gradient(90deg,#fff,#cfe9ff 50%,#e8cf8f)!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}
.stApp.stApp .stMain .risklabel{color:#cfe4ff!important;font-size:13px!important;letter-spacing:.2em!important;margin:1.4rem 0 .9rem!important;line-height:1.4}
.stApp.stApp .stMain [data-testid="stMarkdownContainer"]:has(.risklabel){margin-bottom:0!important}
/* more room around the agents heading, and very slow divider lines */
.stApp.stApp .stMain .section{margin:1.5rem 0 1rem!important}
.stApp.stApp .stMain .section i,.stApp.stApp .stMain .risklabel::after,.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity)::before{animation-duration:45s!important}
</style>"""

# Four set pieces: liquid chrome, glass dissolve, energy portal and network globe. All drawn in code.
SHOW_CSS = """<style>
.st-key-fxlayer{position:absolute!important;height:0!important}
.fx .chrome{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.2}
.shatter{position:fixed;inset:0;z-index:999990;pointer-events:none;overflow:hidden;animation:gone .1s 1.3s forwards}
.shatter s{position:absolute;left:var(--x);top:var(--y);width:var(--w);height:var(--w);clip-path:var(--shape);background:linear-gradient(135deg,#dffcffcc,#35e6ff33 45%,#a97bff66);animation:shard 1.1s cubic-bezier(.3,.6,.5,1) var(--d) both}
.shatter s.dot{width:5px;height:5px;clip-path:none;border-radius:50%;background:#bffcff;box-shadow:0 0 10px 3px #35e6ff}
@keyframes shard{0%{opacity:0}12%{opacity:.9}100%{opacity:0;translate:var(--dx) var(--dy);rotate:var(--r);scale:.15}}
@keyframes gone{to{visibility:hidden}}
.portal,.globe{display:block;width:100%;margin:0 auto}
.portal{max-width:720px}
.globebox{margin:.8rem 0;padding:16px;border-radius:18px;border:1px solid #2ee6f066;background:radial-gradient(ellipse at 50% 55%,#10305e,#040b18 72%)}
.orch{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px;margin-bottom:8px}
.orch>div{padding:8px 10px;border-radius:12px;border:1px solid var(--s);background:#081426}.orch b,.orch em,.orch small{display:block}.orch em{font-style:normal;color:var(--s)}.orch small{color:#93a9c6}
.orchlog{list-style:none;margin:0 0 .8rem!important;padding:8px 12px!important;max-height:9rem;overflow:auto;border:1px solid #2ee6f044;border-radius:12px;background:#040b18;font:12px/1.7 monospace;white-space:pre-wrap}.orchlog li{margin:0}
.globebox h4{margin:0}.globebox .globe{max-width:760px}
@media(prefers-reduced-motion:reduce){.shatter,.fx .chrome{display:none}}
</style>"""

# ---- Phones and tablets only. Every rule is inside a max-width query, so desktop is untouched ----
MOBILE = """<style>
@media(max-width:900px){
.stApp.stApp .stMain .block-container{padding:3.4rem max(.75rem,env(safe-area-inset-right)) calc(1rem + env(safe-area-inset-bottom)) max(.75rem,env(safe-area-inset-left))!important}
.stApp.stApp .stMain .block-container:has(.st-key-banner){padding-top:.6rem!important}
.stApp.stApp input,.stApp.stApp textarea{font-size:16px!important}
[data-testid="stExpandSidebarButton"]{width:40px!important;height:40px!important}

/* drawer: wide enough for its labels, with finger-sized rows */
.stApp.stApp [data-testid="stSidebar"]{min-width:min(280px,84vw)!important;max-width:min(280px,84vw)!important}
.stApp.stApp [data-testid="stSidebar"] button{min-height:44px!important}
.stApp.stApp [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button{min-width:44px}

/* bell, profile and help stay in one row */
.stApp.stApp .st-key-topbar [data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:nowrap!important;justify-content:flex-end;gap:.6rem}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]{flex:0 0 46px!important;width:46px!important;min-width:0!important}
.stApp.stApp .st-key-topbar [data-testid="stColumn"]:first-child{display:none!important}

/* agents, risk areas and dashboard: two across */
.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:is(:has([class*="st-key-agent"]),:has([class*="st-key-risk"]),:has(.st-key-activity)){flex-wrap:wrap!important;gap:.75rem!important}
.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:is(:has([class*="st-key-agent"]),:has([class*="st-key-risk"]),:has(.st-key-activity))>[data-testid="stColumn"]{flex:1 1 calc(50% - .75rem)!important;width:calc(50% - .75rem)!important;min-width:0!important}
.stApp.stApp .stMain :is(.panel,.st-key-activity,.st-key-recent,.sysbox,.insight){height:auto!important;min-height:0!important;overflow:visible!important;flex:none!important}
.stApp.stApp .stMain .kpi{height:auto!important;min-height:var(--tile)!important}
.stApp.stApp .stMain .sysrow{flex:none;min-height:2.9rem}
.stApp.stApp .stMain .sysrow>div{overflow-wrap:anywhere}
.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"] button{height:100%!important}
.stApp.stApp .stMain [class*="st-key-risk"][class*="st-key-risk"] summary{height:auto!important}

/* headings wrap instead of being squeezed */
.stApp.stApp .stMain .section{flex-wrap:wrap;gap:.5rem .8rem;min-height:0}
.stApp.stApp .stMain .section h4{white-space:normal}
.stApp.stApp .stMain .section span{flex:1 0 100%}

/* result cards: wrap rather than shrink */
.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.card){flex-wrap:wrap!important}
.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.card)>[data-testid="stColumn"]{flex:1 1 140px!important;width:auto!important;min-width:0!important}
.stApp.stApp .stMain :is(.card,.doc,.health>div,.journey,[data-testid="stExpander"] summary){min-width:0;overflow-wrap:anywhere}
.stApp.stApp .stMain .journey .row{gap:.75rem}
.stApp.stApp .stMain [data-testid="stTable"]{overflow-x:auto}
.stApp.stApp .stMain [data-testid="stText"],.stApp.stApp .stMain [data-testid="stText"] *{white-space:pre-wrap;overflow-wrap:anywhere}
}

@media(max-width:600px){
.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:is(:has([class*="st-key-agent"]),:has([class*="st-key-risk"]),:has(.st-key-activity))>[data-testid="stColumn"]{flex-basis:100%!important;width:100%!important}
.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.card)>[data-testid="stColumn"]{flex-basis:calc(50% - .75rem)!important}

/* banner: the same artwork cut in two and stacked, wordmark above, contract and agents below */
.stApp.stApp .st-key-banner{filter:drop-shadow(0 10px 14px #000b)}
.stApp.stApp .st-key-banner .banner{aspect-ratio:auto;height:0;padding:0 0 90.82%;border-radius:14px}
.stApp.stApp .st-key-banner .banner,.stApp.stApp .st-key-banner .banner .live{background-size:243.55% auto;background-position:1.1% 0;background-repeat:no-repeat}
.stApp.stApp .st-key-banner .banner::before,.stApp.stApp .st-key-banner .banner .live::before{content:"";position:absolute;left:0;right:0;bottom:0;aspect-ratio:920/378;background-image:inherit;background-size:201.2% 100%;background-position:85.9% 0;background-repeat:no-repeat}
.stApp.stApp .st-key-banner .banner::after{border-radius:14px}
.stApp.stApp .st-key-banner .bnr-fx{clip-path:inset(0 round 14px)}
.stApp.stApp .st-key-banner .bnr-fx .morph{display:none}
}
</style>"""

# Phone and iPad (including iPad Pro landscape, a wide touch screen)
COMPACT = """<style>
.mhero,.mbrand,.mcrumb,.kpi.spark{display:none!important}
@media(max-width:1180px),(max-width:1366px) and (pointer:coarse){
.stApp.stApp.stApp .stMain .block-container{padding:.6rem .7rem 1.5rem!important;max-width:100%!important}
.stApp .mcrumb{display:block!important;border-top:1px solid #2ee6f055;padding-top:.4rem;font-weight:600}
[data-testid="stExpandSidebarButton"] *{font-size:0!important}
[data-testid="stExpandSidebarButton"]::after{content:"☰";font-size:26px;color:#fff}
.stApp.stApp.stApp .stMain .st-key-topbar{position:static!important;width:100%!important}
.stApp.stApp.stApp .st-key-topbar [data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:nowrap!important;align-items:center;gap:.5rem}
.stApp.stApp.stApp .st-key-topbar [data-testid="stColumn"]:first-child{display:block!important;flex:1 1 auto!important;width:auto!important;padding-left:48px}
.stApp.stApp.stApp .st-key-topbar [data-testid="stColumn"]:not(:first-child){flex:0 0 46px!important;width:46px!important;min-width:0!important}
.stApp .mbrand{display:block!important;font-size:clamp(1.5rem,5vw,2.4rem)}

/* hero card */
.stApp.stApp.stApp .stMain .st-key-banner{width:100%!important;display:grid!important;grid-template-columns:1fr 1.15fr;gap:.5rem!important;padding:.9rem 18% .9rem .9rem;border:1.5px solid #1fb6ee;border-radius:16px;background:linear-gradient(110deg,#06182c,#030d1a 55%,#082440);box-shadow:0 0 18px #2ee6f044;position:relative;filter:none!important;transform:none!important}
.stApp .st-key-banner>:first-child{grid-column:1/-1}
.stApp .st-key-banner .banner{display:none!important}
.stApp .mhero{display:block!important}
.stApp .mhero .tri{font-size:clamp(2.2rem,9.5vw,4.5rem);line-height:1.15}
.stApp .mhero p{margin:0;font-size:clamp(.72rem,2.5vw,1.15rem);max-width:80%}
.stApp .mhero img{position:absolute;right:2px;top:6px;width:36%;max-height:75%;pointer-events:none}
.stApp.stApp.stApp .st-key-banner [class*="st-key-cta"]{position:static!important;width:100%!important;height:2.6rem!important;margin:0!important;z-index:2}
.stApp.stApp.stApp .st-key-banner [class*="st-key-cta"] button{padding:0 .3rem!important}
.stApp.stApp.stApp .st-key-banner [class*="st-key-cta"] button p{font-size:clamp(.66rem,2.3vw,1rem)!important}

/* four agents and four risks across */
.stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:is(:has([class*="st-key-agent"]),:has([class*="st-key-risk"])){flex-direction:row!important;flex-wrap:wrap!important;gap:1.4vw!important;position:relative;padding-bottom:18px}
.stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:is(:has([class*="st-key-agent"]),:has([class*="st-key-risk"]))>[data-testid="stColumn"]{flex:1 1 0!important;width:auto!important;min-width:0!important}
.stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]>[data-testid="stColumn"]:has([class*="st-key-risk"] details[open]){flex-basis:100%!important}
.stApp .stMain [data-testid="stHorizontalBlock"]:is(:has([class*="st-key-agent"]),:has([class*="st-key-risk"]))::after{content:"• • • •";position:absolute;bottom:-4px;left:0;right:0;text-align:center;color:#8fa8c8;letter-spacing:.3em}
.stApp.stApp.stApp .stMain [class*="st-key-agent"] button{flex-direction:column!important;align-items:flex-start!important;justify-content:flex-start!important;text-align:left;padding:.55rem .45rem!important;height:100%!important;min-height:clamp(120px,22vw,180px)!important}
.stApp.stApp.stApp .stMain [class*="st-key-agent"] button>div{flex-direction:column!important;align-items:flex-start!important;margin:0!important}
.stApp.stApp.stApp .stMain [class*="st-key-agent"] button p{font-size:clamp(9px,2.2vw,15px)!important;line-height:1.3;text-align:left}
.stApp.stApp.stApp .stMain [class*="st-key-agent"] button strong{font-size:clamp(11px,2.7vw,19px)}
.stApp.stApp.stApp .stMain [class*="st-key-agent"] button::after{font-size:1.2rem;margin:auto 0 0 auto}
.stApp.stApp.stApp .stMain [class*="st-key-risk"] summary{padding:.5rem .3rem!important}
.stApp.stApp.stApp .stMain [class*="st-key-risk"] summary p{font-size:clamp(9px,2.2vw,15px)!important;line-height:1.2}

/* dashboard: one column, KPI tiles two by two */
.stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity){flex-direction:column!important;flex-wrap:nowrap!important;gap:.6rem!important}
.stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity)>[data-testid="stColumn"],.stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity)>[data-testid="stColumn"]>[data-testid="stVerticalBlock"]{display:contents!important}
.stApp .stMain [data-testid="stElementContainer"]:has(.insight){order:1}
.stApp.stApp.stApp .stMain .kpis{display:grid!important;grid-template-columns:1fr 1fr;gap:.6rem;height:auto!important}
.stApp.stApp.stApp .stMain .kpi{min-height:5rem!important;min-width:0}
.stApp.stApp.stApp .stMain .kpi.spark{display:flex!important}
.stApp .kpi.spark small{display:block}
.stApp .kpi.spark svg{width:34%;margin-left:auto;align-self:flex-end}

.stApp.stApp.stApp .stMain .panel{display:grid!important;grid-template-columns:1fr 1fr;column-gap:.5rem;align-content:start}
.stApp .panel>:is(h4,.mute){grid-column:1}
.stApp.stApp.stApp .panel .radarbox{grid-column:1;margin:0 auto;max-width:260px}
.stApp.stApp.stApp .panel .zones{grid-column:2;grid-row:1/span 3;flex-direction:column;justify-content:center;gap:0}
.stApp.stApp.stApp .panel .zones div{display:flex;align-items:center;gap:.35rem;text-align:left;border-radius:0;padding:.55rem .4rem}
.stApp.stApp.stApp .panel .zones div::before{content:"●";color:var(--c)}
.stApp.stApp.stApp .panel .zones span{flex:1;font-size:clamp(.7rem,2.3vw,1rem)}
.stApp.stApp.stApp .panel .zones small{order:1;font-size:.72rem}
.stApp.stApp.stApp .panel .zones b{order:2;font-size:.72rem!important;color:#fff!important}

.stApp.stApp.stApp .stMain .st-key-activity{display:grid!important;grid-template-columns:1fr 10rem;align-items:center}
.stApp .st-key-activity>:nth-child(n+3){grid-column:1/-1}
.stApp.stApp.stApp .stMain .sysbox{display:grid!important;grid-template-columns:1fr 1fr;gap:.6rem}
.stApp .sysbox h4{grid-column:1/-1}
.stApp .sysbox .sysrow{min-width:0}

/* compact: less height, nothing hidden */
.stApp.stApp.stApp .stMain [data-testid="stVerticalBlock"]{gap:.45rem!important}
.stApp.stApp.stApp .stMain :is(h1,h2,h3,h4){padding:.15rem 0!important;margin:0!important}
.stApp.stApp.stApp .stMain .section{margin:0!important;padding:0!important}
.stApp.stApp.stApp .portal{height:110px!important}
.stApp.stApp.stApp .stMain [data-testid="stFileUploaderDropzone"]{padding:.6rem!important;min-height:0!important}
.stApp.stApp.stApp .stMain [class*="st-key-agent"] button{min-height:clamp(105px,19vw,150px)!important}

.stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity){display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:stretch}
.stApp [data-testid="stHorizontalBlock"]:has(.st-key-activity) [data-testid="stElementContainer"]:has(.kpis,.panel,.sysbox,.insight){grid-column:1/-1}
.stApp.stApp.stApp .stMain .kpis{grid-template-columns:repeat(3,minmax(0,1fr));gap:.4rem}
.stApp.stApp.stApp .stMain .kpi{min-height:4rem!important;padding:.4rem!important;gap:.35rem}
.stApp.stApp.stApp .stMain :is(.st-key-activity,.st-key-recent,.panel,.sysbox,.insight){padding:.6rem!important}
.stApp.stApp.stApp .stMain .sysbox{gap:.4rem}
.stApp.stApp.stApp .stMain .empty{min-height:0!important;padding:.3rem!important}
}
@media(max-width:600px){
.stApp.stApp.stApp .stMain .kpi em{display:none}
.stApp.stApp.stApp .stMain .kpi{font-size:.72rem}
.stApp.stApp.stApp .stMain .st-key-activity{grid-template-columns:1fr}
.stApp .stMain :is(.st-key-activity,.st-key-recent){font-size:.75rem;min-width:0}
}
@media(max-width:600px){
/* phones: two agent cards across, icon above text, words never split */
html body .stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has([class*="st-key-agent"])>[data-testid="stColumn"]{flex:1 1 calc(50% - 1.4vw)!important}
html body .stApp .stMain [data-testid="stHorizontalBlock"]:has([class*="st-key-agent"])::after{display:none}
html body .stApp.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"][class*="st-key-agent"] button{min-height:8.5rem!important;height:100%!important}
html body .stApp.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"][class*="st-key-agent"] button div,html body .stApp.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"][class*="st-key-agent"] button>span{display:flex!important;flex-direction:column!important;align-items:flex-start!important;justify-content:flex-start!important;width:100%!important;margin:0!important;gap:.25rem}
html body .stApp.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"][class*="st-key-agent"] button p{display:block!important;width:100%;font-size:.8rem!important;line-height:1.35!important;overflow-wrap:normal!important;word-break:normal!important;letter-spacing:0!important}
html body .stApp.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"][class*="st-key-agent"] button p strong{font-size:.95rem!important}
html body .stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has([class*="st-key-risk"])>[data-testid="stColumn"]{flex:1 1 calc(50% - 1.4vw)!important}
html body .stApp .stMain [data-testid="stHorizontalBlock"]:has([class*="st-key-risk"])::after{display:none}
html body .stApp.stApp.stApp .stMain [class*="st-key-risk"] summary p{font-size:.8rem!important;overflow-wrap:normal!important}
/* activity and recent reviews one below the other */
html body .stApp.stApp.stApp .stMain [data-testid="stHorizontalBlock"]:has(.st-key-activity){grid-template-columns:minmax(0,1fr)!important}
/* system rows: one full-width line each */
html body .stApp.stApp.stApp .stMain .sysbox{display:flex!important;flex-direction:column!important}
html body .stApp.stApp.stApp .stMain .sysbox .sysrow{display:flex!important;flex-direction:row!important;align-items:center;width:100%!important;min-height:3rem!important;gap:.6rem}
html body .stApp.stApp.stApp .stMain .sysbox .sysrow>div{flex:1;min-width:0;overflow-wrap:normal!important}
html body .stApp.stApp.stApp .stMain .sysbox .sysrow em{flex:none}
.stApp.stApp.stApp .st-key-topbar [data-testid="stColumn"]:first-child{padding-left:60px}
.stApp .mbrand{font-size:1.35rem}
html body .stApp.stApp.stApp .stMain [class*="st-key-agent"][class*="st-key-agent"][class*="st-key-agent"] [data-testid="stIconMaterial"]{position:static!important;transform:none!important;translate:none!important;margin:0!important;font-size:1.6rem!important;align-self:flex-start!important}
html body .stApp.stApp.stApp.stApp .stMain .kpis{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;grid-auto-rows:auto!important}
html body .stApp.stApp.stApp.stApp .stMain .kpis .kpi{width:auto!important;margin:0!important}
html body .stApp.stApp.stApp.stApp .stMain .kpis .kpi b{font-size:1.5rem!important}
html body .stApp.stApp.stApp.stApp .stMain .kpis .kpi.spark{grid-column:1/-1}
}
@media(max-width:1180px),(max-width:1366px) and (pointer:coarse){
/* stop blocks sliding over each other */
html body .stApp.stApp .stMain [data-testid="stMarkdownContainer"]{margin-bottom:0!important}
html body .stApp.stApp .stMain :is(.ticker,.section,.mcrumb){margin-top:0!important;margin-bottom:0!important}
}

/* command centre behind the two review animations */
.stApp [data-testid="stHorizontalBlock"]:has(.holo){align-items:stretch}
.stApp .holo,.stApp [data-testid="stHorizontalBlock"]:has(.holo) .globebox{position:relative;isolation:isolate;overflow:hidden;margin:.6rem 0;min-height:100%;box-sizing:border-box;
 background:radial-gradient(circle at 15% 15%,#2ee6f01f,transparent 45%),radial-gradient(circle at 85% 85%,#9d6bff24,transparent 48%),#040b18;box-shadow:inset 0 0 40px #0008}
.stApp .holo::before,.stApp .globebox::before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;background:linear-gradient(#4ff0ff99,#4ff0ff99) 8px 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) 8px 8px no-repeat/1px 18px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px top 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px top 8px no-repeat/1px 18px,linear-gradient(#4ff0ff99,#4ff0ff99) 8px bottom 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) 8px bottom 8px no-repeat/1px 18px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px bottom 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px bottom 8px no-repeat/1px 18px,url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27140%27%20height%3D%27120%27%3E%3Cg%20fill%3D%27none%27%20stroke%3D%27%2335d8ff%27%20stroke-opacity%3D%27.13%27%3E%3Cpath%20d%3D%27M0%2030H40L58%2048H100M120%200V35L105%2050V90M0%20100H30L50%2080H75M140%20120H100L85%20105%27/%3E%3C/g%3E%3Cg%20fill%3D%27%239d6bff%27%20fill-opacity%3D%27.35%27%3E%3Ccircle%20cx%3D%27100%27%20cy%3D%2748%27%20r%3D%272.5%27/%3E%3Ccircle%20cx%3D%27105%27%20cy%3D%2790%27%20r%3D%272.5%27/%3E%3Ccircle%20cx%3D%2775%27%20cy%3D%2780%27%20r%3D%272.5%27/%3E%3C/g%3E%3C/svg%3E")}
.stApp .globebox::before{background:linear-gradient(#4ff0ff99,#4ff0ff99) 8px 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) 8px 8px no-repeat/1px 18px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px top 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px top 8px no-repeat/1px 18px,linear-gradient(#4ff0ff99,#4ff0ff99) 8px bottom 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) 8px bottom 8px no-repeat/1px 18px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px bottom 8px no-repeat/18px 1px,linear-gradient(#4ff0ff99,#4ff0ff99) right 8px bottom 8px no-repeat/1px 18px,repeating-radial-gradient(circle at 50% 55%,transparent 0 46px,#4ff0ff1a 47px 48px),url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27140%27%20height%3D%27120%27%3E%3Cg%20fill%3D%27none%27%20stroke%3D%27%2335d8ff%27%20stroke-opacity%3D%27.13%27%3E%3Cpath%20d%3D%27M0%2030H40L58%2048H100M120%200V35L105%2050V90M0%20100H30L50%2080H75M140%20120H100L85%20105%27/%3E%3C/g%3E%3Cg%20fill%3D%27%239d6bff%27%20fill-opacity%3D%27.35%27%3E%3Ccircle%20cx%3D%27100%27%20cy%3D%2748%27%20r%3D%272.5%27/%3E%3Ccircle%20cx%3D%27105%27%20cy%3D%2790%27%20r%3D%272.5%27/%3E%3Ccircle%20cx%3D%2775%27%20cy%3D%2780%27%20r%3D%272.5%27/%3E%3C/g%3E%3C/svg%3E")}
.stApp .holo::after,.stApp .globebox::after{content:"";position:absolute;inset:-200px 0 0;z-index:-1;pointer-events:none;background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27200%27%20height%3D%27200%27%3E%3Ccircle%20cx%3D%2720%27%20cy%3D%2730%27%20r%3D%271.3%27%20fill%3D%27%234ff0ff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%2790%27%20cy%3D%27140%27%20r%3D%271%27%20fill%3D%27%23b28bff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%27150%27%20cy%3D%2760%27%20r%3D%271.5%27%20fill%3D%27%234ff0ff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%2760%27%20cy%3D%27100%27%20r%3D%271%27%20fill%3D%27%23b28bff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%27175%27%20cy%3D%27165%27%20r%3D%271%27%20fill%3D%27%234ff0ff%27%20fill-opacity%3D%27.45%27/%3E%3C/svg%3E");animation:fxrise 24s linear infinite}
.stApp .holo b::after{content:"";display:block;height:2px;margin-top:5px;background:linear-gradient(90deg,transparent,#4ff0ff,#9d6bff,transparent);animation:fxpulse 2.8s ease-in-out infinite}
@keyframes fxrise{to{transform:translateY(200px)}}@keyframes fxpulse{50%{opacity:.25}}
/* Money map and Performance backdrops */
.stApp [role="tabpanel"]:has(.fx-money),.stApp [role="tabpanel"]:has(.fx-perf){position:relative;isolation:isolate;overflow:clip}
.stApp [role="tabpanel"]:has(.fx-money)::before,.stApp [role="tabpanel"]:has(.fx-perf)::before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;
 background-image:linear-gradient(#35d8ff0e 1px,transparent 1px),linear-gradient(90deg,#35d8ff0e 1px,transparent 1px);background-size:36px 36px}
.stApp [role="tabpanel"]:has(.fx-money)::before{background-image:url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27600%27%20height%3D%27180%27%3E%3Cpath%20d%3D%27M0%2090H90L140%2040H260L310%20120H420L470%2070H600%27%20fill%3D%27none%27%20stroke%3D%27%23e8bd63%27%20stroke-opacity%3D%27.22%27%20stroke-width%3D%271.5%27/%3E%3Cg%20fill%3D%27%23ffd57a%27%20fill-opacity%3D%27.55%27%3E%3Ccircle%20cx%3D%2790%27%20cy%3D%2790%27%20r%3D%273%27/%3E%3Ccircle%20cx%3D%27140%27%20cy%3D%2740%27%20r%3D%273%27/%3E%3Ccircle%20cx%3D%27310%27%20cy%3D%27120%27%20r%3D%273%27/%3E%3Ccircle%20cx%3D%27470%27%20cy%3D%2770%27%20r%3D%273%27/%3E%3C/g%3E%3Cstyle%3E%40media%28prefers-reduced-motion%3Areduce%29%7B.m%7Bdisplay%3Anone%7D%7D%3C/style%3E%3Ccircle%20class%3D%27m%27%20r%3D%272.5%27%20fill%3D%27%234ff0ff%27%3E%3CanimateMotion%20dur%3D%2714s%27%20repeatCount%3D%27indefinite%27%20path%3D%27M0%2090H90L140%2040H260L310%20120H420L470%2070H600%27/%3E%3C/circle%3E%3C/svg%3E"),linear-gradient(#e8bd630e 1px,transparent 1px),linear-gradient(90deg,#35d8ff0c 1px,transparent 1px);background-size:600px 180px,36px 36px,36px 36px}
.stApp [role="tabpanel"]:has(.fx-money)::after,.stApp [role="tabpanel"]:has(.fx-perf)::after{content:"";position:absolute;inset:-200px 0 0;z-index:-1;pointer-events:none;opacity:.55;background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27200%27%20height%3D%27200%27%3E%3Ccircle%20cx%3D%2720%27%20cy%3D%2730%27%20r%3D%271.3%27%20fill%3D%27%234ff0ff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%2790%27%20cy%3D%27140%27%20r%3D%271%27%20fill%3D%27%23b28bff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%27150%27%20cy%3D%2760%27%20r%3D%271.5%27%20fill%3D%27%234ff0ff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%2760%27%20cy%3D%27100%27%20r%3D%271%27%20fill%3D%27%23b28bff%27%20fill-opacity%3D%27.45%27/%3E%3Ccircle%20cx%3D%27175%27%20cy%3D%27165%27%20r%3D%271%27%20fill%3D%27%234ff0ff%27%20fill-opacity%3D%27.45%27/%3E%3C/svg%3E");animation:fxrise 30s linear infinite}
.stApp [role="tabpanel"]:has(.fx-money) [data-testid="stVegaLiteChart"]{filter:drop-shadow(0 0 4px #e8bd6366)}
.stApp [role="tabpanel"]:has(.fx-perf) [data-testid="stVegaLiteChart"]{filter:drop-shadow(0 0 4px #4ff0ff55)}
.stApp [role="tabpanel"]:has(.fx-money) .card{border-bottom:2px solid #e8bd6388;box-shadow:0 0 12px #2ee6f022}
.stApp [role="tabpanel"]:has(.fx-perf) .card{position:relative;animation:fxin .5s ease-out backwards}
.stApp [role="tabpanel"]:has(.fx-perf) .card::after{content:"";position:absolute;top:8px;right:8px;width:18px;height:18px;border-radius:50%;pointer-events:none;
 background:conic-gradient(#4ff0ffaa,#9d6bff66,transparent 75%);-webkit-mask:radial-gradient(circle,transparent 55%,#000 58%);mask:radial-gradient(circle,transparent 55%,#000 58%);animation:fxspin 6s linear infinite}
@keyframes fxin{from{opacity:0;transform:translateY(6px)}}@keyframes fxspin{to{transform:rotate(1turn)}}
/* lighter rendering: idle background while agents run, no blur on touch devices */
.stApp:has(.holo) .bgfx *{animation-play-state:paused!important}
@media(hover:none){.stApp *{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}}
@media(max-width:640px){.stApp .holo,.stApp [data-testid="stHorizontalBlock"]:has(.holo) .globebox{min-height:0;margin:.2rem 0}}
@media(prefers-reduced-motion:reduce){.stApp .holo::after,.stApp .globebox::after,.stApp .holo b::after,.stApp [role="tabpanel"]::after,.stApp [role="tabpanel"] .card,.stApp [role="tabpanel"] .card::after{animation:none!important}}
</style>"""


# ---- Extra effects + slow motion ----
SLOW = 0.36  # speed of every animation and transition: 1 = normal, smaller = slower

WOW_CSS = """<style>
@property --wa{syntax:"<angle>";inherits:false;initial-value:0deg}
.stApp .stMain :is(.kpi,.panel,.sysbox,.insight,.st-key-activity,.st-key-recent,[data-testid="stExpander"],[data-testid="stForm"]){position:relative}
/* rainbow light running around every box border */
.stApp.stApp .stMain :is(.kpi,.panel,.sysbox,.insight,.st-key-activity,.st-key-recent,[data-testid="stExpander"],[data-testid="stForm"])::before{
 content:"";display:block;position:absolute;inset:-1px;padding:2px;border-radius:inherit;pointer-events:none;z-index:3;
 background:conic-gradient(from var(--wa),transparent 0 8%,#00f6ff 18%,#8b6bff 25%,transparent 34% 56%,#ff2bd6 68%,#ffd57a 75%,transparent 84%);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;
 animation:wowspin 3s linear infinite}
@keyframes wowspin{to{--wa:360deg}}
/* glow that follows the mouse */
#wow-glow{position:fixed;left:0;top:0;width:420px;height:420px;margin:-210px;border-radius:50%;pointer-events:none;z-index:999980;
 background:radial-gradient(circle,#35e6ff30,#9d4dff1c 40%,transparent 68%);mix-blend-mode:screen;transition:translate .35s ease-out}
/* shockwave and sparks on click */
.wow-ring,.wow-spark{position:fixed;pointer-events:none;z-index:999985;border-radius:50%}
.wow-ring{width:20px;height:20px;margin:-10px;border:2px solid #00f6ff;box-shadow:0 0 18px #00f6ff,inset 0 0 12px #ff2bd6;animation:wowring .6s ease-out forwards}
.wow-spark{width:6px;height:6px;margin:-3px;background:var(--c);box-shadow:0 0 10px 2px var(--c);animation:wowspark .55s ease-out forwards}
@keyframes wowring{to{scale:9;opacity:0}}
@keyframes wowspark{to{translate:var(--x) var(--y);scale:0;opacity:0}}
@media(hover:none){#wow-glow{display:none}}
@media(prefers-reduced-motion:reduce){.stApp.stApp .stMain *::before{animation:none!important}#wow-glow,.wow-ring,.wow-spark{display:none}}
</style>"""

WOW_JS = """<script>
(() => {
  if (window.__wow) return;
  window.__wow = true;
  const SPEED = __SLOW__;
  // slow down every running animation and transition, also inside same-site frames
  const slow = () => {
    const docs = [document];
    document.querySelectorAll("iframe").forEach(f => {
      try { if (f.contentDocument) docs.push(f.contentDocument); } catch (e) {}
    });
    docs.forEach(d => d.getAnimations().forEach(a => {
      // loops run 20% calmer; hover and click transitions finish 20% sooner
      const rate = a.transitionProperty ? 0.5625 : SPEED;
      if (a.playbackRate !== rate) a.playbackRate = rate;
    }));
    requestAnimationFrame(slow);
  };
  slow();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const add = (cls, x, y) => {
    const el = document.createElement("div");
    el.className = cls;
    el.style.left = x + "px";
    el.style.top = y + "px";
    document.body.appendChild(el);
    return el;
  };
})();
</script>""".replace("__SLOW__", str(SLOW))

# ---- More colour + features ----
WOW_CSS += """<style>
.stApp.stApp .stMain :is(.kpi,.panel,.sysbox,.insight,.st-key-activity,.st-key-recent,[data-testid="stExpander"],[data-testid="stForm"])::before{
 background:conic-gradient(from var(--wa),var(--w1,#00f6ff),var(--w2,#8b6bff),var(--w3,#ff2bd6),var(--w4,#ffd57a),var(--w1,#00f6ff))}
/* flowing colour on headings and buttons */
.stApp .stMain :is(h1,h2,h3){background:linear-gradient(90deg,var(--w1,#00f6ff),var(--w2,#8b6bff),var(--w3,#ff2bd6),var(--w4,#ffd57a),var(--w1,#00f6ff)) 0 0/300% 100%;
 -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:wowflow 5s linear infinite}
@keyframes wowflow{to{background-position:300% 0}}
.stApp .stMain :is(.stButton,.stDownloadButton,[data-testid="stFormSubmitButton"]) button:hover{animation:wowpulse 1.2s ease-in-out infinite alternate}
@keyframes wowpulse{from{box-shadow:0 0 8px var(--w1,#00f6ff)}to{box-shadow:0 0 26px var(--w3,#ff2bd6),0 0 44px var(--w2,#8b6bff)}}
#wow-sky{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:999970;mix-blend-mode:screen}
#wow-bar{position:fixed;top:0;left:0;height:4px;width:0;z-index:999999;pointer-events:none;
 background:linear-gradient(90deg,var(--w1,#00f6ff),var(--w2,#8b6bff),var(--w3,#ff2bd6),var(--w4,#ffd57a));box-shadow:0 0 14px var(--w3,#ff2bd6)}
@media(prefers-reduced-motion:reduce){.stApp .stMain :is(h1,h2,h3,button){animation:none!important}#wow-sky{display:none}}
</style>"""

WOW_JS += """<script>
(() => {
  if (window.__wow2 || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  window.__wow2 = true;
  const themes = [["#00f6ff","#8b6bff","#ff2bd6","#ffd57a"], ["#39ff88","#00e0c6","#b6ff3b","#00a2ff"],
                  ["#ff5f1f","#ff2e63","#ffd300","#ff8ac6"], ["#4d7cff","#b44dff","#35e6ff","#f5f7ff"]];
  const theme = 0, on = true;
  const paint = () => themes[theme].forEach((c, i) => document.documentElement.style.setProperty("--w" + (i + 1), c));
  paint();
  const make = (tag, id, parent = document.body) => {
    const el = document.createElement(tag);
    el.id = id;
    parent.appendChild(el);
    return el;
  };
  const bar = make("div", "wow-bar");
  let scroller = null;
  // soft light ripple inside the pressed button or tab
  addEventListener("pointerdown", e => {
    const b = on && e.target.closest("button,[role=tab]");
    if (!b) return;
    const r = b.getBoundingClientRect(), box = make("div", ""), light = make("i", "", box);
    box.className = "wow-ripple";
    box.style.cssText = `left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px;border-radius:${getComputedStyle(b).borderRadius}`;
    const size = 2.2 * Math.hypot(r.width, r.height);
    light.style.cssText = `left:${e.clientX - r.left - size / 2}px;top:${e.clientY - r.top - size / 2}px;width:${size}px;height:${size}px`;
    setTimeout(() => box.remove(), 2000);
  }, {passive: true});
  // scroll progress bar
  document.addEventListener("scroll", e => {
    const s = e.target === document ? document.documentElement : e.target;
    if (s.clientHeight < innerHeight * .6) return;
    scroller = s;
    bar.style.width = 100 * s.scrollTop / Math.max(1, s.scrollHeight - s.clientHeight) + "%";
  }, true);
})();
</script>"""

# ---- Overview colours (matched to the design picture, layout not touched) ----
def _neon(where, colour):
    return f"{where}{{--a:{colour};--w1:{colour};--w2:{colour};--w3:{colour};--w4:{colour}}}"

_R = "html body .stApp.stApp.stApp.stApp.stApp"
_O = _R + ":has(.st-key-banner) .stMain"  # Overview page only
_CARD = ("border:1.5px solid var(--a)!important;border-radius:14px!important;clip-path:none!important;"
         "background:linear-gradient(155deg,color-mix(in srgb,var(--a) 46%,#0a0c2a),#090b26 55%,color-mix(in srgb,var(--a) 34%,#0a0c2a))!important;"
         "box-shadow:0 0 16px color-mix(in srgb,var(--a) 60%,transparent),inset 0 0 22px color-mix(in srgb,var(--a) 28%,transparent)!important")
_colours = [(".st-key-agent0", "#1fe08f"), (".st-key-agent1", "#b44dff"), (".st-key-agent2", "#ffc21f"), (".st-key-agent3", "#19b8ff"),
            (".st-key-risk0", "#ff2e74"), (".st-key-risk1", "#ffc21f"), (".st-key-risk2", "#a855ff"), (".st-key-risk3", "#1fe08f"),
            (".kpi:nth-child(1)", "#19d3ff"), (".kpi:nth-child(2)", "#24f58a"), (".kpi:nth-child(3)", "#ff3da6"),
            (".kpi:nth-child(4)", "#19d3ff"), (".kpi.spark", "#8b5cff"), (".panel", "#a23cff"), (".st-key-activity", "#8b5cff"),
            (".insight", "#d63cff"), (".st-key-recent", "#8b5cff"), (".sysbox", "#c04cff")]
WOW_CSS += "<style>" + "".join(_neon(f"{_O} {w}", c) for w, c in _colours) + f"""
{_R} [data-testid="stApp"],{_R}:has(.st-key-banner),{_R}:has(.st-key-banner) [data-testid="stAppViewContainer"]{{
 background-color:#070826!important;background-image:radial-gradient(ellipse at 85% 0,#3b1376aa,transparent 45%),radial-gradient(ellipse at 30% 100%,#10327faa,transparent 50%),radial-gradient(ellipse at 100% 90%,#5a107088,transparent 40%)!important}}
{_O} :is(.kpi,.panel,.st-key-activity,.st-key-recent,.sysbox,.insight,[class*="st-key-agent"] button,[class*="st-key-risk"] [data-testid="stExpander"]){{{_CARD}}}
{_O} [class*="st-key-risk"] [data-testid="stExpander"] :is(details,summary){{background:transparent!important;border:0!important}}
{_O} .kpi b{{color:var(--a)!important;text-shadow:0 0 12px var(--a)!important}}
{_O} .kpi em{{color:var(--a)!important;background:transparent!important;text-shadow:0 0 10px var(--a)}}
{_O} [class*="st-key-agent"] [data-testid="stIconMaterial"]{{color:var(--a)!important;filter:drop-shadow(0 0 6px var(--a))}}
{_O} :is(.panel h4,.st-key-activity h4,.sysbox h4,.section h4){{background:none!important;-webkit-text-fill-color:currentColor!important;animation:none!important;color:#fff!important}}
{_O} :is(.panel,.st-key-activity) h4{{color:#ffe14d!important}}
{_O} .risklabel{{color:#e9e6ff!important;background:none!important;-webkit-text-fill-color:currentColor!important}}
{_O} .insight b{{color:#ffe14d!important}}
{_O} .zones div:nth-child(1){{--c:#ff3d7f!important}}
{_O} .zones div:nth-child(2){{--c:#ffd21f!important}}
{_O} .zones div:nth-child(3){{--c:#24f58a!important}}
{_O} .zones div{{border:1.5px solid var(--c)!important;background:color-mix(in srgb,var(--c) 24%,#0a0c2a)!important;box-shadow:0 0 12px color-mix(in srgb,var(--c) 55%,transparent)}}
{_O} .sysrow{{background:#10123a!important;border:1px solid #6a5cff66!important;border-radius:12px}}
{_O} .st-key-recent button{{border-color:#8b5cff!important;background:#140f3d!important}}
/* sidebar */
{_R} [data-testid="stSidebar"],{_R} [data-testid="stSidebarContent"]{{background:linear-gradient(180deg,#0b0a2e,#120c3c 55%,#0a1238)!important}}
{_R} [data-testid="stSidebar"] [data-testid="stExpander"]{{border:1.5px solid #6c4dff!important;border-radius:12px!important;background:#12103a!important;box-shadow:0 0 12px #6c4dff55!important}}
</style>"""

WOW_CSS += f"""<style>
{_O} .kpis .kpi.kpi b{{color:var(--a)!important;-webkit-text-fill-color:var(--a)!important}}
{_R} [data-testid="stSidebar"] :is([role="tab"][aria-selected="true"],[role="radiogroup"] label:has(input:checked),button[kind="primary"]){{
 border:2px solid transparent!important;border-radius:12px!important;box-shadow:0 0 16px #ff3df288!important;
 background:linear-gradient(#24104f,#24104f) padding-box,linear-gradient(90deg,#ff3df2,#19d3ff) border-box!important}}
{_R} [data-testid="stSidebar"] :is([role="tab"][aria-selected="true"],[role="radiogroup"] label:has(input:checked),button[kind="primary"]) *{{color:#ffe14d!important;-webkit-text-fill-color:#ffe14d!important}}
{_R} [data-testid="stSidebar"] [class*="status"]{{border-color:#6c4dff!important;background:#12103a!important}}
</style>"""

# ---- Shorter Overview boxes on laptop / desktop (change --h to make the bottom row taller or shorter) ----
WOW_CSS += f"""<style>
@media(min-width:1181px) and (min-height:500px){{
{_O}{{--h:clamp(390px,62vh,440px);overflow-x:hidden!important}}
{_O} [class*="st-key-risk"] [data-testid="stExpander"]{{min-height:0!important}}
{_O} [class*="st-key-risk"] [data-testid="stExpander"] summary{{min-height:0!important;height:auto!important;padding-block:.7rem!important}}
{_O} .kpis .kpi.kpi{{height:calc((var(--h) - 1.8rem)/4)!important;min-height:0!important;padding-block:.1rem!important}}
{_O} .kpis .kpi b{{font-size:1.7rem!important;line-height:1.1!important}}
{_O} .panel.panel{{height:var(--h)!important;overflow:hidden!important;display:flex;flex-direction:column;padding:.7rem!important}}
{_O} .panel .radarbox{{flex:1 1 0!important;height:0!important;min-height:0!important}}
{_O} .panel .zones{{flex:none}}
{_O} .zones b{{font-size:1.7rem!important}}
{_O} [data-testid="stColumn"]:is(:has(.st-key-activity),:has(.st-key-recent))>[data-testid="stVerticalBlock"]{{height:var(--h)!important;gap:.6rem!important}}
{_O} .st-key-activity.st-key-activity{{flex:1 1 0!important;height:auto!important;overflow:hidden!important;padding:.6rem!important;gap:.4rem!important}}
{_O} .st-key-activity img{{height:calc(var(--h) - 265px)!important}}
{_O} .st-key-activity .empty.fill{{min-height:0!important}}
{_O} .st-key-activity [data-testid="stElementContainer"]:has(h4){{flex:none!important;min-height:1.9rem!important}}
{_O} .st-key-activity h4.h4{{line-height:1.6!important}}
{_O} .st-key-activity [data-testid="stElementContainer"] h4{{line-height:1.6!important;overflow:visible!important}}
{_O} .insight.insight{{height:150px!important;overflow:hidden!important;padding:.55rem .8rem!important}}
{_O} .st-key-recent.st-key-recent{{min-height:0!important;height:185px!important;overflow:hidden!important;padding:.4rem!important}}
{_O} .mc{{height:54px}}
{_O} .mc .core,{_O} .mc u{{top:34px}}
{_O} .mc u{{height:22px;margin-top:-11px}}
{_O} .st-key-recent [class*="st-key-mcs"] button{{height:42px!important}}
{_O} .st-key-recent [class*="st-key-mcf"]{{top:calc(.4rem + 100px)!important}}
{_O} .st-key-recent [class*="st-key-mcf"] button{{height:28px!important}}
{_O} .sysbox.sysbox{{height:calc(var(--h) - 185px - .6rem)!important;overflow:hidden!important;padding:.4rem .6rem!important;gap:.25rem!important}}
{_O} .sysbox h4{{font-size:1rem!important}}
{_O} .sysbox .sysrow.sysrow{{min-height:0!important;flex:1 1 0;padding-block:0!important}}
}}
</style>"""

# no comets or meteor streaks (the first two come from ui/effects.py)
WOW_CSS += """<style>.stApp .fx .comet,.stApp .fx b{display:none!important}</style>"""

# calm border lights (seconds for one round, before the SLOW factor) and the click ripple
WOW_CSS += """<style>
.stApp.stApp.stApp .p::after{animation-duration:11s!important}
.stApp.stApp.stApp .st-key-cr_below [data-testid="stExpander"]::before{animation-duration:11s!important}
.stApp.stApp.stApp .stMain :is(.kpi,.panel,.sysbox,.insight,.st-key-activity,.st-key-recent,[data-testid="stExpander"],[data-testid="stForm"])::before{animation-duration:11s!important}
.wow-ripple{position:fixed;overflow:hidden;pointer-events:none;z-index:999985}
.wow-ripple i{position:absolute;border-radius:50%;background:radial-gradient(circle,#ffffff38,#8fb8ff24 45%,transparent 70%);animation:wowripple .5s ease-out forwards}
@keyframes wowripple{from{scale:0}to{scale:1;opacity:0}}
</style>"""

# ---- Brighter Overview: two-colour panels over a vivid backdrop ----
_PAIRS = [("portal-card", "#2f5bff", "#d61fd0"), ("snap-strip", "#6a2bff", "#0090c8"), ("snap-agreements", "#00b8ff", "#4f46ff"),
          ("snap-issues", "#ff2e74", "#ff7a1f"), ("snap-compliance", "#00d97e", "#009fc2"), ("snap-exposure", "#ffac00", "#ff4d4d"),
          ("snap-offers", "#b44dff", "#ff3da6"), ("xray-panel", "#0096ff", "#8a2bff"), ("universe-panel", "#7b2bff", "#00b3b8"),
          ("risk-panel", "#ff2e93", "#6a2bff"), ("insights-panel", "#ff8a1f", "#c01fd6"), ("recent-panel", "#00b894", "#3d5bff")]
_Y = _R + " .stMain"
WOW_CSS += "<style>" + "".join(
    f"{_Y} .{n}.{n}{{background-color:#140f45!important;border:1.5px solid {a}!important;box-shadow:0 0 18px {a}88!important;"
    f"background-image:linear-gradient(140deg,{a}b0,{b}40 50%,{b}a8)!important}}" for n, a, b in _PAIRS) + f"""
{_Y} .insight-card.insight-card{{filter:saturate(1.5) brightness(1.2)}}
{_R}:has(.portal-card),{_R}:has(.portal-card) [data-testid="stAppViewContainer"]{{
 background-color:#1a0b4a!important;background-image:radial-gradient(ellipse at 90% 0,#ff2bd699,transparent 45%),radial-gradient(ellipse at 15% 20%,#00c8ff77,transparent 45%),radial-gradient(ellipse at 20% 100%,#00e68a66,transparent 45%),radial-gradient(ellipse at 90% 95%,#ff8a1f77,transparent 45%)!important}}
</style>"""

# one <style> block: a second one on the same line makes Streamlit print the CSS as text
WOW_CSS = WOW_CSS.replace("</style><style>", "\n")
