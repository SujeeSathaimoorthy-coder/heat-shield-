"""Make the sample packets in the examples/ folder.

Three sample plans from the same made-up landscaping crew, the sample roster,
and the real Boston heat wave of June 21-27, 2025:
  1. Massachusetts (uses the federal OSHA proposed rule)
  2. California outdoor rule
  3. Oregon rule

Run it:  python make_examples.py
"""

from datetime import date
from pathlib import Path

from acclimatization import calendar
from exports import calendar_ics, schedule_xlsx
from jha import build_jha
from loaders import load_roster
from plan import build_plan
from triggers import daily_triggers, load_rules, rule_for_state, triggers
from weather import load_station_csv
from worker_docs import summary_pdf, toolbox_talk_pdf, wallet_card_pdf
from workrest import add_work_rest, band_table

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "examples"

# Made-up site survey answers (no real business)
SURVEY = {
    "setting": "Outdoors",
    "industry": "Landscaping",
    "sun": "full", "sun_label": "Full sun",
    "workload": "moderate",
    "clothing": "normal", "clothing_label": "Normal work clothes",
    "shade": "Structure (tent, building)",
    "water_minutes": 2,
    "crew_size": 25,
    "shift_hours": 8,
    "languages": ["English", "Spanish", "Portuguese", "Haitian Creole", "Vietnamese"],
    "er": "the nearest hospital emergency room (sample)",
}


def make_packet(state, rules, rules_date, roster, weather, today):
    rule_id, note = rule_for_state(state)
    rule = rules[rule_id]
    survey = {**SURVEY, "state": state, "rule_note": note}

    days = daily_triggers(weather, rule, survey["clothing"])
    hourly = add_work_rest(weather, survey["workload"], survey["clothing"], survey["sun"])
    first_day = min(days["date"])
    cal = calendar(roster, first_day, days=len(days), shift_hours=survey["shift_hours"])

    name = f"{state.lower()}_{rule_id}"
    build_plan(rule, survey, days, cal, rules_date, today).save(OUT / f"plan_{name}.docx")
    (OUT / f"schedule_{name}.xlsx").write_bytes(
        schedule_xlsx(days, band_table(), hourly, cal, rule["name"], today))
    lines = triggers(rule, survey["clothing"])
    (OUT / f"summary_{name}.pdf").write_bytes(
        summary_pdf(lines[0][2], lines[-1][2], survey["er"], rule["name"], lines[0][1], today))
    print(f"  {name}: plan + schedule + wall summary")
    return first_day, len(days)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rules, rules_date = load_rules()
    roster = load_roster(ROOT / "sample_roster.csv")
    weather = load_station_csv(ROOT / "sample_weather.csv")
    today = date.today()

    print("Making sample packets in examples/ ...")
    for state in ["MA", "CA", "OR"]:
        first_day, n_days = make_packet(state, rules, rules_date, roster, weather, today)

    # The JHA and the calendar file are the same for all three
    build_jha(roster["job"], today).save(OUT / "jha_sample_crew.docx")
    (OUT / "slow_start_calendar.ics").write_bytes(
        calendar_ics(roster, first_day, n_days, SURVEY["shift_hours"]))
    (OUT / "wallet_card.pdf").write_bytes(wallet_card_pdf(today=today))
    (OUT / "toolbox_talk.pdf").write_bytes(toolbox_talk_pdf(today))
    print("  jha_sample_crew.docx + slow_start_calendar.ics + wallet_card.pdf + toolbox_talk.pdf")
    print("Done:", len(list(OUT.iterdir())), "files")
