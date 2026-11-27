"""Tests for the Week 4 downloads: written plan, JHA, Excel, calendar."""
from datetime import date
from io import BytesIO
from pathlib import Path

import openpyxl
import pytest
from docx import Document

from acclimatization import calendar
from exports import calendar_ics, schedule_xlsx
from jha import build_jha
from loaders import load_roster
from plan import NOT_LEGAL_ADVICE, build_plan, to_bytes
from triggers import daily_triggers, load_rules, rule_for_state
from weather import load_station_csv
from workrest import add_work_rest, band_table

ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 11, 27)
SURVEY = {
    "state": "MA", "setting": "Outdoors", "industry": "Landscaping",
    "sun": "full", "sun_label": "Full sun", "workload": "moderate",
    "clothing": "normal", "clothing_label": "Normal work clothes",
    "shade": "Natural (trees)", "water_minutes": 2, "crew_size": 8, "shift_hours": 8,
    "languages": ["English", "Spanish"], "er": "Sample Hospital", "rule_note": "",
}
SECTIONS = ["heat triggers", "Drinking water", "Shade", "Rest breaks", "Slow start",
            "Watching for heat illness", "Emergency response", "Training", "Records"]


@pytest.fixture(scope="module")
def data():
    rules, rules_date = load_rules()
    roster = load_roster(ROOT / "sample_roster.csv")
    weather = load_station_csv(ROOT / "sample_weather.csv")
    return rules, rules_date, roster, weather


def make_plan(data, state):
    rules, rules_date, roster, weather = data
    rule = rules[rule_for_state(state)[0]]
    days = daily_triggers(weather, rule)
    cal = calendar(roster, date(2025, 6, 21))
    return build_plan(rule, SURVEY, days, cal, rules_date, TODAY), rule


def all_text(doc):
    text = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for row in t.rows:
            text += [c.text for c in row.cells]
    return "\n".join(text)


@pytest.mark.parametrize("state", ["MA", "CA", "OR", "WA", "MD"])
def test_plan_has_every_section_and_its_source(data, state):
    doc, rule = make_plan(data, state)
    text = all_text(doc)
    headings = [p.text for p in doc.paragraphs if p.style.name == "Heading 2"]
    assert len(headings) == 9
    for name in SECTIONS:
        assert any(name in h for h in headings), name
    assert text.count("Source:") >= 10          # one per section, plus the rule itself
    assert rule["source_url"] in text


def test_plan_footer_has_date_rule_version_and_notice(data):
    doc, rule = make_plan(data, "MA")
    footer = doc.sections[0].footer.paragraphs[0].text
    assert "2026-11-27" in footer and rule["name"] in footer
    assert "Rules file reviewed 2026-11-13" in footer
    assert NOT_LEGAL_ADVICE in footer


def test_plan_uses_rule_numbers(data):
    ca = all_text(make_plan(data, "CA")[0])
    assert "80F air temperature" in ca and "95F air temperature" in ca
    ma = all_text(make_plan(data, "MA")[0])
    assert "80F heat index" in ma and "90F heat index" in ma
    assert "1 quart per worker per hour" in ma


def test_plan_includes_slow_start_calendar(data):
    text = all_text(make_plan(data, "MA")[0])
    assert "20% (1.6 h)" in text                # W001 on day 1


def test_plan_downloads_as_word_file(data):
    doc, _ = make_plan(data, "MA")
    reopened = Document(BytesIO(to_bytes(doc)))
    assert reopened.paragraphs[0].text == "Heat Illness Prevention Plan"


def test_jha_one_page_per_job(data):
    roster = data[2]
    doc = build_jha(roster["job"], TODAY)
    titles = [p.text for p in doc.paragraphs if p.text.startswith("Job Hazard Analysis:")]
    assert len(titles) == roster["job"].nunique() == 10
    assert len(doc.tables) == 10
    assert "slow-start" in all_text(doc)


def test_xlsx_has_four_sheets(data):
    rules, rules_date, roster, weather = data
    rule = rules["federal_osha_proposed"]
    days = daily_triggers(weather, rule)
    hourly = add_work_rest(weather)
    cal = calendar(roster, date(2025, 6, 21))
    wb = openpyxl.load_workbook(BytesIO(schedule_xlsx(days, band_table(), hourly, cal, rule["name"], TODAY)))
    assert wb.sheetnames == ["Daily triggers", "Heat index bands", "Work-rest by hour", "Slow start"]
    assert "Heat Shield" in wb["Slow start"]["A1"].value
    assert wb["Work-rest by hour"].max_row == 3 + 168     # notice, blank, header, 168 hours


def test_ics_calendar(data):
    roster = data[2]
    ics = calendar_ics(roster, date(2025, 6, 21), days=7).decode("utf-8")
    assert ics.startswith("BEGIN:VCALENDAR") and ics.rstrip().endswith("END:VCALENDAR")
    assert "SUMMARY:W001: 20% in the heat (1.6 h)" in ics
    assert "DTSTART:20250622T070000" in ics and "DTEND:20250622T083600" in ics   # 1.6 h from 7 am
    assert all(len(line) <= 75 for line in ics.split("\r\n"))
    assert ics.count("BEGIN:VEVENT") == ics.count("END:VEVENT") > 0


def test_calendar_events_use_worker_ids_only(data):
    """Every event is labelled with a worker_id code like W001, never a name."""
    roster = data[2]
    ics = calendar_ics(roster, date(2025, 6, 21)).decode("utf-8")
    summaries = [line for line in ics.splitlines() if line.startswith("SUMMARY:")]
    assert summaries and all(line[len("SUMMARY:"):].startswith("W0") for line in summaries)
