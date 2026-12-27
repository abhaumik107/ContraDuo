"""The Overview page."""
import performance
import ui

def render(saved_reviews):
    totals = [performance.summary(v.get("perf", []))["total"] for _, v, _ in saved_reviews if v.get("docx") and v.get("perf")]
    ui.overview(saved_reviews, totals)
