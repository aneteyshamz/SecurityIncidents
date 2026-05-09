"""Generate a one-page reflection Word document for the final project."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "www" / "final_reflection.docx"

doc = Document()

# Tighten margins so it fits comfortably on one page
for section in doc.sections:
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

# Default font
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

# --- Title ---
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.LEFT
run = title.add_run("Final Project Reflection")
run.font.size = Pt(18)
run.font.bold = True
run.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)

sub = doc.add_paragraph()
srun = sub.add_run("Cyberthreat Analysis — Predicting CVE Severity from CVSS Attack Characteristics")
srun.font.size = Pt(11)
srun.font.italic = True
srun.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
sub.paragraph_format.space_after = Pt(10)


def heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)


def body(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    r.font.size = Pt(11)


# --- Sections ---
heading("Do I understand the project?")
body(
    "Yes — and far more deeply than when I started. Building the cyberthreat analysis "
    "dashboard end-to-end forced me to reason about every stage of a real data project: "
    "ingesting live CVE records from the NIST NVD API, cleaning deeply-nested JSON, "
    "engineering features from CVSS sub-metrics, training and comparing four classifiers, "
    "and finally communicating the results through a Shiny dashboard, four academic "
    "milestone reports, a comprehensive final report, and a PowerPoint presentation. "
    "Working with an authoritative public dataset rather than a tidy course CSV was the "
    "single biggest source of growth."
)

heading("Am I on track to hand in on time?")
body(
    "Yes. All deliverables are complete and rendering: Milestones 1–4 each produce HTML, "
    "Word, and PDF outputs; the final report compiles cleanly in all three formats; the "
    "28-slide presentation is built and validated; and the dashboard exposes every "
    "artifact through dedicated tabs. Treating each milestone as a hard checkpoint — and "
    "regenerating outputs immediately after every change — prevented end-of-term scramble."
)

heading("Was the project helpful?")
body(
    "Very. The cumulative milestone structure was the most useful design decision of the "
    "course: each phase compounded on the previous, so by the final report the analytical "
    "narrative felt earned rather than retrofitted. Working in R with rmarkdown taught me "
    "the value of literate, reproducible analysis — the same code that powers the "
    "dashboard generates the academic reports, which removed a whole class of "
    "‘slides-don’t-match-the-data’ bugs."
)

heading("Most helpful and most unhelpful aspects")
body(
    "Most helpful: the requirement to defend feature choices with sensitivity and "
    "permutation analyses, and the insistence on macro-F1 over raw accuracy under class "
    "imbalance. Both forced an honest reckoning with the data — Random Forest hits 68.94% "
    "test accuracy, not the 90%+ I might have wishful-thought into the report. "
    "Least helpful: the up-front time spent fighting environment issues (R package paths, "
    "LaTeX dependencies for PDF rendering, API rate limits). Once those were solved they "
    "stayed solved, but they consumed more early-term hours than the modeling itself."
)

heading("Questions and strategies")
body(
    "One question I would still like to discuss: how would you weight a model that is "
    "more interpretable (Decision Tree) against one that is more accurate but harder to "
    "explain (Random Forest) when the downstream user is a SOC analyst making "
    "patch-prioritization calls? My report leans toward Random Forest, but I am genuinely "
    "uncertain whether that is the right call in an audit-sensitive environment."
)
body(
    "Strategies that worked for me: keeping a living replit.md file as a project log, "
    "rendering all three output formats after every change to catch theming regressions "
    "early, using cached analysis.json so reports never re-hit the NVD API, and treating "
    "the final report as the source-of-truth for any number that appears on slides. "
    "Going into submission I feel well-prepared, with consistent artifacts across every "
    "channel a grader might open."
)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f"Saved: {OUT}  ({OUT.stat().st_size/1024:.1f} KB)")
