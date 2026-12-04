"""Tests for the Week 5 worker documents: wallet card, wall summary, toolbox talk."""
import re
from io import BytesIO

from docx import Document

from readability import grade_level
from worker_docs import summary_pdf, toolbox_talk_docx, toolbox_talk_pdf, wallet_card_pdf
from worker_text import REST_BANDS, SPANISH_REVIEWED, TEXT
from workrest import OREGON_BANDS


def page_count(pdf_bytes):
    """Count pages in a PDF made by ReportLab."""
    return len(re.findall(rb"/Type /Page\b(?!s)", pdf_bytes))


def english_worker_text():
    t = TEXT["en"]
    return " ".join([*t["card_stroke_signs"], t["card_stroke_do"], *t["card_exhaust_signs"],
                     t["card_exhaust_do"], *t["card_get"], t["card_right"], t["summary_slow"],
                     t["summary_emergency"], *[w for _, w in t["talk_sections"]]])


# ---------- Both languages ----------
def test_spanish_has_every_english_item():
    assert set(TEXT["es"]) == set(TEXT["en"])
    for key, value in TEXT["en"].items():
        if isinstance(value, list):
            assert len(TEXT["es"][key]) == len(value), key


def test_spanish_is_marked_as_draft_until_reviewed():
    if not SPANISH_REVIEWED:
        assert "BORRADOR" in TEXT["es"]["draft_note"]


def test_rest_bands_match_the_engine():
    """The worker table must use the same numbers as workrest.py (Oregon Table 2)."""
    for lang in ("en", "es"):
        rows = REST_BANDS[lang]
        assert len(rows) == 6
        rest_words = [r[1] for r in rows[2:]]
        minutes = [int(re.match(r"(\d+)", w).group(1)) for w in rest_words]
        assert minutes == [10, 20, 30, 40]                   # 10 min/2 h, then 20, 30, 40 per hour
    assert [b[0] for b in reversed(OREGON_BANDS)] == [90, 95, 100, 105]


def test_english_is_easy_to_read():
    """Brief C3: English worker materials at or below 8th grade."""
    assert grade_level(english_worker_text()) <= 8


def test_reading_level_tool_works():
    assert grade_level("Drink water. Rest in the shade.") < 3
    assert grade_level("Physiological considerations necessitate comprehensive occupational evaluation.") > 12


# ---------- PDFs and Word files ----------
def test_wallet_card_is_two_pages():
    pdf = wallet_card_pdf("Sample Hospital")
    assert pdf.startswith(b"%PDF") and page_count(pdf) == 2


def test_summary_is_one_page_per_language():
    pdf = summary_pdf(80, 90, "Sample Hospital", "Federal OSHA proposed heat rule")
    assert page_count(pdf) == 2


def test_summary_works_for_air_temperature_rules():
    pdf = summary_pdf(80, 95, "", "California outdoor heat illness rule (8 CCR 3395)", measure="air_temp")
    assert page_count(pdf) == 2


def test_toolbox_talk_pdf_has_both_languages_and_sign_in():
    assert page_count(toolbox_talk_pdf()) == 3               # English, Spanish, sign-in sheet


def test_toolbox_talk_word_file():
    doc = Document(BytesIO(toolbox_talk_docx()))
    headings = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading 1")]
    assert TEXT["en"]["talk_title"] in headings and TEXT["es"]["talk_title"] in headings
    assert len(doc.tables) == 1 and len(doc.tables[0].rows) == 16   # header + 15 blank lines
    assert "not replace" in doc.sections[0].footer.paragraphs[0].text