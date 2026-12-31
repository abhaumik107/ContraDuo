"""Page shell: styles, sidebar, top bar and overview header."""
from ui.dashboard import nebula_overview, theme
import ui.styles as styles
from ui.common import TABS
from ui.common import go
from ui.common import html
from ui.common import open_review
from ui.common import reviews
from ui.dashboard import GUIDE
from ui.effects import backdrop
from ui.effects import dissolve
from ui.effects import portal
from ui.effects import ticker
from ui.help_panel import help_panel
from ui.hero import hero_banner
from ui.sidebar import sidebar
from ui.theme import BG_FX
from ui.theme import COMPACT
from ui.theme import CYBER_CSS
from ui.theme import DASH_CSS
from ui.theme import DEPTH_CSS
from ui.theme import EXTRA
from ui.theme import FINAL
from ui.theme import GLASS_CSS
from ui.theme import HEAD_CSS
from ui.theme import HUD_CSS
from ui.theme import LAYOUT
from ui.theme import LUXE_CSS
from ui.theme import MOBILE
from ui.theme import ROWS_CSS
from ui.theme import SHOW_CSS
from ui.theme import TOPBAR_CSS
from ui.theme import VISUALS
from ui.theme import WOW_CSS
from ui.theme import WOW_JS
from ui.effects import FX_CSS, FX_JS, PORTAL_SECONDS, PORTAL_SKIP_JS, overview_portal
import retriever as store
import streamlit as st
import time

# Overview motion effects: one script, installed once per browser tab
ALIVE_JS = r"""<script>
(() => {
if (window.__alive || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
window.__alive = true;
const css = document.createElement("style");
css.textContent = `
@property --al-a{syntax:"${String.fromCharCode(60)}angle>";inherits:false;initial-value:0deg}
.al-edge::after{content:"";position:absolute;inset:-1px;border-radius:inherit;padding:2px;pointer-events:none;
 background:conic-gradient(from var(--al-a),transparent 70%,#2ee6f0,#ff4fd8,transparent);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:alA 3.5s linear infinite}
@keyframes alA{to{--al-a:360deg}}
.al-line{position:absolute;height:2px;background:#2ee6f0;box-shadow:0 0 8px 2px #2ee6f0;transition:left .35s,width .35s;pointer-events:none;z-index:4}
.nb .u-node{animation:none!important}
.nb>.c,.nb .portal-img{transition:translate .25s ease-out}
.nb .rdr .bl{stroke:#fff;stroke-width:.7}
[data-testid="stSidebar"] button[kind="primary"],[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]{position:relative}
[data-testid="stSidebar"] button[kind="primary"]::after,[data-testid="stSidebar"] [data-testid="stBaseButton-primary"]::after{content:"";position:absolute;inset:-2px;border-radius:inherit;padding:2px;pointer-events:none;
 background:conic-gradient(from var(--al-a),transparent 65%,#2ee6f0,#fff,transparent);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:alA 3s linear infinite}
section[data-testid="stSidebar"]::after{content:"";position:absolute;left:12%;right:12%;bottom:14px;height:70px;border-radius:50%;pointer-events:none;mix-blend-mode:screen;
 background:radial-gradient(closest-side,#b13cff88,#2ee6f033 55%,transparent);animation:alP 3.2s ease-in-out infinite alternate}
@keyframes alP{from{opacity:.35;transform:scale(.88)}to{opacity:.9;transform:scale(1.08)}}`;
document.head.append(css);

let mx = -1e4, my = -1e4, tab = null, last = null, bits = [];
addEventListener("mousemove", e => { mx = e.clientX; my = e.clientY; });
const TABS = ["Key Takeaways", "Risk Trends", "Clause Patterns", "Recommendations"];
const NS = "http://www.w3.org/2000/svg";
const svg = (tag, at) => { const n = document.createElementNS(NS, tag); for (const k in at) n.setAttribute(k, at[k]); return n; };

function countUp(el) {
  const text = el.textContent, m = text.match(/^(\D*)([\d,.]+)(.*)$/);
  if (!m) return;
  const end = parseFloat(m[2].replace(/,/g, "")), dp = (m[2].split(".")[1] || "").length, t0 = performance.now();
  const step = t => { const p = Math.min(1, (t - t0) / 1100);
    el.textContent = p < 1 ? m[1] + (end * (1 - (1 - p) ** 3)).toFixed(dp) + m[3] : text;
    if (p < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}

function setup(nb) {
  nb.querySelectorAll(".snap-val:not([data-al])").forEach(v => {
    v.dataset.al = 1; const top = v.closest(".nb>div").style.top;
    [...nb.querySelectorAll(":scope>.c")].filter(c => c.style.top === top).forEach(c => c.classList.add("al-edge")); countUp(v); });
  const u = nb.querySelector(".univ-svg");
  if (u && !u.dataset.al) {
    u.dataset.al = 1;
    u.querySelectorAll("circle>animateMotion").forEach(a => a.parentNode.remove());
    u.nodes = [...u.querySelectorAll("g.u-node")].map((wrap, i) => {
      const line = wrap.querySelector("path"), end = line.getAttribute("d").split("L")[1].split(/[ ,]+/).map(Number);
      const body = svg("g", {}); [...line.parentNode.children].filter(c => c !== line).forEach(c => body.append(c));
      line.parentNode.append(body);
      const dot = svg("circle", {r: 2.8, fill: line.getAttribute("stroke")}); wrap.before(dot);
      return {line, body, dot, end, i};
    });
  }
  const r = nb.querySelector(".rdr svg");
  if (r && !r.dataset.al) {
    r.dataset.al = 1;
    r.n = ["#ff4f8b", "#ffd23f", "#2ef2b0"].map(c => r.querySelectorAll(`.bl[fill="${c}"]`).length);
    r.poly = svg("polygon", {fill: "#d35cff", "fill-opacity": .25, stroke: "#f3c8ff", "stroke-width": 1.2});
    r.querySelector(".sweep").before(r.poly);
  }
}

function frame(t) {
  requestAnimationFrame(frame);
  const nb = document.querySelector(".nb");
  if (!nb || !nb.offsetWidth) return;
  setup(nb);
  let cv = nb.querySelector("canvas.al");
  if (!cv) { cv = document.createElement("canvas"); cv.className = "al";
    cv.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:4"; nb.append(cv); }
  const W = nb.offsetWidth, H = nb.offsetHeight, o = nb.getBoundingClientRect(), u = W / 1260, s = t / 1000;
  if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  const g = cv.getContext("2d"); g.clearRect(0, 0, W, H); g.globalCompositeOperation = "lighter";
  const box = e => { const b = e.getBoundingClientRect(); return {x: b.left - o.left, y: b.top - o.top, w: b.width, h: b.height}; };
  const jag = (pts, col) => { g.strokeStyle = col; g.lineWidth = 1.2 * u; g.shadowColor = col; g.shadowBlur = 9 * u; g.beginPath();
    pts.forEach(([x, y], i) => g[i ? "lineTo" : "moveTo"](x + (Math.random() - .5) * 5 * u, y + (Math.random() - .5) * 5 * u)); g.stroke(); g.shadowBlur = 0; };

  // hero: parallax, faint ripples, beams and arcs, kept on the artwork side, away from the headline
  const hero = nb.querySelector(".portal-card");
  if (hero) {
    const b = box(hero), img = hero.querySelector(".portal-img"), cx = b.x + b.w * .68, cy = b.y + b.h * .52;
    const inside = mx > o.left + b.x && mx < o.left + b.x + b.w && my > o.top + b.y && my < o.top + b.y + b.h;
    img.style.scale = "1.04";
    img.style.translate = inside ? `${-(mx - o.left - b.x - b.w / 2) / 70}px ${-(my - o.top - b.y - b.h / 2) / 40}px` : "0px 0px";
    g.save(); g.beginPath(); g.rect(b.x, b.y, b.w, b.h); g.clip();
    for (let i = 0; i < 3; i++) { const p = (s / 4 + i / 3) % 1;
      g.strokeStyle = `rgba(120,200,255,${.22 * (1 - p)})`; g.lineWidth = 2 * u; g.beginPath();
      for (let a = 0; a <= 6.3; a += .15) { const k = 1 + .04 * Math.sin(a * 7 + s * 3);
        g.lineTo(cx + Math.cos(a) * (50 + 130 * p) * u * k, cy + Math.sin(a) * (40 + 80 * p) * u * k); }
      g.stroke(); }
    [-80, 0, 80].forEach((dx, i) => { const x = cx + dx * u, grad = g.createLinearGradient(0, b.y + b.h, 0, b.y);
      grad.addColorStop(0, `rgba(${i == 1 ? "46,230,240" : "196,92,255"},${.14 + .06 * Math.sin(s * 2 + i)})`); grad.addColorStop(1, "transparent");
      g.fillStyle = grad; g.fillRect(x - 9 * u, b.y, 18 * u, b.h); });
    for (let i = 0; i < 2; i++) { const a = s * (i ? -1.1 : .8) + i * 3;
      jag([...Array(8)].map((_, k) => [cx + Math.cos(a + k * .09) * 92 * u, cy + Math.sin(a + k * .09) * 80 * u]), i ? "#ff4fd8" : "#2ee6f0"); }
    g.restore();
  }
  // a spark running round the edge of the large panels
  [...nb.querySelectorAll(":scope>.c")].map(box).filter(b => b.w > 350 * u && b.h > 150 * u).forEach((b, i) => {
    const per = 2 * (b.w + b.h), at = d => { d %= per;
      return d < b.w ? [b.x + d, b.y] : d < b.w + b.h ? [b.x + b.w, b.y + d - b.w] :
        d < 2 * b.w + b.h ? [b.x + b.w - (d - b.w - b.h), b.y + b.h] : [b.x, b.y + b.h - (d - 2 * b.w - b.h)]; };
    jag([...Array(7)].map((_, k) => at(s * 170 * u + i * 300 + k * 7 * u)), "#9d8bff");
  });
  // contract x-ray: scan beam, then brackets lock on to one clause at a time
  const rows = [...nb.querySelectorAll(":scope>.c")].filter(e => e.querySelector("small") && !e.querySelector(".snap-val")).map(box);
  if (rows.length) {
    const top = rows[0].y, end = rows.at(-1).y + rows.at(-1).h, left = rows[0].x - 150 * u, right = rows[0].x + rows[0].w;
    const y = top + (end - top) * ((s / 3.5) % 1);
    const grad = g.createLinearGradient(0, y - 24 * u, 0, y);
    grad.addColorStop(0, "transparent"); grad.addColorStop(1, "rgba(46,230,240,.22)");
    g.fillStyle = grad; g.fillRect(left, y - 24 * u, right - left, 24 * u);
    g.fillStyle = "#8ff8ff"; g.fillRect(left, y, right - left, 1.5 * u);
    const r = rows[Math.floor(s / 1.6) % rows.length], k = (8 - 6 * Math.min(1, (s % 1.6) * 3)) * u, n = 11 * u;
    g.strokeStyle = "#8ff8ff"; g.lineWidth = 2 * u;
    [[r.x - k, r.y - k, 1, 1], [r.x + r.w + k, r.y - k, -1, 1], [r.x - k, r.y + r.h + k, 1, -1], [r.x + r.w + k, r.y + r.h + k, -1, -1]]
      .forEach(([x, y, a, c]) => { g.beginPath(); g.moveTo(x + a * n, y); g.lineTo(x, y); g.lineTo(x, y + c * n); g.stroke(); });
  }
  // universe: each node circles on its own, energy follows its link
  (nb.querySelector(".univ-svg")?.nodes || []).forEach(({line, body, dot, end: [x, y], i}) => {
    const a = s * (.7 + i * .13) * (i % 2 ? -1 : 1) + i, dx = Math.cos(a) * 7, dy = Math.sin(a) * 5, p = (s * .35 + i * .17) % 1;
    body.setAttribute("transform", `translate(${dx} ${dy})`);
    line.setAttribute("d", `M198 158L${x + dx} ${y + dy}`);
    dot.setAttribute("cx", 198 + (x + dx - 198) * p); dot.setAttribute("cy", 158 + (y + dy - 158) * p);
  });
  // radar polygon: its size follows the real High / Medium / Low counts
  const r = nb.querySelector(".rdr svg");
  if (r?.poly) { const max = Math.max(...r.n, 1);
    r.poly.setAttribute("points", r.n.map((n, i) => { const a = -Math.PI / 2 + i * 2.094, d = (18 + 60 * n / max) * (1 + .06 * Math.sin(s * 2 + i * 2));
      return `${Math.cos(a) * d},${Math.sin(a) * d}`; }).join(" ")); }
  // insights: sliding underline, and cards rebuild from particles on a tab switch
  const on = [...nb.querySelectorAll(":scope>.pill")].find(e => TABS.includes(e.textContent.trim()));
  if (on) {
    const b = box(on); let line = nb.querySelector(".al-line");
    if (!line) { line = document.createElement("div"); line.className = "al-line"; nb.append(line);
      if (last) { line.style.left = last[0] + "%"; line.style.width = last[1] + "%"; line.offsetWidth; } }
    last = [b.x / W * 100, b.w / W * 100];
    line.style.left = last[0] + "%"; line.style.width = last[1] + "%"; line.style.top = b.y + b.h + 2 * u + "px";
    const name = on.textContent.trim();
    if (tab && tab !== name) nb.querySelectorAll(".insight-card").forEach(c => { const q = box(c);
      c.animate([{opacity: 0, filter: "blur(6px)"}, {opacity: 1, filter: "none"}], {duration: 650});
      for (let i = 0; i < 45; i++) { const x = q.x + Math.random() * q.w, y = q.y + Math.random() * q.h;
        bits.push({x, y, dx: (Math.random() - .5) * 90 * u, dy: (Math.random() - .5) * 90 * u, t}); } });
    tab = name;
  }
  bits = bits.filter(p => t - p.t < 650);
  bits.forEach(p => { const k = 1 - (t - p.t) / 650; g.fillStyle = `rgba(143,248,255,${1 - k})`;
    g.fillRect(p.x + p.dx * k, p.y + p.dy * k, 2.5 * u, 2.5 * u); });
  // magnetic cards lean towards the cursor
  nb.querySelectorAll(":scope>.c").forEach(c => { if (c.offsetWidth > 300 * u) return;
    const x = mx - o.left - c.offsetLeft - c.offsetWidth / 2, y = my - o.top - c.offsetTop - c.offsetHeight / 2;
    c.style.translate = Math.abs(x) < c.offsetWidth / 2 && Math.abs(y) < c.offsetHeight / 2 ? `${x * .05}px ${y * .09}px` : "0px 0px"; });
}
requestAnimationFrame(frame);
})();
</script>"""

def shell(graph, user):
    tab = st.session_state.get("nav", TABS[0])
    changed = st.session_state.get("seen_tab", tab) != tab
    st.session_state["seen_tab"] = tab
    if changed:
        st.session_state["bursts"] = st.session_state.get("bursts", 0) + 1
        st.session_state["portal_at"] = time.time() if tab == "Overview" else 0
    # the portal goes first, so the dashboard is never seen before it
    with st.container(key="fxportal"):
        # kept through any quick rerun, so it is not cut off half way
        if tab == "Overview" and time.time() - st.session_state.get("portal_at", 0) < PORTAL_SECONDS:
            html(overview_portal(st.session_state["bursts"]))
            st.html(PORTAL_SKIP_JS, unsafe_allow_javascript=True)
    for css in (styles.CSS, EXTRA, DASH_CSS, styles.HOLO, LAYOUT, VISUALS, FINAL):
        html(css)
    html(backdrop())
    with st.container(key="fxlayer"):
        html(SHOW_CSS)
        html(WOW_CSS)
        st.html(WOW_JS, unsafe_allow_javascript=True)
        if changed:
            html(dissolve(st.session_state["bursts"]))
    past = reviews(graph, user)
    sidebar()
    with st.container(key="topbar"):
        brand, bell, me, helper = st.columns([9, .8, .8, .8], vertical_alignment="center")
    brand.markdown('<div class="mbrand"><b class="tri">ContraDuo</b></div>', unsafe_allow_html=True)
    open_items = [(i, v) for i, v, _ in past if not v.get("docx")]
    with bell.popover("🔔"):
        st.write("Unfinished reviews" if open_items else "Nothing waiting for you.")
        for i, v in open_items[:8]:
            st.button(v.get("name", "Unnamed"), key=f"bell{i}", on_click=open_review, args=(i,))
    with me.popover(user[:2].upper()):
        st.write(f"Signed in as **{user}**")
        if st.button("Sign out"):
            if token := st.session_state.get("token"):
                store.end_session(token)  # the old cookie stops working
            st.session_state.clear()
            st.query_params.clear()
            st.rerun()
    help_panel(helper)
    # Streamlit's invisible header lies over the top of the page and was swallowing clicks
    html('<style>header[data-testid="stHeader"],header[data-testid="stHeader"] *{pointer-events:none!important}'
         'header [data-testid="stExpandSidebarButton"],header [data-testid="stExpandSidebarButton"] *{pointer-events:auto!important}</style>')
    if st.session_state.get("nav", TABS[0]) == "Overview":
        # bell and profile sit on the banner's right edge, so the banner starts at the top
        html('<style>.stApp .stMain .block-container{padding-top:.4rem!important}'
             '[data-testid="stMain"] [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"]>style:first-child){position:absolute}'
             '@media(min-width:901px){.stApp .st-key-topbar{position:absolute;top:1.4rem;right:.3rem;width:46px!important;z-index:20}'
             '.stApp .stMain .st-key-banner{width:calc(100% - 50px)!important;margin-left:0!important;margin-right:auto!important;align-self:flex-start!important}'
             '.st-key-topbar [data-testid="stHorizontalBlock"]{flex-direction:column;gap:.5rem}'
             '.st-key-topbar [data-testid="stColumn"]{width:100%!important;min-width:0!important;flex:none!important}'
             '.st-key-topbar [data-testid="stColumn"]:first-child{display:none}}</style>')
    html(TOPBAR_CSS)
    if st.session_state.get("nav", TABS[0]) != "Overview":  # bell and profile belong to Overview only
        html('<style>.stApp .stMain .st-key-topbar{display:none!important}</style>')
    if open_items:  # count badge on the bell
        html('<style>.stApp.stApp .st-key-topbar [data-testid="stColumn"]:nth-child(2) button::after{content:"%d";position:absolute;'
             'top:-6px;right:-6px;box-sizing:border-box;min-width:21px;height:21px;padding:0 4px;border-radius:999px;font:800 11px/1 system-ui;display:flex;align-items:center;justify-content:center;'
             'color:#fff;background:#ff4f6d;border:2px solid #07142b;box-shadow:0 0 10px #ff4f6d}</style>' % min(len(open_items), 99))
    top_area = st.container()
    theme()  # last, so it wins over the older layers
    if st.session_state.get("nav", TABS[0]) == "Overview":
        with top_area:
            nebula_overview(past)
            st.html(ALIVE_JS, unsafe_allow_javascript=True)
    return past
