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
from ui.effects import FX_CSS, FX_JS
import retriever as store
import streamlit as st

# Overview motion effects: one script, installed once per browser tab
ALIVE_JS = r"""<script>
(() => {
if (window.__alive || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
window.__alive = true;
const css = document.createElement("style");
css.textContent = `
.al-line{position:absolute;height:2px;background:#2ee6f0;box-shadow:0 0 8px 2px #2ee6f0;transition:left .35s,width .35s;pointer-events:none;z-index:4}
.nb .u-node{animation:none!important}
.nb>.c,.nb .portal-img{transition:translate .25s ease-out}
.nb .rdr .bl{stroke:#fff;stroke-width:.7}
section[data-testid="stSidebar"]::after{content:"";position:absolute;left:12%;right:12%;bottom:14px;height:70px;border-radius:50%;pointer-events:none;mix-blend-mode:screen;
 background:radial-gradient(closest-side,#b13cff88,#2ee6f033 55%,transparent);animation:alP 3.2s ease-in-out infinite alternate}
@keyframes alP{from{opacity:.35;transform:scale(.88)}to{opacity:.9;transform:scale(1.08)}}`;
document.head.append(css);

let mx = -1e4, my = -1e4, tab = null, last = null;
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
  nb.querySelectorAll(".snap-val:not([data-al])").forEach(v => { v.dataset.al = 1; countUp(v); });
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
  // hero: parallax and faint ripples, kept on the artwork side, away from the headline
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
    g.restore();
  }
  // contract x-ray: brackets lock on to one clause at a time
  const rows = [...nb.querySelectorAll(":scope>.c")].filter(e => e.querySelector("small") && !e.querySelector(".snap-val")).map(box);
  if (rows.length) {
    const r = rows[Math.floor(s / 1.6) % rows.length], k = (8 - 6 * Math.min(1, (s % 1.6) * 3)) * u, n = 11 * u;
    g.strokeStyle = "#8ff8ff"; g.lineWidth = 2 * u;
    [[r.x - k, r.y - k, 1, 1], [r.x + r.w + k, r.y - k, -1, 1], [r.x - k, r.y + r.h + k, 1, -1], [r.x + r.w + k, r.y + r.h + k, -1, -1]]
      .forEach(([x, y, a, c]) => { g.beginPath(); g.moveTo(x + a * n, y); g.lineTo(x, y); g.lineTo(x, y + c * n); g.stroke(); });
  }
  // universe: each node circles on its own, energy follows its link
  (nb.querySelector(".univ-svg")?.nodes || []).forEach(({line, body, dot, end: [x, y], i}) => {
    const a = s * (.7 + i * .13) * (i % 2 ? -1 : 1) + i, dx = Math.cos(a) * 7, dy = Math.sin(a) * 5, p = (s * .12 + i * .17) % 1;
    body.setAttribute("transform", `translate(${dx} ${dy})`);
    line.setAttribute("d", `M198 158L${x + dx} ${y + dy}`);
    dot.setAttribute("cx", 198 + (x + dx - 198) * p); dot.setAttribute("cy", 158 + (y + dy - 158) * p);
  });
  // radar polygon: its size follows the real High / Medium / Low counts
  const r = nb.querySelector(".rdr svg");
  if (r?.poly) { const max = Math.max(...r.n, 1);
    r.poly.setAttribute("points", r.n.map((n, i) => { const a = -Math.PI / 2 + i * 2.094, d = (18 + 60 * n / max) * (1 + .06 * Math.sin(s * 2 + i * 2));
      return `${Math.cos(a) * d},${Math.sin(a) * d}`; }).join(" ")); }
  // insights: sliding underline, and cards fade in on a tab switch
  const on = [...nb.querySelectorAll(":scope>.pill")].find(e => TABS.includes(e.textContent.trim()));
  if (on) {
    const b = box(on); let line = nb.querySelector(".al-line");
    if (!line) { line = document.createElement("div"); line.className = "al-line"; nb.append(line);
      if (last) { line.style.left = last[0] + "%"; line.style.width = last[1] + "%"; line.offsetWidth; } }
    last = [b.x / W * 100, b.w / W * 100];
    line.style.left = last[0] + "%"; line.style.width = last[1] + "%"; line.style.top = b.y + b.h + 2 * u + "px";
    const name = on.textContent.trim();
    if (tab && tab !== name) nb.querySelectorAll(".insight-card").forEach(c =>
      c.animate([{opacity: 0}, {opacity: 1}], {duration: 200, id: "pagefade"}));
    tab = name;
  }
  // magnetic cards lean towards the cursor
  nb.querySelectorAll(":scope>.c").forEach(c => { if (c.offsetWidth > 300 * u) return;
    const x = mx - o.left - c.offsetLeft - c.offsetWidth / 2, y = my - o.top - c.offsetTop - c.offsetHeight / 2;
    c.style.translate = Math.abs(x) < c.offsetWidth / 2 && Math.abs(y) < c.offsetHeight / 2 ? `${x * .05}px ${y * .09}px` : "0px 0px"; });
}
requestAnimationFrame(frame);
})();
</script>"""

# Every page opens at the top, Back returns to the previous page, and a few motion effects
NAV_JS = r"""<script>
(() => {
if (window.__cdnav) return;
window.__cdnav = true;
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const tabs = () => [...document.querySelectorAll('.st-key-nav [data-testid="stTab"]')];
let cur = null, want = null, until = 0;
const toTop = () => { scrollTo(0, 0); document.querySelectorAll('.stMain, [data-testid="stAppViewContainer"]').forEach(e => e.scrollTop = 0); };
const enter = () => calm || document.querySelector(".stMainBlockContainer")?.animate(
  [{opacity: 0, transform: "translateY(24px) scale(.98)"}, {opacity: 1, transform: "none"}], {duration: 380, easing: "ease-out"});
addEventListener("popstate", e => {
  const name = e.state && e.state.cdnav, tab = tabs().find(t => t.textContent === name);
  if (tab) { want = name; until = Date.now() + 6000; tab.click(); }
});
const seen = new WeakSet();
const reveal = new IntersectionObserver(list => list.forEach(x => {
  if (!x.isIntersecting) return;
  reveal.unobserve(x.target);
  x.target.animate([{opacity: 0, translate: "0 22px"}, {opacity: 1, translate: "0 0"}], {duration: 420, easing: "ease-out"});
}));
setInterval(() => {
  if (!calm) document.querySelectorAll(".m-card").forEach(c => { if (!seen.has(c)) { seen.add(c); reveal.observe(c); } });
  const name = tabs().find(t => t.getAttribute("aria-selected") === "true")?.textContent;
  if (!name) return;
  if (want && name !== want && Date.now() < until) return;
  if (name !== cur) {
    if (cur !== null) {
      if (name !== want) history.pushState({...history.state, cdnav: name}, "");
      toTop(); setTimeout(toTop, 400); enter();
    }
    cur = name; want = null;
  }
  if (history.state?.cdnav !== cur) history.replaceState({...history.state, cdnav: cur}, "");
}, 200);
addEventListener("pointerdown", e => {
  if (calm || !e.target.closest("button")) return;
  const dot = document.createElement("i");
  dot.style.cssText = `position:fixed;left:${e.clientX - 20}px;top:${e.clientY - 20}px;width:40px;height:40px;border-radius:50%;border:2px solid #8ff8ff;box-shadow:0 0 16px #b13cff;pointer-events:none;z-index:999999`;
  document.body.append(dot);
  dot.animate([{transform: "scale(.3)", opacity: 1}, {transform: "scale(2.6)", opacity: 0}], {duration: 500, easing: "ease-out"}).onfinish = () => dot.remove();
});
})();
</script>"""

PHONE_NAV_CSS = """<style>
.stApp .st-key-bottomnav,.stApp [data-testid="stLayoutWrapper"]:has(>.st-key-bottomnav){display:none!important}
@media(max-width:760px){
.stApp.stApp [data-testid="stLayoutWrapper"]:has(>.st-key-bottomnav){display:flex!important}
.stApp.stApp .st-key-bottomnav{display:flex!important;position:fixed;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));width:auto!important;z-index:999;padding:6px;border-radius:20px;border:1px solid #8a55ffaa;background:#0b0d33f5;box-shadow:0 0 18px #6d36ff66}
.stApp.stApp .st-key-bottomnav [data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:nowrap!important;gap:2px!important}
.stApp.stApp .st-key-bottomnav [data-testid="stColumn"]{flex:1 1 0!important;width:0!important;min-width:0!important}
.stApp.stApp.stApp .st-key-bottomnav button{width:100%!important;min-height:52px!important;padding:4px 0!important;border:0!important;border-radius:14px!important;background:transparent!important;box-shadow:none!important;color:#fff!important}
.stApp.stApp.stApp .st-key-bottomnav button[kind=primary]{background:linear-gradient(180deg,#6b2aa8,#3a1a72)!important;color:#eaa6ff!important}
.stApp.stApp .st-key-bottomnav button,.stApp.stApp .st-key-bottomnav button *:has([data-testid="stIconMaterial"]){flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:1px!important}
.stApp.stApp .st-key-bottomnav button p{font-size:11px!important;white-space:nowrap}
.stApp.stApp .st-key-bottomnav button [data-testid="stIconMaterial"]{font-size:22px!important;margin:0!important}
.stApp.stApp .st-key-bottomnav [data-testid="stPopover"] button>div>div:last-child:not(:first-child){display:none!important}
html body .stApp.stApp.stApp.stApp.stApp .stMain .block-container.block-container{padding-bottom:calc(110px + env(safe-area-inset-bottom))!important}
/* neon dock: gold active tab, raised round Discover button */
.stApp.stApp.stApp .st-key-bottomnav button{padding:4px 0!important}
.stApp.stApp.stApp .st-key-bottomnav [data-testid="stPopover"] button [aria-hidden="true"]:has([data-testid="stIconMaterial"]):last-child:not(:first-child){display:none!important}
.stApp.stApp.stApp .st-key-bottomnav button p{overflow:visible!important;text-overflow:clip!important}
.stApp.stApp.stApp .st-key-bottomnav [data-testid="stHorizontalBlock"]{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;align-items:end!important;gap:0!important}
.stApp.stApp.stApp .st-key-bottomnav [data-testid="stColumn"]{width:100%!important}
.stApp.stApp.stApp .st-key-bottomnav [data-testid="stColumn"] :is([data-testid="stVerticalBlock"],[data-testid="stLayoutWrapper"],[data-testid="stElementContainer"],[data-testid="stButton"],[data-testid="stPopover"]){width:100%!important}
.stApp.stApp.stApp .st-key-bottomnav [data-testid="stColumn"] div:has(>button),.stApp.stApp.stApp .st-key-bottomnav [data-testid="stColumn"] div:has(>div>button){display:flex!important;justify-content:center!important;width:100%!important}
.stApp.stApp.stApp .st-key-bottomnav [data-testid="stColumn"]:not(:nth-child(3)) button{width:calc(100% - 6px)!important;max-width:66px!important;min-width:0!important;margin:0 auto!important}
.stApp.stApp.stApp .st-key-bottomnav{overflow:visible!important;border:1.5px solid transparent;border-radius:26px;background:linear-gradient(180deg,#1b0f4df7,#0b0830fa) padding-box,linear-gradient(90deg,#ffb52e,#a855f7 25%,#22d3ee 50%,#d946ef 75%,#7c3aed) border-box;box-shadow:0 0 20px #8b5cf6aa,inset 0 0 18px #7c3aed55}
.stApp.stApp.stApp .st-key-bottomnav :is([data-testid="stHorizontalBlock"],[data-testid="stColumn"],[data-testid="stVerticalBlock"],[data-testid="stElementContainer"]){overflow:visible!important}
.stApp.stApp.stApp .st-key-bottomnav button[kind=primary]{background:linear-gradient(180deg,#5a3410cc,#2a1640cc)!important;color:#ffd23f!important;box-shadow:inset 0 0 0 1.5px #ffb52e,0 0 14px #ffb52e99!important;min-width:60px!important}
.stApp.stApp.stApp .st-key-bottomnav button[kind=primary] *{color:#ffd23f!important}
.stApp.stApp.stApp .st-key-bottomnav .st-key-bn_Discover button{width:74px!important;height:74px!important;min-height:74px!important;margin:-28px auto -2px!important;display:flex!important;border-radius:50%!important;border:2px solid #e879f9!important;background:radial-gradient(circle at 50% 35%,#4c1d95,#150a3d 72%)!important;box-shadow:0 0 0 4px #7c3aed55,0 0 22px #d946ef,inset 0 0 16px #a855f7!important}
.stApp.stApp.stApp .st-key-bottomnav .st-key-bn_Discover button[kind=primary]{border-color:#ffd23f!important}
.stApp.stApp.stApp .st-key-bottomnav .st-key-bn_Discover [data-testid="stIconMaterial"]{font-size:28px!important}
/* sci-fi hud dock */
.stApp.stApp.stApp.stApp .st-key-bottomnav{left:6px;right:6px;padding:8px 6px 10px!important;border:0!important;border-radius:0!important;box-shadow:none!important;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 376 78' preserveAspectRatio='none'%3E%3Cdefs%3E%3ClinearGradient id='g'%3E%3Cstop stop-color='%23ff4fd8'/%3E%3Cstop offset='.3' stop-color='%237c3aed'/%3E%3Cstop offset='.5' stop-color='%2322d3ee'/%3E%3Cstop offset='.7' stop-color='%237c3aed'/%3E%3Cstop offset='1' stop-color='%23ff4fd8'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cpath d='M22 6H354L372 24V50L354 68H250L240 74H136L126 68H22L4 50V24Z' fill='%230c0833' fill-opacity='.96' stroke='url(%23g)' stroke-width='7' stroke-opacity='.25'/%3E%3Cpath d='M22 6H354L372 24V50L354 68H250L240 74H136L126 68H22L4 50V24Z' fill='none' stroke='url(%23g)' stroke-width='2'/%3E%3Cpath d='M30 11H110M266 11H346M150 70H226' stroke='%23e879f9' stroke-width='2'/%3E%3Cpath d='M76 18V56M300 18V56' stroke='%237c3aed' stroke-opacity='.6'/%3E%3C/svg%3E") center/100% 100% no-repeat!important;filter:drop-shadow(0 0 9px #a855f7aa)}
.stApp.stApp.stApp.stApp .st-key-bottomnav button[kind=primary]{background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 66 56' preserveAspectRatio='none'%3E%3Cpath d='M14 2H52L64 16V42L52 54H14L2 42V16Z' fill='%234a2a10' fill-opacity='.85' stroke='%23ffb52e' stroke-width='2'/%3E%3Cpath d='M20 51H46' stroke='%23ffe27a' stroke-width='3'/%3E%3C/svg%3E") center/100% 100% no-repeat!important;box-shadow:none!important;border-radius:0!important;filter:drop-shadow(0 0 6px #ffb52e)}
.stApp.stApp.stApp.stApp .st-key-bottomnav button [data-testid="stIconMaterial"]{filter:drop-shadow(0 0 5px currentColor);transition:transform .2s}
.stApp.stApp.stApp.stApp .st-key-bottomnav button[kind=primary] [data-testid="stIconMaterial"]{animation:hudbob 1.8s ease-in-out infinite}
.stApp.stApp.stApp.stApp .st-key-bottomnav button:active{transform:scale(.9)}
.stApp.stApp.stApp.stApp .st-key-bottomnav .st-key-bn_Discover button{position:relative;isolation:isolate;border:0!important;background:radial-gradient(circle,#3b1580 0,#12083a 70%)!important;border-radius:50%!important;box-shadow:0 0 22px #d946ef,inset 0 0 18px #a855f7!important;filter:none}
.stApp.stApp.stApp.stApp .st-key-bn_Discover button::before{content:"";position:absolute;inset:-6px;border-radius:50%;background:conic-gradient(#ff4fd8,#7c3aed,#22d3ee,transparent 55%,#ff4fd8 70%,transparent 85%,#ff4fd8);-webkit-mask:radial-gradient(closest-side,transparent 84%,#000 86%);mask:radial-gradient(closest-side,transparent 84%,#000 86%);animation:hudspin 3.5s linear infinite}
.stApp.stApp.stApp.stApp .st-key-bn_Discover button::after{content:"";position:absolute;inset:3px;border-radius:50%;border:1.5px solid #f0abfc;pointer-events:none;animation:hudpulse 2s ease-in-out infinite}
.stApp.stApp.stApp.stApp .st-key-bn_Discover [data-testid="stIconMaterial"]{font-size:0!important;width:30px;height:30px;background:#fff;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 1C13 8 16 11 23 12C16 13 13 16 12 23C11 16 8 13 1 12C8 11 11 8 12 1Z' fill='none' stroke='black' stroke-width='1.8'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 1C13 8 16 11 23 12C16 13 13 16 12 23C11 16 8 13 1 12C8 11 11 8 12 1Z' fill='none' stroke='black' stroke-width='1.8'/%3E%3C/svg%3E") center/contain no-repeat}
@keyframes hudspin{to{rotate:360deg}}@keyframes hudpulse{50%{opacity:.25}}@keyframes hudbob{50%{translate:0 -3px}}
@media(prefers-reduced-motion:reduce){.stApp .st-key-bottomnav *,.stApp .st-key-bottomnav *::before,.stApp .st-key-bottomnav *::after{animation:none!important}}
/* the menu stays put: above every effect layer and never faded while the page reloads */
html body .stApp.stApp.stApp.stApp.stApp .st-key-bottomnav{z-index:1000002!important;visibility:visible!important}
html body .stApp :is([data-testid="stElementContainer"],[data-testid="stLayoutWrapper"],[data-testid="stVerticalBlock"])[data-stale="true"]{opacity:1!important;transition:none!important}
/* one calm night sky behind everything; only the artwork shows */
html body .stApp.stApp.stApp.stApp.stApp,html body .stApp.stApp.stApp.stApp.stApp :is([data-testid="stAppViewContainer"],.stMain){background:#07051f!important}
html body .stApp.stApp.stApp.stApp.stApp :is(#wow-sky,#wow-glow,#cf-bg,.bgfx,.fx),html body .stApp.stApp.stApp.stApp.stApp::before,html body .stApp.stApp.stApp.stApp.stApp::after,html body .stApp.stApp.stApp.stApp.stApp [data-testid="stAppViewContainer"]::before{display:none!important}
/* full width */
html body .stApp.stApp.stApp.stApp.stApp .stMain .block-container.block-container{padding-left:3px!important;padding-right:3px!important}
/* warp transition drawn over the page, under the menu */
.cd-warp{position:fixed;inset:0 0 calc(92px + env(safe-area-inset-bottom)) 0;z-index:1000001;pointer-events:none;overflow:hidden;background:repeating-linear-gradient(0deg,#22d3ee14 0 1px,transparent 1px 5px),radial-gradient(circle,#3b0f7a88,#07051fcc 70%);animation:cdfade .65s ease-out forwards}
.cd-warp::before{content:"";position:absolute;left:50%;top:45%;width:40px;height:40px;margin:-20px;border-radius:50%;border:2px solid #6fe6ff;box-shadow:0 0 24px #d946ef,inset 0 0 14px #22d3ee;animation:cdring .65s cubic-bezier(.2,.7,.3,1) forwards}
.cd-warp::after{content:"";position:absolute;left:0;right:0;top:-12%;height:12%;background:linear-gradient(transparent,#22d3ee66,#fff,#e879f988,transparent);animation:cdscan .55s linear forwards}
@keyframes cdfade{0%{opacity:0}20%{opacity:1}100%{opacity:0}}@keyframes cdring{to{transform:scale(22);opacity:0}}@keyframes cdscan{to{top:105%}}
@media(prefers-reduced-motion:reduce){.cd-warp{display:none}}
}
</style>"""


WARP_JS = """<script>
(() => {
  if (window.__cdwarp) return;
  window.__cdwarp = true;
  addEventListener("click", e => {
    if (innerWidth > 760 || !e.target.closest) return;
    // taps that change page: menu tabs (not Profile) and the Overview's buttons
    const b = e.target.closest(".st-key-bottomnav button, .st-key-phonetop button, .st-key-phonerest button");
    if (!b || b.closest('[data-testid="stPopover"]')) return;
    const w = document.createElement("div");
    w.className = "cd-warp";
    (document.querySelector(".stApp") || document.body).append(w);
    setTimeout(() => w.remove(), 700);
  }, true);
})();
</script>"""


HIDE_CLOUD_JS = """<script>
(() => {
  // Streamlit Cloud draws its badge and the creator's avatar in the page around the app, so style that page too
  const css = `[class*="viewerBadge"],[class*="profileContainer"],[class*="profilePreview"],[data-testid="appCreatorAvatar"],
    a[href*="streamlit.io/cloud"],a[href*="share.streamlit.io/user/"]{display:none!important;visibility:hidden!important;pointer-events:none!important}`;
  for (const w of [window, window.parent, window.top]) {
    try {
      const d = w.document;
      if (d.getElementById("cd-nobadge")) continue;
      const tag = d.createElement("style");
      tag.id = "cd-nobadge";
      tag.textContent = css;
      d.head.append(tag);
    } catch (e) {}  // a page from another site cannot be styled
  }
})();
</script>"""


def hide_cloud_badges():
    with st.container(key="nobadge"):
        st.html('<style>[data-testid="stLayoutWrapper"]:has(>.st-key-nobadge),.st-key-nobadge{display:none!important}</style>')
        st.html(HIDE_CLOUD_JS, unsafe_allow_javascript=True)


def bottom_nav(user, open_items):
    """Phone-only tab bar. The sidebar stays as it is."""
    st.html(PHONE_NAV_CSS)
    st.html(WARP_JS, unsafe_allow_javascript=True)
    current = st.session_state.get("nav") or TABS[0]
    with st.container(key="bottomnav"):
        cols = st.columns(5, gap="small")
        for col, (label, icon, tab, also) in zip(cols, (
                ("Home", "home", "Overview", ()), ("Library", "folder", "Library", ()),
                ("Discover", "auto_awesome", "Discover", ("Your Deal, Decoded", "Fine Print Detector", "Fairness Check", "Financial Simulator")),
                ("Insights", "bar_chart", "Performance", ()))):
            col.button(label, key=f"bn_{label}", icon=f":material/{icon}:", on_click=go, args=(tab,),
                       type="primary" if current in (tab, *also) else "secondary")
        with cols[4].popover("Profile", icon=":material/person:"):
            st.write(f"Signed in as **{user}**")
            st.markdown("**Notifications**")
            if not open_items:
                st.caption("Nothing waiting for you.")
            for i, v in open_items[:8]:
                st.button(v.get("name", "Unnamed"), key=f"bn_bell{i}", on_click=open_review, args=(i,))
            with st.expander("Help"):
                html(GUIDE)
            if st.button("Sign out", key="bn_signout"):
                sign_out()


def sign_out():
    if token := st.session_state.get("token"):
        store.end_session(token)  # the old cookie stops working
    st.session_state.clear()
    st.query_params.clear()
    st.rerun()


def shell(graph, user):
    for css in (styles.CSS, EXTRA, DASH_CSS, styles.HOLO, LAYOUT, VISUALS, FINAL):
        html(css)
    html(backdrop())
    with st.container(key="fxlayer"):
        html(SHOW_CSS)
        html(WOW_CSS)
        st.html(WOW_JS, unsafe_allow_javascript=True)
        st.html(NAV_JS, unsafe_allow_javascript=True)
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
            sign_out()
    help_panel(helper)
    bottom_nav(user, open_items)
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
