"""Generate the final Data Exploratory PowerPoint presentation."""
import json
import os
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data" / "analysis.json").read_text())
OUT = ROOT / "www" / "final_presentation.pptx"

NAVY = RGBColor(0x0B, 0x1F, 0x3A)
DEEP = RGBColor(0x0F, 0x2A, 0x4F)
CYAN = RGBColor(0x38, 0xBD, 0xF8)
ACCENT = RGBColor(0xF4, 0x72, 0x61)
GOLD = RGBColor(0xFA, 0xCC, 0x15)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xCB, 0xD5, 0xE1)
GREY = RGBColor(0x64, 0x74, 0x8B)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def add_bg(slide, color=NAVY):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    bg.line.fill.background()
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.shadow.inherit = False
    return bg


def add_text(slide, left, top, width, height, text, *,
             size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, font="Calibri"):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = font
    return tb


def add_bullets(slide, left, top, width, height, items, *,
                size=16, color=LIGHT, bullet_color=CYAN):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(6)
        r1 = p.add_run()
        r1.text = "▸  "
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = bullet_color
        r1.font.name = "Calibri"
        r2 = p.add_run()
        r2.text = item
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
        r2.font.name = "Calibri"
    return tb


def add_dot_grid(slide, left, top, cols, rows, *, dot=0.08, gap=0.22, color=CYAN, alpha_fade=True):
    """Decorative grid of dots for visual texture."""
    for r in range(rows):
        for c in range(cols):
            d = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                       left + Inches(c * gap),
                                       top + Inches(r * gap),
                                       Inches(dot), Inches(dot))
            d.line.fill.background()
            d.fill.solid()
            # Fade dots toward edges for a softer look
            if alpha_fade and (r + c) % 3 == 0:
                d.fill.fore_color.rgb = GREY
            else:
                d.fill.fore_color.rgb = color


def add_icon_circle(slide, left, top, size, glyph, *, color=CYAN, glyph_color=WHITE, glyph_size=28):
    """Icon-style circular badge with a unicode glyph."""
    ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, size, size)
    ring.line.color.rgb = color
    ring.line.width = Pt(2.0)
    ring.fill.solid()
    ring.fill.fore_color.rgb = DEEP
    add_text(slide, left, top, size, size, glyph,
             size=glyph_size, bold=True, color=color,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def add_corner_accent(slide):
    """Top-right decorative corner triangle/rect motif."""
    for i, c in enumerate([CYAN, GOLD, ACCENT]):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                     SW - Inches(0.5 + i * 0.18),
                                     Inches(0.0),
                                     Inches(0.10), Inches(0.6 + i * 0.2))
        bar.line.fill.background()
        bar.fill.solid()
        bar.fill.fore_color.rgb = c


def section_header(slide, section_num, title, subtitle=None, glyph="●"):
    add_bg(slide)
    # Left vertical accent band
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(0), Inches(0.35), SH)
    band.line.fill.background()
    band.fill.solid()
    band.fill.fore_color.rgb = CYAN

    # Big translucent section numeral in the background (decorative)
    num_only = section_num.replace("SECTION", "").strip() or section_num
    big = slide.shapes.add_textbox(Inches(8.5), Inches(1.6), Inches(4.5), Inches(5.5))
    btf = big.text_frame
    btf.word_wrap = False
    p = btf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = num_only
    r.font.size = Pt(360)
    r.font.bold = True
    r.font.color.rgb = DEEP
    r.font.name = "Calibri"

    # Dot-grid texture (top-left)
    add_dot_grid(slide, Inches(0.7), Inches(5.5), 18, 6, color=CYAN)

    # Icon badge
    add_icon_circle(slide, Inches(0.7), Inches(0.5), Inches(0.8), glyph,
                    color=CYAN, glyph_size=24)

    # Eyebrow + title + subtitle
    add_text(slide, Inches(1.7), Inches(0.55), Inches(6), Inches(0.5),
             section_num, size=14, bold=True, color=CYAN)
    add_text(slide, Inches(1.7), Inches(0.95), Inches(6), Inches(0.4),
             "—————", size=14, color=GREY)

    add_text(slide, Inches(0.7), Inches(2.5), Inches(8), Inches(1.5),
             title, size=44, bold=True, color=WHITE)

    # Underline accent
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                  Inches(0.7), Inches(3.95),
                                  Inches(1.6), Emu(45000))
    rule.line.fill.background()
    rule.fill.solid()
    rule.fill.fore_color.rgb = CYAN

    if subtitle:
        add_text(slide, Inches(0.7), Inches(4.2), Inches(8), Inches(1.2),
                 subtitle, size=18, color=LIGHT)

    # Three accent dots bottom-left
    for i, c in enumerate([CYAN, GOLD, ACCENT]):
        d = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                   Inches(0.7 + i * 0.3),
                                   Inches(6.6), Inches(0.18), Inches(0.18))
        d.line.fill.background()
        d.fill.solid(); d.fill.fore_color.rgb = c


def content_slide(title, eyebrow=None):
    s = prs.slides.add_slide(BLANK)
    add_bg(s)
    if eyebrow:
        add_text(s, Inches(0.6), Inches(0.25), Inches(8), Inches(0.4),
                 eyebrow, size=13, bold=True, color=CYAN)
    add_text(s, Inches(0.6), Inches(0.55), Inches(12), Inches(0.8),
             title, size=30, bold=True, color=WHITE)
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.3),
                               Inches(1.0), Emu(32000))
    rule.line.fill.background()
    rule.fill.solid()
    rule.fill.fore_color.rgb = CYAN
    return s


def metric_card(slide, left, top, width, height, value, label, color=CYAN):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.adjustments[0] = 0.08
    card.line.color.rgb = color
    card.line.width = Pt(1)
    card.fill.solid()
    card.fill.fore_color.rgb = DEEP
    add_text(slide, left, top + Inches(0.15), width, Inches(0.7),
             value, size=30, bold=True, color=color, align=PP_ALIGN.CENTER)
    add_text(slide, left, top + Inches(0.9), width, Inches(0.4),
             label, size=11, color=LIGHT, align=PP_ALIGN.CENTER)


# ---------- TITLE SLIDE ----------
s = prs.slides.add_slide(BLANK)
add_bg(s)

# Background dot-grid for texture (subtle, top-right cluster only)
add_dot_grid(s, Inches(8.5), Inches(0.5), 14, 8, dot=0.07, gap=0.32, color=DEEP, alpha_fade=False)

# Decorative top-right corner accent
add_corner_accent(s)

# Bottom horizontal accent bar
hbar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.35), SW, Inches(0.15))
hbar.line.fill.background()
hbar.fill.solid(); hbar.fill.fore_color.rgb = CYAN

# Left-side three colored bars
for i, c in enumerate([CYAN, ACCENT, GOLD]):
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6 + i*0.25),
                              Inches(2.2), Inches(0.15), Inches(0.8))
    bar.line.fill.background()
    bar.fill.solid()
    bar.fill.fore_color.rgb = c

# Shield/lock icon (built from circle + chevron) for cybersecurity theming
shield = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.8), Inches(2.5),
                             Inches(2.0), Inches(2.0))
shield.line.color.rgb = CYAN; shield.line.width = Pt(3)
shield.fill.solid(); shield.fill.fore_color.rgb = DEEP
inner = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(11.1), Inches(2.8),
                            Inches(1.4), Inches(1.4))
inner.line.color.rgb = GOLD; inner.line.width = Pt(1.5)
inner.fill.solid(); inner.fill.fore_color.rgb = NAVY
add_text(s, Inches(10.8), Inches(2.5), Inches(2.0), Inches(2.0), "◈",
         size=60, bold=True, color=CYAN, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

add_text(s, Inches(0.6), Inches(1.3), Inches(10), Inches(0.5),
         "DATA EXPLORATORY — FINAL PROJECT", size=16, bold=True, color=CYAN)
add_text(s, Inches(0.6), Inches(3.2), Inches(10), Inches(1.5),
         "Cyberthreat Analysis", size=54, bold=True, color=WHITE)
add_text(s, Inches(0.6), Inches(4.3), Inches(10), Inches(1.0),
         "Predicting CVE Severity from CVSS Attack Characteristics",
         size=22, color=LIGHT)

# Tagline pills
pills = [("NVD API 2.0", CYAN), (f"{DATA['summary']['total_cves']:,} CVEs", GOLD),
         ("4 ML Models", ACCENT), ("Random Forest", CYAN)]
left = Inches(0.6)
for label, color in pills:
    pill = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(5.6),
                               Inches(1.55), Inches(0.45))
    pill.adjustments[0] = 0.5
    pill.line.color.rgb = color; pill.line.width = Pt(1)
    pill.fill.solid(); pill.fill.fore_color.rgb = NAVY
    add_text(s, left, Inches(5.6), Inches(1.55), Inches(0.45),
             label, size=11, bold=True, color=color,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    left += Inches(1.7)

add_text(s, Inches(0.6), Inches(6.7), Inches(12), Inches(0.4),
         "April 2026  •  Cyberthreat Analysis Dashboard",
         size=13, color=GREY)


# ---------- AGENDA / PIPELINE OVERVIEW ----------
s = content_slide("End-to-End Project Pipeline", "AGENDA  •  HOW THIS DECK IS ORGANIZED")

# Five connected phase cards forming a horizontal flow
phases = [
    ("01", "CAPTURE", "NVD API ingestion", CYAN, "↓"),
    ("02", "CLEANSE", "6-step pipeline", GOLD, "✦"),
    ("03", "PREPARE", "Feature engineering", ACCENT, "⚙"),
    ("04", "ANALYZE", "Descriptive stats", CYAN, "∑"),
    ("05", "PRESENT", "Charts & ML results", GOLD, "▦"),
]
card_w = Inches(2.25)
gap = Inches(0.15)
total_w = card_w * 5 + gap * 4
start_left = (SW - total_w) // 2
top = Inches(2.3)
for i, (num, name, desc, col, glyph) in enumerate(phases):
    left = start_left + (card_w + gap) * i

    # Card
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, card_w, Inches(2.6))
    card.adjustments[0] = 0.06
    card.line.color.rgb = col; card.line.width = Pt(1.5)
    card.fill.solid(); card.fill.fore_color.rgb = DEEP

    # Big number watermark
    add_text(s, left, top + Inches(0.1), card_w, Inches(0.7),
             num, size=44, bold=True, color=col,
             align=PP_ALIGN.CENTER)
    # Icon glyph
    add_text(s, left, top + Inches(0.85), card_w, Inches(0.6),
             glyph, size=30, color=col, align=PP_ALIGN.CENTER)
    # Phase name
    add_text(s, left, top + Inches(1.55), card_w, Inches(0.4),
             name, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    # Description
    add_text(s, left, top + Inches(1.95), card_w, Inches(0.5),
             desc, size=11, color=LIGHT, align=PP_ALIGN.CENTER)

    # Connector arrow between cards
    if i < len(phases) - 1:
        arrow_left = left + card_w + Emu(5000)
        arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                   arrow_left, top + Inches(1.15),
                                   gap - Emu(10000), Inches(0.3))
        arrow.line.fill.background()
        arrow.fill.solid(); arrow.fill.fore_color.rgb = GREY

# Section markers below the flow
add_text(s, Inches(0.6), Inches(5.3), Inches(12.1), Inches(0.5),
         "Each phase maps to one section of this presentation.",
         size=14, color=LIGHT, align=PP_ALIGN.CENTER)

# Sections list as a footer
sections = [
    ("§1", "Intro & Background", CYAN),
    ("§2", "Research Questions", GOLD),
    ("§3–7", "Phases 1–5", ACCENT),
    ("§8", "Conclusion", CYAN),
]
sect_w = Inches(2.6)
sect_total = sect_w * 4 + Inches(0.3) * 3
sect_left = (SW - sect_total) // 2
for i, (label, name, col) in enumerate(sections):
    L = sect_left + (sect_w + Inches(0.3)) * i
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, L, Inches(6.0),
                             sect_w, Inches(0.85))
    box.adjustments[0] = 0.18
    box.line.color.rgb = col; box.line.width = Pt(0.75)
    box.fill.solid(); box.fill.fore_color.rgb = NAVY
    add_text(s, L, Inches(6.05), sect_w, Inches(0.35),
             label, size=12, bold=True, color=col,
             align=PP_ALIGN.CENTER)
    add_text(s, L, Inches(6.4), sect_w, Inches(0.4),
             name, size=12, color=WHITE, align=PP_ALIGN.CENTER)


# ---------- SECTION 1: INTRO & BACKGROUND ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 1",
               "Introduction & Background",
               "The cybersecurity landscape and why CVE severity prediction matters",
               glyph="◆")

s = content_slide("Background: The Cybersecurity Challenge", "1.1  INTRODUCTION")
add_bullets(s, Inches(0.6), Inches(1.7), Inches(8.0), Inches(5.5), [
    "Over 240,000 public CVEs tracked by NVD; thousands of new disclosures each year",
    "Security teams cannot patch everything — they must triage by severity",
    "CVSS v3.1 provides a 0–10 base score, but manual scoring is slow and inconsistent",
    "Organizations need data-driven, reproducible severity prediction to prioritize remediation",
    "Attack-characteristic data (vector, complexity, privileges, impact) is structured and machine-learnable",
], size=16)
# Right-side context box
box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                         Inches(8.6), Inches(1.7), Inches(4.3), Inches(5.0))
box.adjustments[0] = 0.05
box.line.color.rgb = CYAN
box.fill.solid(); box.fill.fore_color.rgb = DEEP
add_text(s, Inches(8.8), Inches(1.9), Inches(4.0), Inches(0.5),
         "PROJECT SCOPE", size=14, bold=True, color=CYAN)
add_text(s, Inches(8.8), Inches(2.4), Inches(4.0), Inches(4.0),
         f"• Live NVD API 2.0 ingestion\n"
         f"• {DATA['summary']['total_cves']:,} scored CVEs\n"
         f"• 16 analysis variables\n"
         f"• 4 ML algorithms compared\n"
         f"• Random Forest selected as final model\n"
         f"• End-to-end Shiny dashboard",
         size=14, color=LIGHT)

# ---------- SECTION 2: RESEARCH QUESTIONS ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 2",
               "Research Questions",
               "What we set out to investigate",
               glyph="?")

s = content_slide("Research Questions", "2.1  THE QUESTIONS WE ANSWERED")

q_data = [
    ("PRIMARY RQ",
     "Can CVSS attack-vector characteristics accurately predict the categorical "
     "severity class (Critical / High / Medium / Low) of a CVE?",
     CYAN),
    ("SECONDARY RQ 1",
     "Which CVSS features contribute most to severity classification, "
     "and are any redundant?",
     GOLD),
    ("SECONDARY RQ 2",
     "Which industries and geographies concentrate the most severe vulnerabilities, "
     "and does severity differ across those segments?",
     ACCENT),
]
top = Inches(1.7)
for label, text, color in q_data:
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               Inches(0.6), top, Inches(12.1), Inches(1.5))
    card.adjustments[0] = 0.08
    card.line.color.rgb = color
    card.line.width = Pt(1.5)
    card.fill.solid(); card.fill.fore_color.rgb = DEEP
    add_text(s, Inches(0.9), top + Inches(0.15), Inches(3), Inches(0.4),
             label, size=13, bold=True, color=color)
    add_text(s, Inches(0.9), top + Inches(0.55), Inches(11.5), Inches(0.9),
             text, size=16, color=WHITE)
    top += Inches(1.7)

# ---------- SECTION 3: PHASE 1 DATA CAPTURE ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 3",
               "Phase 1 — Data Capture",
               "Sources, techniques, and the challenges we overcame",
               glyph="↓")

s = content_slide("Data Source & Acquisition Technique", "3.1  DATA CAPTURE")
add_text(s, Inches(0.6), Inches(1.6), Inches(6.2), Inches(0.5),
         "SOURCE", size=14, bold=True, color=CYAN)
add_bullets(s, Inches(0.6), Inches(2.0), Inches(6.2), Inches(2.5), [
    "NIST NVD API 2.0 (public, authoritative)",
    "Endpoint: /rest/json/cves/2.0",
    "Query window: lastModStartDate → lastModEndDate (ISO-8601, 120-day max)",
    "JSON payload with CVE metadata + CVSS v3.1 metrics",
], size=14)

add_text(s, Inches(7.0), Inches(1.6), Inches(5.8), Inches(0.5),
         "TECHNIQUES APPLIED", size=14, bold=True, color=GOLD)
add_bullets(s, Inches(7.0), Inches(2.0), Inches(5.8), Inches(2.5), [
    "Paginated requests (startIndex / resultsPerPage = 2,000)",
    "Rate-limit compliance: 6.5 s sleep between calls (public tier)",
    "Retry-with-backoff for 429/5xx responses",
    "httr2 package in R for resilient HTTP",
    "JSON persisted to data/analysis.json for reproducibility",
], size=14)

add_text(s, Inches(0.6), Inches(5.0), Inches(12.2), Inches(0.5),
         "CHALLENGES WE OVERCAME", size=14, bold=True, color=ACCENT)
add_bullets(s, Inches(0.6), Inches(5.4), Inches(12.2), Inches(2.0), [
    "Inconsistent CVSS coverage — ~60% of CVEs have v3.1 scores; v2-only records dropped",
    "Deeply nested JSON (5+ levels) required custom flattening to a tidy data frame",
    "API timeouts on large ranges — split windows into 120-day chunks",
    "No country field provided — built a vendor-to-country lookup to infer geography",
], size=14)

# ---------- SECTION 4: PHASE 2 DATA CLEANSING ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 4",
               "Phase 2 — Data Cleansing",
               "What we cleaned, how we cleaned it, and what broke",
               glyph="✦")

s = content_slide("Cleansing Pipeline", "4.1  DATA CLEANSING")
steps = [
    ("1. Profiling", "Row/column counts, missingness matrix, dtype audit"),
    ("2. Simplifying", "Flattened deeply-nested NVD JSON, kept 16 analysis variables"),
    ("3. Missing values", "Filtered to CVEs with complete CVSS v3.1 vectors; imputed NONE for unscored sub-metrics"),
    ("4. Data types", "Cast CVSS score to numeric; severity & attack_vector to factors with fixed levels"),
    ("5. Outliers", "IQR rule on CVSS; no true outliers (score is bounded 0–10)"),
    ("6. Validation", "Re-checked factor levels, date parseability, unique CVE IDs"),
]
top = Inches(1.65)
for name, desc in steps:
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               Inches(0.6), top, Inches(12.1), Inches(0.78))
    card.adjustments[0] = 0.15
    card.line.color.rgb = CYAN
    card.fill.solid(); card.fill.fore_color.rgb = DEEP
    add_text(s, Inches(0.85), top + Inches(0.15), Inches(2.5), Inches(0.5),
             name, size=14, bold=True, color=CYAN)
    add_text(s, Inches(3.5), top + Inches(0.15), Inches(9.0), Inches(0.5),
             desc, size=13, color=LIGHT)
    top += Inches(0.88)

s = content_slide("Cleansing Challenges & Special Techniques",
                  "4.2  WHAT MADE CLEANSING HARD")
add_text(s, Inches(0.6), Inches(1.6), Inches(6.2), Inches(0.5),
         "CHALLENGES", size=14, bold=True, color=ACCENT)
add_bullets(s, Inches(0.6), Inches(2.0), Inches(6.2), Inches(5.0), [
    "Missing v3.1 scores on ~40% of CVEs — too many to impute credibly",
    "Free-text CVE descriptions — unstructured, multi-language, inconsistent",
    "Vendor names non-standardized (e.g. ‘microsoft’ vs ‘Microsoft Corp.’)",
    "CVSS sub-metrics often absent independently of the base score",
    "Duplicate CVEs across modification windows from paginated refetches",
], size=14)
add_text(s, Inches(7.0), Inches(1.6), Inches(5.8), Inches(0.5),
         "SPECIAL TECHNIQUES", size=14, bold=True, color=GOLD)
add_bullets(s, Inches(7.0), Inches(2.0), Inches(5.8), Inches(5.0), [
    "Factor-level locking to prevent unseen categories at inference",
    "Regex-based industry tagging on CVE descriptions (keyword dictionary)",
    "Vendor-name normalization via lowercased-trimmed key join",
    "De-duplication on (CVE ID, last-modified) composite key",
    "Per-column validation assertions baked into the pipeline",
], size=14)

# ---------- SECTION 5: PHASE 3 DATA PREPARATION ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 5",
               "Phase 3 — Data Preparation",
               "Feature engineering and transformations for ML",
               glyph="⚙")

s = content_slide("Engineered Features", "5.1  DATA PREPARATION")
add_text(s, Inches(0.6), Inches(1.6), Inches(12.2), Inches(0.5),
         "10 NEW ANALYSIS COLUMNS WE CREATED OR CALCULATED", size=14, bold=True, color=CYAN)
features = [
    ("severity_class", "Target — ordered factor derived from CVSS score thresholds"),
    ("industry", "Keyword-tag of CVE description → 10 industry classes"),
    ("country", "Vendor-lookup country of origin (12 categories)"),
    ("attack_vector_ord", "Ordinal encoding: PHYSICAL<LOCAL<ADJACENT<NETWORK"),
    ("attack_complexity_ord", "Ordinal encoding: HIGH<LOW (ease-of-exploit)"),
    ("privileges_req_ord", "Ordinal encoding: HIGH<LOW<NONE"),
    ("user_interaction_bin", "Binary: REQUIRED vs NONE"),
    ("impact_sum", "Sum of C/I/A impact ordinals (0–9 composite)"),
    ("is_network_facing", "Boolean flag for NETWORK attack vector"),
    ("score_scaled", "Min-max scaled CVSS score for distance-based models"),
]
top = Inches(2.1)
col1_count = 5
for i, (name, desc) in enumerate(features):
    left = Inches(0.6) if i < col1_count else Inches(6.9)
    row = i if i < col1_count else i - col1_count
    y = Inches(2.1) + Inches(row * 0.85)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               left, y, Inches(6.0), Inches(0.78))
    card.adjustments[0] = 0.15
    card.line.color.rgb = GOLD; card.line.width = Pt(0.75)
    card.fill.solid(); card.fill.fore_color.rgb = DEEP
    add_text(s, left + Inches(0.2), y + Inches(0.08), Inches(5.7), Inches(0.35),
             name, size=12, bold=True, color=GOLD, font="Consolas")
    add_text(s, left + Inches(0.2), y + Inches(0.4), Inches(5.7), Inches(0.35),
             desc, size=11, color=LIGHT)

s = content_slide("Preparation Decisions", "5.2  WHY THESE CHOICES")
add_bullets(s, Inches(0.6), Inches(1.7), Inches(12.1), Inches(5.5), [
    "Ordinal encoding over one-hot — preserves natural ordering of CVSS levels and keeps the feature matrix compact",
    "Min-max scaling applied only to distance-based models (SVM); tree models used raw values",
    "80/20 stratified train-test split on severity_class to preserve class proportions",
    "Class imbalance acknowledged (Critical = 0.5%); addressed by using macro-averaged metrics",
    "Held-out test set never touched during tuning — only final evaluation",
    "All encodings deterministic and reversible for interpretability",
], size=16)

# ---------- SECTION 6: PHASE 4 DATA ANALYSIS ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 6",
               "Phase 4 — Data Analysis",
               "Descriptive statistics and edge cases",
               glyph="∑")

s = content_slide("Descriptive Statistics at a Glance", "6.1  KEY METRICS")
summary = DATA["summary"]
sev = DATA["severity_distribution"]
metric_card(s, Inches(0.6), Inches(1.7), Inches(2.9), Inches(1.3),
            f"{summary['total_cves']:,}", "Total CVEs analyzed", CYAN)
metric_card(s, Inches(3.7), Inches(1.7), Inches(2.9), Inches(1.3),
            f"{summary['avg_cvss']:.2f}", "Mean CVSS base score", GOLD)
metric_card(s, Inches(6.8), Inches(1.7), Inches(2.9), Inches(1.3),
            f"{sev['CRITICAL']}", "Critical (CVSS ≥ 9.0)", ACCENT)
metric_card(s, Inches(9.9), Inches(1.7), Inches(2.9), Inches(1.3),
            f"{sev['HIGH']:,}", "High severity CVEs", RGBColor(0xF9, 0x73, 0x16))

# Severity distribution chart
chart_data = CategoryChartData()
chart_data.categories = ["Critical", "High", "Medium", "Low"]
chart_data.add_series("Count", (sev["CRITICAL"], sev["HIGH"], sev["MEDIUM"], sev["LOW"]))
chart = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,
                            Inches(0.6), Inches(3.3), Inches(7.2), Inches(3.9),
                            chart_data).chart
chart.has_title = True
chart.chart_title.text_frame.text = "Severity Class Distribution (n = 6,000)"
for p in chart.chart_title.text_frame.paragraphs:
    for r in p.runs:
        r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = WHITE
chart.has_legend = False
plot = chart.plots[0]
plot.has_data_labels = True
plot.data_labels.font.color.rgb = WHITE
plot.data_labels.font.size = Pt(11)
colors = [ACCENT, RGBColor(0xF9, 0x73, 0x16), GOLD, CYAN]
for i, pt_color in enumerate(colors):
    pt = plot.series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = pt_color
    pt.format.line.fill.background()
for ax in (chart.category_axis, chart.value_axis):
    ax.tick_labels.font.color.rgb = LIGHT
    ax.tick_labels.font.size = Pt(11)

# Right side: key findings
add_text(s, Inches(8.1), Inches(3.3), Inches(4.7), Inches(0.5),
         "HEADLINE FINDINGS", size=14, bold=True, color=CYAN)
add_bullets(s, Inches(8.1), Inches(3.75), Inches(4.7), Inches(3.5), [
    f"{sev['HIGH']/summary['total_cves']*100:.1f}% of CVEs are High severity — the modal class",
    "NETWORK attack vector averages 6.66 vs 5.10 for LOCAL",
    "LOW attack-complexity averages 6.32 (easier → more severe)",
    "Manufacturing has the highest avg severity (7.40) among industries",
    "United States accounts for ~34% of all CVEs (and ~92% of mapped vendors)",
], size=12)

s = content_slide("Edge Cases Encountered", "6.2  EDGE CASES & ANOMALIES")
add_bullets(s, Inches(0.6), Inches(1.7), Inches(12.1), Inches(5.5), [
    "Critical class imbalance — only 29 of 6,000 CVEs are Critical (0.48%); models can appear accurate by simply never predicting Critical",
    "CVSS ties at class boundaries — scores of exactly 4.0, 7.0, 9.0 sit on the edge; a small rounding difference flips severity",
    "CVEs with identical vector strings but different scores — usually due to differing impact sub-metrics we had to preserve",
    "Zero-day CVEs published with PLACEHOLDER scoring — filtered out by requiring a valid v3.1 vector string",
    "Cross-listed vendors (e.g. open-source projects with corporate forks) — assigned to Global (Open Source) category",
    "Dates before the CVE program began (pre-1999) appearing in lastModified — legacy back-fills, retained but flagged",
], size=16)

# ---------- SECTION 7: PHASE 5 PRESENTATION & VISUALIZATION ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 7",
               "Phase 5 — Presentation & Visualization",
               "The charts that tell the story",
               glyph="▦")

# Chart 1: Attack vector impact
s = content_slide("Attack Vector vs. Avg CVSS", "7.1  WHY NETWORK-FACING CVES ARE WORSE")
cd = CategoryChartData()
av = sorted(DATA["attack_vector_impact"], key=lambda x: -x["avg_score"])
cd.categories = [x["feature"] for x in av]
cd.add_series("Avg CVSS", [x["avg_score"] for x in av])
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,
                         Inches(0.6), Inches(1.7), Inches(7.5), Inches(5.3),
                         cd).chart
ch.has_title = False; ch.has_legend = False
ch.plots[0].has_data_labels = True
ch.plots[0].data_labels.font.color.rgb = WHITE
ch.plots[0].data_labels.font.size = Pt(12)
ch.plots[0].data_labels.font.bold = True
for i, c in enumerate([ACCENT, CYAN]):
    if i < len(av):
        pt = ch.plots[0].series[0].points[i]
        pt.format.fill.solid(); pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()
for ax in (ch.category_axis, ch.value_axis):
    ax.tick_labels.font.color.rgb = LIGHT
    ax.tick_labels.font.size = Pt(11)
add_text(s, Inches(8.3), Inches(1.8), Inches(4.6), Inches(0.5),
         "WHAT THIS TELLS US", size=14, bold=True, color=CYAN)
add_bullets(s, Inches(8.3), Inches(2.3), Inches(4.6), Inches(4.7), [
    "Network-reachable CVEs score ~1.5 points higher on CVSS (6.66 vs 5.10)",
    "Attack vector is one of the strongest predictors alongside the CIA impact metrics",
    "Justifies prioritizing externally-facing assets first",
    "Ordinal encoding preserves the NETWORK > LOCAL relationship",
], size=13)

# Chart 2: Industry severity
s = content_slide("Industry Impact — Volume × Avg Severity", "7.2  WHERE THREATS CONCENTRATE")
cd = CategoryChartData()
ind_counts = DATA["industry_counts"]
ind_sev = DATA["industry_avg_severity"]
pairs = sorted(ind_counts.items(), key=lambda x: -x[1])[:8]
cd.categories = [k for k, _ in pairs]
cd.add_series("CVE count", [v for _, v in pairs])
ch = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,
                         Inches(0.6), Inches(1.7), Inches(7.5), Inches(5.3),
                         cd).chart
ch.has_title = False; ch.has_legend = False
ch.plots[0].has_data_labels = True
ch.plots[0].data_labels.font.color.rgb = WHITE
ch.plots[0].data_labels.font.size = Pt(10)
ser = ch.plots[0].series[0]
ser.format.fill.solid(); ser.format.fill.fore_color.rgb = CYAN
ser.format.line.fill.background()
for ax in (ch.category_axis, ch.value_axis):
    ax.tick_labels.font.color.rgb = LIGHT
    ax.tick_labels.font.size = Pt(10)
add_text(s, Inches(8.3), Inches(1.8), Inches(4.6), Inches(0.5),
         "HIGHEST AVG SEVERITY (CVSS)", size=14, bold=True, color=GOLD)
top_sev = sorted(ind_sev.items(), key=lambda x: -x[1])[:5]
items = [f"{k}:   {v:.2f}" for k, v in top_sev]
add_bullets(s, Inches(8.3), Inches(2.3), Inches(4.6), Inches(2.5), items, size=13,
            bullet_color=GOLD)
add_text(s, Inches(8.3), Inches(5.0), Inches(4.6), Inches(2.0),
         "Technology and General/Cross-Industry dominate volume, but Manufacturing "
         "leads in severity — low count, high risk per vuln.",
         size=12, color=LIGHT)

# Chart 3: Country distribution
s = content_slide("Geographic Origin of Affected Vendors", "7.3  WHO SHIPS THE CODE")
cd = CategoryChartData()
cc = {k: v for k, v in DATA["country_counts"].items() if k != "Other"}
pairs = sorted(cc.items(), key=lambda x: -x[1])[:8]
cd.categories = [k for k, _ in pairs]
cd.add_series("CVEs", [v for _, v in pairs])
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,
                         Inches(0.6), Inches(1.7), Inches(7.5), Inches(5.3),
                         cd).chart
ch.has_title = False; ch.has_legend = False
ch.plots[0].has_data_labels = True
ch.plots[0].data_labels.font.color.rgb = WHITE
ch.plots[0].data_labels.font.size = Pt(10)
ser = ch.plots[0].series[0]
ser.format.fill.solid(); ser.format.fill.fore_color.rgb = GOLD
ser.format.line.fill.background()
for ax in (ch.category_axis, ch.value_axis):
    ax.tick_labels.font.color.rgb = LIGHT
    ax.tick_labels.font.size = Pt(10)
add_text(s, Inches(8.3), Inches(1.8), Inches(4.6), Inches(0.5),
         "KEY OBSERVATION", size=14, bold=True, color=CYAN)
add_text(s, Inches(8.3), Inches(2.3), Inches(4.6), Inches(4.7),
         "The United States accounts for the plurality of identified vendors, "
         "followed by the global open-source ecosystem. South Korea and Japan "
         "form a secondary tier driven by consumer-electronics firmware CVEs.\n\n"
         "Note: 3,813 CVEs are vendor-agnostic or unmapped (\"Other\"). "
         "Geography is a weak severity predictor in our models — included for "
         "descriptive context rather than classification power.",
         size=13, color=LIGHT)

# Chart 4: Severity Distribution pie
s = content_slide("Severity Class Distribution", "7.4  THE TARGET VARIABLE")
cd = CategoryChartData()
cd.categories = ["Critical", "High", "Medium", "Low"]
cd.add_series("Count", (sev["CRITICAL"], sev["HIGH"], sev["MEDIUM"], sev["LOW"]))
ch = s.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT,
                         Inches(0.6), Inches(1.7), Inches(6.5), Inches(5.3),
                         cd).chart
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.RIGHT
ch.legend.font.color.rgb = WHITE
ch.legend.font.size = Pt(13)
ch.plots[0].has_data_labels = True
ch.plots[0].data_labels.show_percentage = True
ch.plots[0].data_labels.show_value = False
ch.plots[0].data_labels.font.color.rgb = WHITE
ch.plots[0].data_labels.font.size = Pt(12)
ch.plots[0].data_labels.font.bold = True
for i, c in enumerate([ACCENT, RGBColor(0xF9, 0x73, 0x16), GOLD, CYAN]):
    pt = ch.plots[0].series[0].points[i]
    pt.format.fill.solid(); pt.format.fill.fore_color.rgb = c
    pt.format.line.color.rgb = NAVY
add_text(s, Inches(7.5), Inches(1.8), Inches(5.4), Inches(0.5),
         "WHY THIS CHART MATTERS", size=14, bold=True, color=CYAN)
add_bullets(s, Inches(7.5), Inches(2.3), Inches(5.4), Inches(4.5), [
    "Visualizes the class imbalance driving all modeling decisions",
    "Critical (0.5%) is a rare-event problem — accuracy alone is misleading",
    "High is the modal class; a naive always-High baseline already hits ~49%",
    "Motivated our use of macro-F1 and per-class recall as key metrics",
    "Directly explains why we tuned for Critical recall specifically",
], size=13)

# Chart 5: Final model results (numbers match final_report.Rmd test-set metrics)
s = content_slide("Model Performance Comparison", "7.5  WHY RANDOM FOREST WAS SELECTED")
cd = CategoryChartData()
cd.categories = ["Decision Tree", "Random Forest", "SVM", "Logistic Reg."]
cd.add_series("Accuracy", (0.6445, 0.6894, 0.6969, 0.6953))
cd.add_series("Macro F1", (0.4321, 0.4681, 0.4915, 0.4949))
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,
                         Inches(0.6), Inches(1.7), Inches(7.5), Inches(5.3),
                         cd).chart
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.TOP
ch.legend.font.color.rgb = WHITE
ch.legend.font.size = Pt(12)
ch.plots[0].has_data_labels = True
ch.plots[0].data_labels.font.color.rgb = WHITE
ch.plots[0].data_labels.font.size = Pt(10)
ch.plots[0].data_labels.number_format = "0.00"
series_colors = [CYAN, GOLD]
for ser, col in zip(ch.plots[0].series, series_colors):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
    ser.format.line.fill.background()
for ax in (ch.category_axis, ch.value_axis):
    ax.tick_labels.font.color.rgb = LIGHT
    ax.tick_labels.font.size = Pt(11)
ch.value_axis.maximum_scale = 1.0
add_text(s, Inches(8.3), Inches(1.8), Inches(4.6), Inches(0.5),
         "WHY THIS VISUAL MATTERS", size=14, bold=True, color=CYAN)
add_bullets(s, Inches(8.3), Inches(2.3), Inches(4.6), Inches(4.7), [
    "All four models cluster between 64% and 70% accuracy — a narrow band",
    "The Accuracy-vs-F1 gap (≈0.20) exposes the cost of class imbalance",
    "SVM and Logistic Regression edge out on raw accuracy; Random Forest was selected for robustness, feature importance, and CV stability",
    "No model dominates — the choice is a tradeoff between interpretability, cost, and generalization",
], size=12)

# ---------- SECTION 8: CONCLUSION ----------
s = prs.slides.add_slide(BLANK)
section_header(s, "SECTION 8",
               "Conclusion",
               "Revisiting our research questions — with answers",
               glyph="✓")

s = content_slide("Answering Our Research Questions", "8.1  WHAT WE FOUND")
answers = [
    ("PRIMARY RQ",
     "Partially — CVSS attack-vector features predict severity class with ~69% test accuracy "
     "(Random Forest = 68.94%, Macro-F1 = 0.468). All four models cluster in a narrow 64–70% band, "
     "indicating real but bounded signal.",
     CYAN),
    ("SECONDARY RQ 1",
     "Impact sub-metrics (Confidentiality / Integrity / Availability) and attack vector "
     "dominate feature importance; scope and user-interaction add little incremental value.",
     GOLD),
    ("SECONDARY RQ 2",
     "Technology dominates CVE volume, but Manufacturing carries the highest "
     "average severity (7.40). Geography is descriptive context, not a strong predictor.",
     ACCENT),
]
top = Inches(1.7)
for label, text, color in answers:
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                               Inches(0.6), top, Inches(12.1), Inches(1.5))
    card.adjustments[0] = 0.08
    card.line.color.rgb = color; card.line.width = Pt(1.5)
    card.fill.solid(); card.fill.fore_color.rgb = DEEP
    add_text(s, Inches(0.9), top + Inches(0.12), Inches(3), Inches(0.4),
             label + "  →  ANSWERED", size=13, bold=True, color=color)
    add_text(s, Inches(0.9), top + Inches(0.52), Inches(11.5), Inches(0.95),
             text, size=15, color=WHITE)
    top += Inches(1.7)

s = content_slide("Future Analysis", "8.2  WHERE WE GO NEXT")
add_bullets(s, Inches(0.6), Inches(1.7), Inches(12.1), Inches(5.5), [
    "Extend to multi-year horizon (2016–2026) to test model stability over time",
    "Add XGBoost and LightGBM with Bayesian hyperparameter optimization",
    "SMOTE / class-weighted losses to directly address Critical-class imbalance",
    "NLP features from CVE descriptions using a pretrained transformer (CVE-BERT)",
    "Link CVEs to CISA KEV (Known Exploited Vulnerabilities) for exploitation-in-the-wild as an additional target",
    "Deploy as a real-time REST API for integration with SIEM/SOAR platforms",
], size=16)

s = content_slide("Reflection — Learning Outcomes", "8.3  WHAT WE LEARNED")
add_text(s, Inches(0.6), Inches(1.6), Inches(4.0), Inches(0.5),
         "WHAT WE LEARNED", size=14, bold=True, color=CYAN)
add_bullets(s, Inches(0.6), Inches(2.05), Inches(4.0), Inches(5.2), [
    "End-to-end pipeline: API → clean → engineer → model → deploy",
    "How to defend feature choices with sensitivity and permutation analyses",
    "Accuracy is deceptive under class imbalance — macro-F1 is essential",
    "Reproducibility is a build-time discipline, not an afterthought",
    "Random Forest is hard to beat for tabular, mixed-type data",
], size=13)

add_text(s, Inches(4.75), Inches(1.6), Inches(4.0), Inches(0.5),
         "WHAT WE DID NOT LEARN", size=14, bold=True, color=ACCENT)
add_bullets(s, Inches(4.75), Inches(2.05), Inches(4.0), Inches(5.2), [
    "Whether our model generalizes to CVEs outside 2024–2025",
    "Causal links between attack characteristics and real-world exploitation",
    "How severity predictions translate into measurable risk reduction",
    "Whether adversarial/noisy CVSS inputs degrade the model",
    "Long-horizon concept drift in the vulnerability landscape",
], size=13, bullet_color=ACCENT)

add_text(s, Inches(8.9), Inches(1.6), Inches(4.0), Inches(0.5),
         "WHAT WE WISH WE COVERED", size=14, bold=True, color=GOLD)
add_bullets(s, Inches(8.9), Inches(2.05), Inches(4.0), Inches(5.2), [
    "Deep-learning on CVE description text (transformer embeddings)",
    "Integration with exploit-availability feeds (ExploitDB, Metasploit)",
    "Cost-sensitive learning tied to business impact dollars",
    "Interactive SHAP explanations at the individual prediction level",
    "A formal user study with SOC analysts to validate usefulness",
], size=13, bullet_color=GOLD)

# Thank you slide
s = prs.slides.add_slide(BLANK)
add_bg(s)

# Background dot-grid texture (subtle corner clusters only)
add_dot_grid(s, Inches(0.5), Inches(0.5), 10, 6, dot=0.07, gap=0.32, color=DEEP, alpha_fade=False)
add_dot_grid(s, Inches(9.5), Inches(5.5), 10, 6, dot=0.07, gap=0.32, color=DEEP, alpha_fade=False)

# Top + bottom horizontal accent bars
for y in (Inches(0.0), Inches(7.35)):
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), y, SW, Inches(0.15))
    bar.line.fill.background()
    bar.fill.solid(); bar.fill.fore_color.rgb = CYAN

# Centered shield/check medallion
shield = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(5.67), Inches(0.9),
                             Inches(2.0), Inches(2.0))
shield.line.color.rgb = CYAN; shield.line.width = Pt(3)
shield.fill.solid(); shield.fill.fore_color.rgb = DEEP
add_text(s, Inches(5.67), Inches(0.9), Inches(2.0), Inches(2.0), "✓",
         size=72, bold=True, color=CYAN, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

# Three colored bars (vertical)
for i, c in enumerate([CYAN, ACCENT, GOLD]):
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.85 + i*0.25),
                              Inches(3.3), Inches(0.15), Inches(0.6))
    bar.line.fill.background()
    bar.fill.solid(); bar.fill.fore_color.rgb = c

add_text(s, Inches(0.6), Inches(4.1), Inches(12), Inches(1.5),
         "Thank You", size=72, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.6), Inches(5.4), Inches(12), Inches(0.6),
         "Questions & Discussion", size=22, color=LIGHT, align=PP_ALIGN.CENTER)

# Three colorful pills with project tags
tags = [("CYBERTHREAT ANALYSIS", CYAN),
        ("DATA EXPLORATORY FINAL", GOLD),
        ("APRIL 2026", ACCENT)]
total = Inches(2.6) * 3 + Inches(0.3) * 2
left = (SW - total) // 2
for label, col in tags:
    pill = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(6.3),
                               Inches(2.6), Inches(0.5))
    pill.adjustments[0] = 0.5
    pill.line.color.rgb = col; pill.line.width = Pt(1)
    pill.fill.solid(); pill.fill.fore_color.rgb = NAVY
    add_text(s, left, Inches(6.3), Inches(2.6), Inches(0.5),
             label, size=11, bold=True, color=col,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    left += Inches(2.9)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"Saved: {OUT}  ({OUT.stat().st_size/1024:.1f} KB, {len(prs.slides)} slides)")
