"""Worker documents for Heat Shield, in English and Spanish.

- wallet_card_pdf:   2 pages. Print double-sided and cut: 4 cards,
                     English on the front, Spanish on the back.
- summary_pdf:       one-page wall summary, one page per language
- toolbox_talk_pdf / toolbox_talk_docx: 10-minute talk + sign-in sheet

All the words come from worker_text.py.
"""

from datetime import date
from io import BytesIO

from docx import Document
from docx.enum.text import WD_BREAK
from docx.shared import Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (Frame, KeepInFrame, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

from plan import VERSION
from worker_text import REST_BANDS, SPANISH_REVIEWED, TEXT

LANGS = ["en", "es"]
RED = colors.HexColor("#B00020")
ORANGE = colors.HexColor("#E65100")

_base = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=_base["Title"], fontSize=18, spaceAfter=6)
H = ParagraphStyle("h", parent=_base["Heading3"], spaceBefore=6, spaceAfter=2)
BODY = ParagraphStyle("b", parent=_base["BodyText"], fontSize=11, leading=14)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=8, leading=10, textColor=colors.grey)
CARD_H = ParagraphStyle("ch", parent=BODY, fontName="Helvetica-Bold", fontSize=9, leading=11, spaceBefore=4)
CARD = ParagraphStyle("c", parent=BODY, fontSize=8, leading=10)


def _draft(lang):
    """Spanish shows a draft warning until a fluent speaker has reviewed it."""
    return TEXT[lang]["draft_note"] if lang == "es" and not SPANISH_REVIEWED else ""


def _footer_text(lang, today, rule_name=""):
    t = TEXT[lang]
    parts = [f"Heat Shield v{VERSION}", str(today)]
    if rule_name:
        parts.append(rule_name)
    if _draft(lang):
        parts.append(_draft(lang))
    return " | ".join(parts) + ". " + t["not_legal_advice"]


# ---------------- Wallet card ----------------
def _card_story(lang, er):
    t = TEXT[lang]
    story = [Paragraph(t["card_title"], ParagraphStyle("ct", parent=CARD_H, fontSize=11, leading=13))]
    if _draft(lang):
        story.append(Paragraph(_draft(lang), SMALL))
    story += [Paragraph(f'<font color="#B00020">{t["card_stroke_title"]}</font>', CARD_H)]
    story += [Paragraph("&bull; " + s, CARD) for s in t["card_stroke_signs"]]
    story += [Paragraph("<b>" + t["card_stroke_do"] + "</b>", CARD)]
    story += [Paragraph(f'<font color="#E65100">{t["card_exhaust_title"]}</font>', CARD_H)]
    story += [Paragraph("&bull; " + s, CARD) for s in t["card_exhaust_signs"]]
    story += [Paragraph("<b>" + t["card_exhaust_do"] + "</b>", CARD)]
    story += [Paragraph(t["card_911_title"], CARD_H), Paragraph(t["card_911_words"], CARD)]
    story += [Paragraph(t["card_get_title"], CARD_H)]
    story += [Paragraph("&bull; " + s, CARD) for s in t["card_get"]]
    story += [Paragraph("<b>" + t["card_right"] + "</b>", CARD), Paragraph(t["card_osha"], CARD)]
    story += [Paragraph(f'{t["card_er"]} {er or "________________"}', CARD)]
    return story


def wallet_card_pdf(er="", today=None):
    """4 cards per page. Page 1 English, page 2 Spanish.

    All 4 cards on a page are the same, so the front and back line up
    whichever way the printer flips the paper.
    """
    today = today or date.today()
    buf = BytesIO()
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(buf, pagesize=letter)
    w, h = letter
    cw, ch = w / 2, h / 2                     # each card is 4.25 x 5.5 inches
    for lang in LANGS:
        for col in range(2):
            for row in range(2):
                x, y = col * cw, row * ch
                frame = Frame(x + 0.25 * inch, y + 0.3 * inch, cw - 0.5 * inch, ch - 0.5 * inch,
                              leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
                frame.addFromList([KeepInFrame(cw - 0.5 * inch, ch - 0.5 * inch,
                                               _card_story(lang, er), mode="shrink")], c)
        c.setDash(3, 3)                       # dashed cut lines
        c.setStrokeColor(colors.grey)
        c.line(cw, 0, cw, h)
        c.line(0, ch, w, ch)
        c.setFont("Helvetica", 6)
        c.drawString(0.25 * inch, 0.12 * inch, _footer_text(lang, today)[:160])
        c.showPage()
    c.save()
    return buf.getvalue()


# ---------------- Wall summary ----------------
def summary_pdf(initial, high, er="", rule_name="", measure="heat_index", today=None):
    """One page per language: triggers, rest table, slow start, emergency.

    measure: "heat_index" or "air_temp" (California and Washington use air temperature).
    """
    today = today or date.today()
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    story = []
    for i, lang in enumerate(LANGS):
        t = TEXT[lang]
        if i:
            story.append(PageBreak())
        story.append(Paragraph(t["summary_title"], TITLE))
        if _draft(lang):
            story.append(Paragraph(_draft(lang), SMALL))
        story.append(Paragraph(t["summary_triggers"].format(
            measure=t["measure_" + measure], initial=initial, high=high), BODY))
        story.append(Paragraph(t["summary_rest_title"], H))
        table = Table([[a, b] for a, b in REST_BANDS[lang]], colWidths=[1.6 * inch, 3.4 * inch])
        table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                                   ("FONTSIZE", (0, 0), (-1, -1), 12),
                                   ("BACKGROUND", (0, 2), (-1, -1), colors.HexColor("#FFF3E0"))]))
        story += [table, Paragraph(t["summary_slow_title"], H), Paragraph(t["summary_slow"], BODY)]
        story.append(Paragraph(t["summary_emergency_title"], H))
        box = Table([[Paragraph(f'<font color="white"><b>{t["summary_emergency"]}</b></font>', BODY)]],
                    colWidths=[6.5 * inch])
        box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), RED), ("PADDING", (0, 0), (-1, -1), 8)]))
        story += [box, Spacer(1, 6), Paragraph(f'{t["card_er"]} {er or "________________"}', BODY),
                  Paragraph(t["card_osha"], BODY), Spacer(1, 12),
                  Paragraph(_footer_text(lang, today, rule_name), SMALL)]
    doc.build(story)
    return buf.getvalue()


# ---------------- Toolbox talk ----------------
SIGNIN_ROWS = 15


def toolbox_talk_pdf(today=None):
    """English talk, Spanish talk, then a blank sign-in sheet."""
    today = today or date.today()
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    story = []
    for lang in LANGS:
        t = TEXT[lang]
        story.append(Paragraph(t["talk_title"], TITLE))
        if _draft(lang):
            story.append(Paragraph(_draft(lang), SMALL))
        for heading, words in t["talk_sections"]:
            story += [Paragraph(heading, H), Paragraph(words, BODY)]
        story += [Spacer(1, 10), Paragraph(_footer_text(lang, today), SMALL), PageBreak()]
    en, es = TEXT["en"], TEXT["es"]
    story.append(Paragraph(f'{en["signin_title"]} / {es["signin_title"]}', TITLE))
    header = [f"{a} / {b}" for a, b in zip(en["signin_columns"], es["signin_columns"])]
    table = Table([header] + [[""] * 4 for _ in range(SIGNIN_ROWS)],
                  colWidths=[1.1 * inch, 2.2 * inch, 2.0 * inch, 1.6 * inch], rowHeights=[30] + [26] * SIGNIN_ROWS)
    table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                               ("FONTSIZE", (0, 0), (-1, 0), 8),
                               ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FFE699"))]))
    story += [table, Spacer(1, 8), Paragraph(_footer_text("en", today), SMALL)]
    doc.build(story)
    return buf.getvalue()


def toolbox_talk_docx(today=None):
    """Same talk as a Word file, so a supervisor can edit it."""
    today = today or date.today()
    doc = Document()
    doc.styles["Normal"].font.size = Pt(11)
    for lang in LANGS:
        t = TEXT[lang]
        doc.add_heading(t["talk_title"], level=1)
        if _draft(lang):
            doc.add_paragraph(_draft(lang)).runs[0].italic = True
        for heading, words in t["talk_sections"]:
            doc.add_heading(heading, level=3)
            doc.add_paragraph(words)
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    en, es = TEXT["en"], TEXT["es"]
    doc.add_heading(f'{en["signin_title"]} / {es["signin_title"]}', level=1)
    table = doc.add_table(rows=1 + SIGNIN_ROWS, cols=4)
    table.style = "Table Grid"
    for i, (a, b) in enumerate(zip(en["signin_columns"], es["signin_columns"])):
        table.rows[0].cells[i].text = f"{a} / {b}"
    doc.sections[0].footer.paragraphs[0].text = _footer_text("en", today)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()