"""Builds the final PDF report with a visual redline, plus a JSON audit file."""
import json, uuid
from pathlib import Path
from datetime import date
from fpdf import FPDF
from retriever import DATA

DISCLAIMER = "AI-assisted draft, not legal advice. A qualified lawyer must review everything before signing."

# (regular, bold) fonts that cover symbols such as the rupee sign; the first pair found is used
FONTS = [("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
         ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
         ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf")]
PLAIN = str.maketrans({"\u20b9": "Rs.", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                       "\u2013": "-", "\u2014": "-", "\u2022": "-", "\u2026": "..."})

class Report(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(True, margin=18)
        pair = next((p for p in FONTS if all(Path(f).exists() for f in p)), None)
        self.family = "Body" if pair else "Helvetica"
        if pair:
            self.add_font("Body", "", pair[0])
            self.add_font("Body", "B", pair[1])
        self.add_page()

    def footer(self):
        self.set_y(-12)
        self.set_font(self.family, "", 8)
        self.set_text_color(120)
        self.cell(0, 6, f"ContraDuo | Page {self.page_no()}", align="C")

    def line_of(self, text, size=10.5, style="", color=(20, 20, 20), gap=2):
        if self.family == "Helvetica":  # built-in font covers Latin-1 only
            text = text.translate(PLAIN).encode("latin-1", "replace").decode("latin-1")
        self.set_font(self.family, style, size)
        self.set_text_color(*color)
        self.multi_cell(0, size * 0.5, text, align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(gap)

    def heading(self, text, size=14):
        if self.will_page_break(25):  # keep a heading with the text that follows
            self.add_page()
        self.ln(2)
        self.line_of(text, size, "B", (122, 98, 52))

def export(name, clauses, sections, path=None):
    d = Report()
    d.heading("ContraDuo Review", 22)
    d.line_of(DISCLAIMER, style="B")
    d.heading("Executive Summary")
    flagged = [c for c in clauses if c["level"] != "Low"]
    overall = max((c["score"] for c in clauses), default=0)
    d.line_of(f"Contract: {name}\nDate: {date.today()}\nHighest risk score: {overall}/10\n"
              f"Flagged clauses: {len(flagged)}\nSections found: {len(sections)}; reviewed: {len(clauses)}")
    used = {c["section"] for c in clauses}
    skipped = [t for i, t in enumerate(sections) if i not in used]
    if skipped:
        d.line_of(f"{len(skipped)} sections were NOT reviewed (listed at the end). Do not assume they are safe.", style="B")
    for c in flagged:
        d.line_of(f"\u2022 {c['title']} ({c['level']}): {c['explanation']}", gap=1)
    d.heading("Clause-by-Clause Review")
    for c in clauses:
        x = c["decision"]
        d.heading(f"{c['id']} {c['title']} - {c['level']} {c['score']}/10", 12)
        d.line_of("Original: " + c["text"])
        d.line_of("Risk: " + c["explanation"])
        refs = [f"[{e['authority_tier']}] {e['source_title']} {e['source_url'] or '(no verified link)'}"
                for e in c["evidence"] if e["source_id"] in c["source_ids"]]
        d.line_of("References: " + ("; ".join(refs) or "Insufficient evidence"))
        if not c["approved"]:
            d.line_of("Critic concern unresolved: " + c["feedback"], color=(180, 0, 0))
        d.line_of("Decision: " + ("Approved: " + x["text"] if x["approve"] else "Rejected; original retained."))
    d.heading("Visual Redline")
    for c in clauses:
        if c["decision"]["approve"]:
            d.heading(c["title"], 12)
            d.line_of(c["text"], style="S", color=(200, 0, 0))
            d.line_of(c["decision"]["text"], color=(0, 128, 0))
            d.line_of("Sources: " + (", ".join(f"{i} ({t})" for i, t in c["tiers"].items()) or "none"), size=9)
    if skipped:
        d.heading("Sections Not Reviewed")
        for t in skipped:
            d.line_of("\u2022 " + t.splitlines()[0][:120], gap=1)
    path = str(path or DATA / f"review_{uuid.uuid4().hex}.pdf")
    d.output(path)
    keys = ("id", "title", "score", "level", "uncertainty", "source_ids", "approved", "feedback", "counter_clause", "decision")
    audit = {"contract": name, "date": str(date.today()), "disclaimer": DISCLAIMER,
             "clauses": [{k: c[k] for k in keys} for c in clauses]}
    Path(path).with_suffix(".json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return path