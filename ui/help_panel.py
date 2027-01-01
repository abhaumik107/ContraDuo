"""The ? help popover: a hands-on tour of every tool, then a short guide.

Practice boxes use the built-in sample rental agreement. Nothing is saved or sent to an AI model.
Where a real tool needs AI, the box shows a fixed result marked "Example".
"""
import re
from html import escape

from analysis.checklist import check
from llm_config import find_names, mask
from ui.common import go, html
import streamlit as st

# Sidebar sections and their accent colours
START, UNDERSTAND, MONEY, AI, MANAGE = (("Start", "#38c8ff"), ("Understand your agreement", "#2ee6c8"),
                                        ("Money & decisions", "#ffd23f"), ("AI workspace", "#c77dff"), ("Manage", "#ff6fb8"))
RENTAL = "Flat rental (role: Client)"

def sample():
    from views.samples import SAMPLES  # imported late: views imports ui
    text = SAMPLES[RENTAL]
    return text, [x.strip() for x in re.split(r"\n(?=\d+\. )", text)]

def facts():
    from views.tools import deal_facts
    return deal_facts(sample()[1], "Licensee")

def note(text, colour="#38c8ff"):
    html(f'<div class="say" style="--k:{colour}">{text}</div>')

def tiles(items):
    html('<div class="tiles">' + "".join(f'<div style="--k:{c}"><b>{v}</b><span>{k}</span></div>' for k, v, c in items) + "</div>")

def meters(items):
    html("".join(f'<div class="meter"><span>{k}</span><i><u style="width:{v}%;background:{c}"></u></i><b>{v}%</b></div>'
                 for k, v, c in items))

# ---- one small practice box per tool ----
def try_welcome():
    html('<div class="flow">' + "<em>➜</em>".join(f'<div style="--k:{c}"><b>{i}</b><span>{t}</span></div>' for i, t, c in (
        ("📤", "Add", "#38c8ff"), ("🤖", "Review", "#c77dff"), ("✅", "Decide", "#2ee6c8"), ("📥", "Export", "#ffd23f"))) + "</div>")

def try_agreements():
    from views.samples import SAMPLES
    name = st.selectbox("Pick a sample contract", list(SAMPLES), key="try_sample")
    lines = [x for x in SAMPLES[name].splitlines() if x.strip()]
    note(f"<b>{escape(lines[0].title())}</b><br>{sum(bool(re.match(r'[0-9]+[.] ', x)) for x in lines)} numbered clauses ready to review")

def try_decoded():
    f = facts()
    tiles([("Monthly fee", f"₹{f['monthly']:,.0f}", "#ffd23f"), ("Deposit", f"₹{f['deposit']:,.0f}", "#c77dff"),
           ("Points to check", len(f["found"]), "#ff6fb8")])

def try_fine_print():
    if st.toggle("🔦 Scan the sample", key="try_scan"):
        for x in facts()["found"]:
            note(f"<b>⚠️ {x['t']}</b><br>{x['m']}", "#ffd23f")
    else:
        note("Switch the scanner on to reveal the hidden terms.")

def try_fairness():
    meters([(k, v, c) for (k, v), c in zip(facts()["bars"], ("#38c8ff", "#2ee6c8", "#ffd23f", "#c77dff"))])

def try_universe():
    links = {"Lock-in": ("Security Deposit", "License Fee"), "Security Deposit": ("Lock-in",),
             "Late Payment": ("License Fee",)}
    pick = st.radio("Tap a clause", list(links), horizontal=True, key="try_clause")
    html(f'<div class="flow"><div style="--k:#2ee6c8"><b>📌</b><span>{pick}</span></div><em>↔</em>'
         + "".join(f'<div style="--k:#c77dff"><b>🔗</b><span>{x}</span></div>' for x in links[pick]) + "</div>")

def try_simulator():
    stay = st.slider("Months you stay before leaving", 1, 11, 4, key="try_months")
    paid, owed, deposit = 25000 * stay, 25000 * (11 - stay), 150000
    tiles([("Rent paid", f"₹{paid:,}", "#38c8ff"), ("Still owed", f"₹{owed:,}", "#ff6fb8"), ("Deposit lost", f"₹{deposit:,}", "#ffd23f")])
    note(f"Total: <b>₹{paid + owed + deposit:,}</b> under the sample's lock-in clause, however early you leave.", "#ffd23f")

def try_negotiation():
    if st.radio("Compare", ["Current wording", "Fairer wording"], horizontal=True, key="try_offer") == "Current wording":
        note("The Licensor may require the Licensee to vacate within <b>7 days</b> without giving any reason.", "#ff4f8b")
    else:
        note("<small>Example</small><br>Either party may end this agreement with <b>30 days'</b> written notice.", "#2ee6c8")

def try_review():
    note("<b>🔴 High risk · Entry</b><br>The Licensor may enter the flat at any time without informing the Licensee.", "#ff4f8b")
    choice = st.radio("Your decision", ["Decide later", "✅ Approve fix", "✏️ Edit", "❌ Reject"], horizontal=True, key="try_decide")
    if choice == "✏️ Edit":
        st.text_area("Your wording", "Entry only after 24 hours' notice, except in an emergency.", key="try_wording")
    elif choice != "Decide later":
        note("<small>Example</small><br>" + ("Fix accepted: entry only after 24 hours' notice." if "Approve" in choice
             else "Original wording stays."), "#2ee6c8")

def try_critic():
    if st.toggle("⚖️ Run the critic on a draft", key="try_critic"):
        note("<small>Example</small><br><b>Draft:</b> 'The Licensor may enter with reasonable notice.'<br>"
             "<b>Critic:</b> Not passed. Say how much notice, such as 24 hours.", "#ffd23f")
    else:
        note("A draft is waiting to be checked.")

def try_ask():
    answers = {"Can I leave early?": "Not without cost. The deposit is forfeited and the remaining fees are payable. <b>[Clause 4]</b>",
               "Who pays for repairs?": "You do, including structural damage and seepage. <b>[Clause 6]</b>"}
    pick = st.radio("Ask a question", list(answers), horizontal=True, index=None, key="try_question")
    note("<small>Example</small><br>" + answers[pick] if pick else "Tap a question to see an answer.")

def try_compliance():
    rows = check(sample()[1], "Lease")
    found = sum(bool(r["hits"]) for r in rows)
    tiles([("Found", found, "#2ee6c8"), ("Not found", len(rows) - found, "#ff6fb8")])
    html('<div class="chips">' + "".join(
        f'<span class="{"on" if r["hits"] else "off"}">{"✓" if r["hits"] else "✕"} {r["name"]}</span>' for r in rows) + "</div>")

def try_performance():
    note("<small>Example timings</small>")
    meters([("Read and search", 25, "#38c8ff"), ("Negotiation", 45, "#c77dff"), ("Critic", 30, "#2ee6c8")])

def try_safe_share():
    text = sample()[0].split("1. Term")[0].split("\n", 1)[1].strip()
    hide = st.toggle("🛡️ Hide personal details", key="try_mask")
    shown = mask(text, find_names(text))[0] if hide else text
    note(escape(shown), "#2ee6c8" if hide else "#ff6fb8")

def try_export():
    done = st.checkbox("I have given final approval", key="try_approved")
    st.button("📥 Download redlined PDF" if done else "🔒 Download locked", disabled=not done, key="try_download", width="stretch")
    if done:
        note("In a real review this saves your PDF report. This practice button downloads nothing.", "#2ee6c8")

# (section, icon, name as shown in the sidebar, what it does, page to open, practice box). Same order as the sidebar.
TOUR = (
    (START, "👋", "Welcome", "Four steps from contract to report. Press <b>Next</b> to try each tool.", None, try_welcome),
    (START, "📄", "Agreements", "<b>Begin here.</b> Upload a contract or pick a sample.", "New contract", try_agreements),
    (UNDERSTAND, "🗒️", "Your Deal, Decoded", "Your agreement in plain numbers.", "Your Deal, Decoded", try_decoded),
    (UNDERSTAND, "🔍", "Fine Print Detector", "Finds easy-to-miss terms.", "Fine Print Detector", try_fine_print),
    (UNDERSTAND, "⚖️", "Fairness Check", "How balanced the agreement is.", "Fairness Check", try_fairness),
    (UNDERSTAND, "🕸️", "Contract Universe", "How clauses connect to each other.", "Constellation", try_universe),
    (MONEY, "🧮", "Financial Simulator", "What leaving early really costs.", "Financial Simulator", try_simulator),
    (MONEY, "🤝", "Negotiation Agent", "Drafts fairer wording to propose.", "Negotiation Agent", try_negotiation),
    (AI, "✅", "Clause Review", "You decide on every flagged clause.", "Clause review", try_review),
    (AI, "🧐", "Independent Critic", "A second AI agent checks each draft.", "Independent Critic", try_critic),
    (AI, "💬", "Ask your contract", "Answers that point to the clause.", "Ask your contract", try_ask),
    (AI, "📋", "Compliance", "Which expected terms are there, and which are not.", "Compliance", try_compliance),
    (MANAGE, "📈", "Reports & Performance", "How long each review step took.", "Performance", try_performance),
    (MANAGE, "🛡️", "Safe Share", "Hides personal details before text goes to the AI. It can miss some.", "Safe share", try_safe_share),
    (MANAGE, "📥", "Export", "Your report unlocks after final approval.", "Export", try_export),
)

GUIDE = ('<div class="steps">' + "".join(f'<div><b>{n}</b><p><strong>{t}</strong> {d}</p></div>' for n, (t, d) in enumerate((
    ("Add", "a PDF, or JPG/PNG photos of the pages (no DOCX)."),
    ("AI reviews it:", "finds key clauses, flags risks and drafts fairer wording, which a second agent checks."),
    ("You decide:", "approve, edit or reject. Edited wording is checked again."),
    ("Explore", "money, fairness and compliance, or ask a question."),
    ("Export", "a redlined PDF and an audit file. Your original is not edited.")), 1)) + "</div>")

CSS = '''<style>
@ {width:min(44rem,94vw)!important;max-width:94vw!important;max-height:85vh;overflow-y:auto;padding:1.2rem!important}
@ button{min-height:3rem}
@ button p{font-size:1.15rem!important;font-weight:700!important}
@ summary p,@ [data-testid="stWidgetLabel"] p,@ [role="radiogroup"] p,@ [data-baseweb="select"],@ textarea{font-size:1.1rem!important}
@ [data-testid="stCaptionContainer"] p{font-size:.95rem!important}
.tour{display:flex;gap:1rem;align-items:center;padding:1rem 1.2rem;border-radius:18px;border:2px solid var(--c);
 background:linear-gradient(120deg,color-mix(in srgb,var(--c) 38%,#171458),#2a1266 70%);box-shadow:0 0 18px color-mix(in srgb,var(--c) 45%,transparent)}
.tour .ic{flex:none;width:4.6rem;height:4.6rem;border-radius:50%;display:grid;place-items:center;font-size:2.4rem;background:#0b0f33;border:3px solid var(--c)}
@ .tour small{color:var(--c);font-weight:800;font-size:.95rem}
@ .tour h4{margin:0;padding:.1rem 0;color:#fff;font-size:1.6rem!important}
@ .tour p{margin:0;color:#fff;font-size:1.1rem!important;line-height:1.4}
.dots{display:flex;gap:4px}.dots i{flex:1;height:7px;border-radius:9px;background:#ffffff26}
.st-key-tour_try{border:2px dashed #ffffff40;border-radius:16px;padding:.8rem 1rem 1.6rem;background:#ffffff08}
@ .say{border-left:6px solid var(--k);border-radius:10px;padding:.7rem .9rem;margin:.15rem 0;font-size:1.1rem;line-height:1.45;color:#fff;
 background:color-mix(in srgb,var(--k) 18%,#0f1240)}
.say small{color:var(--k);font-weight:800;text-transform:uppercase}
.tiles,.flow{display:flex;gap:.5rem;align-items:stretch;justify-content:center;flex-wrap:wrap}
.tiles>div,.flow>div{flex:1;min-width:6rem;text-align:center;border-radius:12px;padding:.6rem .4rem;border:2px solid var(--k);
 background:color-mix(in srgb,var(--k) 22%,#0f1240);color:#fff}
.tiles b{display:block;font-size:1.5rem}.tiles span{font-size:.95rem}
.flow b{display:block;font-size:1.9rem}.flow span{font-size:1rem;font-weight:700}.flow em{align-self:center;color:#fff;font-style:normal;font-size:1.3rem}
.flow>div{min-width:5rem}
.meter{display:flex;align-items:center;gap:.7rem;margin:.45rem 0;color:#fff;font-size:1.05rem}.meter span{width:13rem}
.meter i{flex:1;height:14px;border-radius:9px;background:#ffffff1f;overflow:hidden}.meter u{display:block;height:100%}
.chips{display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.5rem}.chips span{padding:.25rem .7rem;border-radius:20px;font-size:.95rem;color:#fff}
.chips .on{background:#0b6e5a}.chips .off{background:#8c1244}
@ .steps>div{display:flex;gap:.8rem;align-items:center;margin:.4rem 0}
.steps b{flex:none;width:2rem;height:2rem;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#38c8ff,#c77dff);color:#0b0f33}
@ .steps p{margin:0;font-size:1.05rem!important;line-height:1.4}
</style>'''.replace("@", '[data-testid="stPopoverBody"]:has(.tour)')

def step_to(n):
    st.session_state["tour_step"] = n

@st.fragment  # the tour redraws on its own, not the whole page
def tour():
    n = st.selectbox("Jump to a tool", range(len(TOUR)), key="tour_step",
                     format_func=lambda k: f"{TOUR[k][1]}  {TOUR[k][2]}")
    (section, colour), icon, name, text, page, practice = TOUR[n]
    html('<div class="dots">' + "".join(f'<i style="background:{TOUR[k][0][1]}"></i>' if k <= n else "<i></i>"
                                        for k in range(len(TOUR))) + "</div>")
    html(f'<div class="tour" style="--c:{colour}"><div class="ic">{icon}</div><div><small>{section} · {n + 1} of {len(TOUR)}</small>'
         f'<h4>{name}</h4><p>{text}</p></div></div>')
    with st.container(key="tour_try"):
        st.caption("👆 Try it · sample rental agreement · nothing is saved")
        practice()
    back, middle, ahead = st.columns([1, 2, 1])
    back.button("← Back", key="tour_back", on_click=step_to, args=(n - 1,), disabled=n == 0, width="stretch")
    if page and middle.button(f"Open {name}", key="tour_open", on_click=go, args=(page,), width="stretch"):
        st.rerun()
    last = n == len(TOUR) - 1
    ahead.button("Restart" if last else "Next →", key="tour_next", on_click=step_to,
                 args=(0 if last else n + 1,), type="primary", width="stretch")

def help_panel(helper):
    with helper.popover("?", help="Help"):
        html(CSS)
        st.markdown("#### 👋 Quick tour")
        tour()
        with st.expander("How ContraDuo works"):
            html(GUIDE)
        st.caption("AI-generated findings are decision-support tools, not legal advice.")
