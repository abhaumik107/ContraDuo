"""Styles and helpers that nothing calls. Kept so no code is lost."""
from retriever import ROOT
from ui.common import html
import base64

FX = """<style>
.stApp{background:radial-gradient(900px 500px at 8% -5%,#ffc53140,transparent 60%),radial-gradient(800px 500px at 100% 15%,#a97bff38,transparent 60%),radial-gradient(900px 600px at 50% 110%,#ffe27a28,transparent 60%),#0e0e0c;background-attachment:fixed}
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;background-image:linear-gradient(#f7f4ec0d 1px,transparent 1px),linear-gradient(90deg,#f7f4ec0d 1px,transparent 1px);background-size:44px 44px}
header[data-testid="stHeader"]{background:transparent}
.hero{position:relative;overflow:hidden;min-height:250px;padding:34px 36px;border:1px solid #ffc53166;border-radius:22px;background:linear-gradient(120deg,#22201dcc,#292723cc 55%,#1f1e1bcc);box-shadow:0 0 45px #ffc53133}
.hero h1{font-size:3.2rem;line-height:1.1;background:linear-gradient(90deg,#f7f4ec,#f7f4ec,#f7f4ec);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{max-width:30rem;font-size:1.05rem;color:#f7f4ec;margin-top:10px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:14px 0}
.tile,.card{transition:transform .2s,box-shadow .2s}
.tile{padding:16px;border-radius:14px;border:1px solid var(--c);background:linear-gradient(160deg,color-mix(in srgb,var(--c) 22%,transparent),#1c1b18 70%)}
.tile strong{display:block;color:var(--c);font-size:1.05rem;margin-bottom:4px}
.tile:hover,.card:hover{transform:translateY(-4px);box-shadow:0 8px 30px #a97bff55}
.card{border-top:3px solid var(--c);background:linear-gradient(160deg,color-mix(in srgb,var(--c) 18%,#1e1d1a),#1c1b18)}
.card b{color:var(--c);font-size:2rem}
[role="tab"]{padding:8px 16px;border-radius:10px 10px 0 0}
[role="tab"][aria-selected="true"]{background:linear-gradient(135deg,#ffc53155,#a97bff55)}
.stButton button,.stDownloadButton button{background:linear-gradient(90deg,#ffc531,#a97bff);color:#fff;border:0}
.stButton button:hover,.stDownloadButton button:hover{box-shadow:0 0 22px #a97bffaa;color:#fff}
.stButton button:disabled{opacity:.45}
[data-testid="stFileUploaderDropzone"]{border:2px dashed #ffe27a;background:#1f1d1a;min-height:130px}
.step{background:#1c1b18cc;padding:10px;border-radius:0 0 10px 10px}
.step.Running{box-shadow:0 0 20px #ffc53188}
@media(max-width:700px){.hero h1{font-size:2.3rem}}
@media(prefers-reduced-motion:reduce){.tile,.card{transition:none}}
</style>"""

TILES = [("#ffe27a", "Hybrid RAG", "Keyword and meaning search over the legal playbook."),
         ("#ffc531", "Negotiation agent", "Scores each selected clause and drafts safer wording."),
         ("#a97bff", "Independent critic", "Challenges each draft, with up to two revisions."),
         ("#2dffb3", "You decide", "Edit, approve or reject before the redline is exported.")]

# Year-2200 layer: neon type and holographic panels
FX2 = """<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&display=swap');
.stApp{background-color:#070706}
h1,h2,h3,.tile strong,.card b,[role="tab"]{font-family:'Cormorant Garamond',Georgia,serif!important}
h2,h3{color:#f7f4ec;text-shadow:0 0 14px #ffe27a88}
.hero{min-height:330px;padding-top:70px;border-color:#ffe27a;box-shadow:0 0 60px #ffe27a44,inset 0 0 80px #a97bff44}
.hero h1{font-size:4rem;letter-spacing:.06em;filter:drop-shadow(0 0 18px #f7f4ec)}
.hero::after{content:"";position:absolute;left:0;right:0;height:90px;top:-90px;background:linear-gradient(transparent,#ffe27a33,transparent);animation:scan 5s linear infinite}
@keyframes scan{to{top:100%}}
.ticker{overflow:hidden;white-space:nowrap;margin:12px 0;padding:8px 0;border-block:1px solid #ffe27a55;color:#ffe27a;font-family:'Cormorant Garamond',Georgia,serif;font-size:.8rem}
.ticker div{display:inline-block;animation:run 22s linear infinite}.ticker span{margin-right:48px}
@keyframes run{to{transform:translateX(-50%)}}
.tile,.card{backdrop-filter:blur(10px);clip-path:polygon(16px 0,100% 0,100% calc(100% - 16px),calc(100% - 16px) 100%,0 100%,0 16px)}
.tile:hover,.card:hover{filter:brightness(1.35)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#1b1a17,#1f1d1a 60%,#0f0e0d);box-shadow:4px 0 30px #a97bff55}
[data-testid="stExpander"],[data-testid="stAlert"]{border:1px solid #ffe27a55;border-radius:14px;box-shadow:0 0 18px #ffe27a22;backdrop-filter:blur(8px)}
[data-testid="stVegaLiteChart"]{background:#171614cc;border:1px solid #f7f4ec66;border-radius:14px;padding:10px}
[data-baseweb="select"]>div,textarea,.doc{background:#151412e6!important;box-shadow:0 0 14px #ffc53144}
[role="progressbar"] div div{background:linear-gradient(90deg,#ffe27a,#f7f4ec,#f7f4ec)!important}
.stButton button,.stDownloadButton button{font-family:'Cormorant Garamond',Georgia,serif;box-shadow:0 0 14px #ffc53188}
@media(max-width:700px){.hero h1{font-size:2.2rem}}
@media(prefers-reduced-motion:reduce){.hero::after,.ticker div{animation:none}}
</style>"""

# A holographic contract being scanned, with risk-coloured clause lines
SCAN = ('<div class="sheet">' + "".join(f'<i style="width:{w}%;background:{c}"></i>' for w, c in
        [(55, "#ffe27a"), (90, "#5f584a"), (80, "#ff4d6d"), (95, "#5f584a"), (70, "#ff8a1f"), (88, "#5f584a"), (60, "#2dffb3")])
        + '<u></u></div>')

SHEET = """<style>
.sheet{position:absolute;right:50px;top:35px;width:200px;height:260px;padding:22px 18px;border:1px solid #ffe27a;border-radius:10px;background:#1c1b18cc;box-shadow:0 0 40px #ffe27a55;transform:perspective(700px) rotateY(-18deg);overflow:hidden}
.sheet i{display:block;height:9px;margin-bottom:21px;border-radius:5px}
.sheet u{position:absolute;left:0;right:0;top:0;height:3px;background:#ffe27a;box-shadow:0 0 22px 9px #ffe27a77;animation:read 3.5s ease-in-out infinite alternate}
@keyframes read{to{top:98%}}
@media(max-width:700px){.sheet{display:none}}
@media(prefers-reduced-motion:reduce){.sheet u{animation:none}}
</style>"""

# Transparent background art: scales of justice over a contract page
ART = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 400' fill='none' stroke='#f7f4ec' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'>"
       "<path d='M90 40h160l60 60v260H90zM250 40v60h60' stroke-opacity='.5'/><path d='M125 120h90M125 320h150M125 345h100' stroke-opacity='.5'/>"
       "<path d='M200 140v150M155 290h90M120 170h160'/><circle cx='200' cy='140' r='10'/>"
       "<path d='M120 170l-35 70h70zM280 170l-35 70h70z'/><path d='M85 240q35 35 70 0M245 240q35 35 70 0'/></svg>")

GLASS = """<style>
.stApp{background:radial-gradient(circle at 12% 22%,#a97bffaa 0 70px,transparent 170px),radial-gradient(circle at 88% 12%,#ffc531aa 0 90px,transparent 230px),radial-gradient(circle at 72% 78%,#ffd45488 0 80px,transparent 220px),radial-gradient(circle at 25% 92%,#a97bffaa 0 100px,transparent 260px),#141311;background-attachment:fixed}
.stApp::before{content:none}
.stApp::after{content:"";position:fixed;inset:0;pointer-events:none;opacity:.13;background:url("data:image/svg+xml,__ART__") right 4% center/min(46vw,560px) no-repeat}
.tile,.card,[data-testid="stExpander"],[data-testid="stSidebar"]{background:linear-gradient(145deg,#ffffff1f,#ffffff08)!important;backdrop-filter:blur(18px);border:1px solid #ffffff30}
.tile,.card{clip-path:none;border-radius:20px}
.tile{border-bottom:3px solid var(--c)}.card{border-top:3px solid var(--c)}
.stButton button,.stDownloadButton button{border-radius:999px;padding-inline:26px;background:linear-gradient(90deg,#ffc531,#a97bff,#ffd454)}
.gauge{width:96px;height:96px;margin:8px auto 0;border-radius:50%;display:grid;place-items:center;background:conic-gradient(#ffc531,var(--c) calc(var(--v)*1%),#ffffff1c 0);box-shadow:0 0 28px #a97bff88}
.gauge b{display:grid;place-items:center;width:74px;height:74px;border-radius:50%;background:#211f1c;font-size:1.2rem}
</style>"""

# Solid panels (easier to read) and tiles that flip on hover
SOLID = """<style>
.card,[data-testid="stExpander"],[data-testid="stSidebar"],[data-testid="stAlert"],[data-testid="stVegaLiteChart"]{background:linear-gradient(145deg,#2c2a26f5,#191815f5)!important}
.stApp::after{opacity:.28}
.flip{perspective:900px;height:130px}
.flip>div{position:relative;height:100%;transform-style:preserve-3d;transition:transform .6s}
.flip:hover>div,.flip:focus>div{transform:rotateY(180deg)}
.face{position:absolute;inset:0;display:grid;place-items:center;text-align:center;padding:14px;border-radius:20px;backface-visibility:hidden;border:2px solid var(--c);background:#201e1b;box-shadow:0 0 24px color-mix(in srgb,var(--c) 55%,transparent)}
.face strong{color:var(--c);font:800 1.1rem 'Cormorant Garamond',Georgia,serif}
.face.back{transform:rotateY(180deg);background:linear-gradient(135deg,#2c2a26,#201e1b)}
@media(prefers-reduced-motion:reduce){.flip>div{transition:none}}
</style>"""

def photo():
    """Use background.jpg / .png / .webp from the project folder, if there is one."""
    for ext, kind in (("jpg", "jpeg"), ("png", "png"), ("webp", "webp")):
        f = ROOT / f"background.{ext}"
        if f.exists():
            data = base64.b64encode(f.read_bytes()).decode()
            html(f'<style>.stApp{{background:linear-gradient(#14131199,#141311cc),url("data:image/{kind};base64,{data}") center/cover fixed}}'
                 '.stApp::after{display:none}</style>')
            return

# Neon motion, risk meter and highlighted watch words
CRAZY = """<style>
@property --a{syntax:'<angle>';inherits:false;initial-value:0deg}
.hero{border:3px solid transparent!important;background:linear-gradient(120deg,#1e1d1a,#2c2a26) padding-box,conic-gradient(from var(--a),#ffe27a,#f7f4ec,#f7f4ec,#ffc531,#ffe27a) border-box!important;animation:spinborder 5s linear infinite}
@keyframes spinborder{to{--a:360deg}}
.hero h1{animation:glitch 4s steps(1) infinite}
@keyframes glitch{92%{text-shadow:5px 0 #f7f4ec,-5px 0 #ffe27a;transform:skewX(-8deg)}95%{text-shadow:-4px 0 #f7f4ec,4px 0 #ffe27a;transform:skewX(6deg)}98%{text-shadow:none;transform:none}}
.hero p{overflow:hidden;animation:type 2.5s steps(50) both}
@keyframes type{from{max-width:0;white-space:nowrap}to{max-width:30rem}}
.card{position:relative;overflow:hidden}
.card::after{content:"";position:absolute;top:0;bottom:0;width:45%;left:-60%;transform:skewX(-20deg);background:linear-gradient(90deg,transparent,#ffffff30,transparent);animation:shine 4s ease-in-out infinite}
@keyframes shine{60%,100%{left:130%}}
.step.Running{animation:blink 1s ease-in-out infinite alternate}
@keyframes blink{to{box-shadow:0 0 30px #ffe27a;transform:translateY(-5px)}}
.meter{display:flex;gap:4px;margin:6px 0 10px}.meter i{flex:1;height:12px;border-radius:3px;background:#ffffff1c;transform:skewX(-20deg)}
.doc mark{background:#ff4d6d40;color:inherit;border-bottom:2px solid #ff4d6d;border-radius:3px;box-shadow:0 0 12px #ff4d6d66}
@media(prefers-reduced-motion:reduce){.hero,.hero h1,.hero p,.card::after,.step.Running{animation:none}}
</style>"""
