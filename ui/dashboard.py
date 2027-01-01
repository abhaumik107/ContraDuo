        "<path d='M189 148h19M189 156h19M189 164h19M189 172h12' stroke='#fff' stroke-width='2'/>"
        "</g></svg>"
    )

def radar(high, mid, low):
    m = max(high, mid, low) or 1
    a, b, c = (22 + 70 * n / m for n in (high, mid, low))
    pts = f"110,{110 - a} 116,102 {110 + b * .87},{110 - b * .5} 118,116 110,122 {110 - c * .87},{110 + c * .5} 100,106"
    rings = "".join(f"<circle cx='110' cy='110' r='{r}' fill='none' stroke='#3fd2ff' opacity='.4'/>" for r in (22, 42, 62, 82))
    edge = "".join(f"<circle cx='110' cy='110' r='{r}' fill='none' stroke='{col}' stroke-width='{w}' pathLength='100' stroke-dasharray='{d}' transform='rotate({rot} 110 110)'/>"
                   for r, col, w, d, rot in ((104, "#c45cff", 4, "46 4", -85), (97, "#2ee6f0", 3, "30 20", 10), (104, "#ff4fd8", 1, "100 0", 0)))
    return ("<svg viewBox='0 0 220 220' width='100%' height='100%' style='filter:drop-shadow(0 0 5px #a24bff)'>"
            f"<circle cx='110' cy='110' r='100' fill='#2a1678' fill-opacity='.35'/>{rings}{edge}"
            "<path d='M8 110h204M110 8v204' stroke='#3fd2ff' opacity='.45'/>"
            f"<polygon points='{pts}' fill='#d35cff' fill-opacity='.55' stroke='#f3c8ff' stroke-width='1.5'/>"
            "<circle cx='110' cy='110' r='3' fill='#fff'/></svg>")

def insight_cards(tab, past, clauses):
    """Three (colour, icon, heading, text) cards for the chosen tab, from saved reviews only."""
    red, gold, green = "#ff4f8b", "#ffd23f", "#2ef2b0"
    high_count = sum(1 for c in clauses if c.get("level") == "High")
    med_count = sum(1 for c in clauses if c.get("level") == "Medium")
    total_reviews = len(past)

    if tab == "Risk Trends":
        now = datetime.now().timestamp()
        week = sum(1 for _, _, m in past if (now - m) / 86400 < 7)
        before = sum(1 for _, _, m in past if 7 <= (now - m) / 86400 < 14)
        return [
            (gold, "📊", f"{week} reviews this week", f"Prior 7 days: {before} saved reviews."),
            (red, "⚠", f"{high_count} high-risk flags", "Across saved clause extractions."),
            (green, "🛡", f"{total_reviews} total saved", "Based on recent history."),
        ]
    if tab == "Clause Patterns":
        return [
            (red, "🛡", "Liability & carve-outs", f"{high_count} high-severity items to verify."),
            (gold, "🪙", "Payment & renewal", f"{med_count} medium-severity items to review."),
            (green, "📄", "Definitions & scope", "Check cross-references before signing."),
        ]
    if tab == "Recommendations":
        return [
            (green, "🤝", "Cap exposure", "Request a clear liability ceiling tied to fees."),
            (gold, "✳", "Mutual exit terms", "Align notice periods and survival clauses."),
            (red, "🧠", "Run critic pass", "Confirm quoted clauses against source text."),
        ]
    return [
        (red, "⚠", f"{high_count} High-risk clauses", "Prioritize redlines on uncapped terms."),
        (gold, "📊", f"{med_count} Medium-risk clauses", "Clarify timelines and acceptance triggers."),
        (green, "🛡", f"{total_reviews} Reviews indexed", "Ready for negotiation & export."),
    ]



NEBULA_FX_CSS = """
@keyframes pagefade{from{opacity:0}}
@keyframes portalFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes orbitCW{to{transform:rotate(360deg)}}
@keyframes orbitCCW{to{transform:rotate(-360deg)}}
@keyframes coreSlow{0%,100%{transform:scale(1)}50%{transform:scale(1.03)}}
@keyframes nodePulse{0%,100%{opacity:.78}50%{opacity:1}}
@keyframes radarSweep{to{transform:rotate(360deg)}}
@keyframes radarExpand{0%{transform:scale(.92);opacity:.2}60%{transform:scale(1.04);opacity:1}100%{transform:scale(1);opacity:1}}
@keyframes snapCount{0%{opacity:0;transform:translateY(8px)}100%{opacity:1;transform:none}}
@keyframes insightSweep{0%{transform:translateX(-120%) skewX(-18deg)}100%{transform:translateX(240%) skewX(-18deg)}}
.nb.page-enter{animation:pagefade .2s ease both}
.nb .portal-bloom{position:absolute;inset:-10%;background:radial-gradient(circle at 28% 50%,
