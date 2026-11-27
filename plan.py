"""Written Heat Illness Prevention Plan (Word file) for Heat Shield.

One section per rule element: triggers, water, shade, rest, slow start,
watching workers, emergencies, training, records. Each section says what the
rule requires, what this site will do, and the source.

Where the chosen rule has no specific requirement for a section, the plan
uses NIOSH guidance and says so.
"""

from datetime import date
from io import BytesIO

from docx import Document
from docx.shared import Pt

from workrest import OREGON_SOURCE, band_table

VERSION = "0.4"
NOT_LEGAL_ADVICE = ("Heat Shield helps you plan for heat safety. It does not replace a licensed "
                    "safety professional or an attorney.")
NIOSH_URL = "https://www.cdc.gov/niosh/docs/2016-106/pdfs/2016-106.pdf"
NIOSH = "NIOSH 2016-106 (recommended standard)"

# Sections 6-9 are not in heat_rules.yaml yet, so the plan says so honestly
NOT_IN_RULES_FILE = ("Heat Shield's rules file does not list this part of the rule yet. "
                     "This section follows NIOSH guidance.")


def _first(rule, *keys):
    """The first of these yaml fields that the rule has, or None."""
    for k in keys:
        if k in rule:
            return rule[k]
    return None


def _trigger_words(rule, clothing):
    """Plain words for the rule's two trigger lines."""
    from triggers import triggers
    lines = triggers(rule, clothing)
    if not lines:
        return "This rule has no number that starts it."
    parts = []
    for name, measure, value in lines:
        what = "heat index" if measure == "heat_index" else "air temperature"
        parts.append(f"{name}: {value}F {what}")
    return "; ".join(parts) + "."


def _source_line(doc, text):
    p = doc.add_paragraph()
    run = p.add_run("Source: " + text)
    run.italic = True
    run.font.size = Pt(9)


def _section(doc, number, title, rule_says, site_does, source):
    doc.add_heading(f"{number}. {title}", level=2)
    p = doc.add_paragraph()
    p.add_run("What the rule says: ").bold = True
    p.add_run(rule_says)
    p = doc.add_paragraph()
    p.add_run("What we will do at this site: ").bold = True
    p.add_run(site_does)
    _source_line(doc, source)


def _table(doc, df_or_rows, columns=None):
    """Add a simple table from a pandas table or a list of dicts."""
    rows = df_or_rows.to_dict("records") if hasattr(df_or_rows, "to_dict") else df_or_rows
    if not rows:
        return
    columns = columns or list(rows[0].keys())
    table = doc.add_table(rows=1, cols=len(columns))
    table.style = "Light Grid Accent 1"
    for i, c in enumerate(columns):
        table.rows[0].cells[i].text = str(c).replace("_", " ")
    for r in rows:
        cells = table.add_row().cells
        for i, c in enumerate(columns):
            value = r.get(c, "")
            cells[i].text = "" if value is None else str(value)
    for row in table.rows:
        for cell in row.cells:
            for par in cell.paragraphs:
                for run in par.runs:
                    run.font.size = Pt(8)


def _footer(doc, rule, rules_date, today):
    footer = doc.sections[0].footer.paragraphs[0]
    footer.text = (f"Made with Heat Shield v{VERSION} on {today}. Rule: {rule['name']}. "
                   f"Rules file reviewed {rules_date}. {NOT_LEGAL_ADVICE}")
    for run in footer.runs:
        run.font.size = Pt(8)


def build_plan(rule, survey, days, calendar_table, rules_date, today=None):
    """Make the plan. Returns a python-docx Document.

    rule:            one block from heat_rules.yaml
    survey:          dict of the site survey answers (see app.py)
    days:            table from triggers.daily_triggers
    calendar_table:  table from acclimatization.calendar (can be empty)
    """
    today = today or date.today()
    doc = Document()
    doc.styles["Normal"].font.size = Pt(10.5)

    doc.add_heading("Heat Illness Prevention Plan", level=0)
    doc.add_paragraph(
        f"Work site: {survey['industry']} crew, {survey['state']} "
        f"({survey['setting'].lower()} work). Crew size: {survey['crew_size']}. "
        f"Shift: {survey['shift_hours']} hours. Languages: {', '.join(survey['languages']) or 'not given'}.")
    doc.add_paragraph(
        f"Rule this plan follows: {rule['name']}. Status: {rule.get('status', '').replace('_', ' ')}.")
    if survey.get("rule_note"):
        doc.add_paragraph(survey["rule_note"])
    doc.add_paragraph(
        f"This plan assumes {survey['workload']} work in {survey['clothing_label'].lower()}, "
        f"mostly in {survey['sun_label'].lower()}. If the work changes, make a new plan.")
    _source_line(doc, rule["source_url"] + f" (checked {rule.get('verified_on')})")

    source = rule["source_url"]
    rule_short = rule["name"]

    # 1. Triggers
    _section(doc, 1, "When this plan starts (heat triggers)",
             _trigger_words(rule, survey["clothing"]),
             "A supervisor checks the heat index forecast every morning and again at midday, "
             "using the OSHA-NIOSH Heat Safety Tool app or the National Weather Service. "
             "The days below are from the weather used to make this plan.",
             f"{rule_short}: {source}")
    _table(doc, days, ["date", "max_temp_f", "max_heat_index", "trigger_reached", "from", "niosh_heat_alert"])

    # 2. Water
    water = rule.get("water")
    _section(doc, 2, "Drinking water",
             water or "This rule has no amount. NIOSH says 1 cup (8 oz) every 15-20 minutes.",
             f"Cool drinking water is free and within {survey['water_minutes']} minutes' walk of every "
             "worker. Supervisors remind workers to drink before they feel thirsty.",
             f"{rule_short}: {source}" if water else f"{NIOSH}, p. viii: {NIOSH_URL}")

    # 3. Shade
    _section(doc, 3, "Shade and cool-down areas",
             "Shade or a cool-down area must be ready once the initial heat trigger is reached."
             if rule.get("status") != "no_standard" else "No state rule. NIOSH recommends shade or cool areas for rest.",
             f"Shade for breaks: {survey['shade']}. It must be big enough for everyone on break at once. "
             "Any worker may rest in the shade when they feel too hot, at any time.",
             f"{rule_short}: {source}")

    # 4. Rest breaks
    rest = _first(rule, "rest_high_heat", "rest")
    _section(doc, 4, "Rest breaks",
             rest or "This rule has no fixed schedule.",
             "We follow the schedule with the most rest: the heat index table below, or the NIOSH table "
             f"for {survey['workload']} work. Rest breaks are paid and taken in the shade.",
             f"{rule_short}: {source}; {OREGON_SOURCE}; NIOSH 2016-106 p. 76-77")
    _table(doc, band_table())

    # 5. Slow start (acclimatization)
    acclim = _first(rule, "acclimatization_new_worker", "acclimatization")
    _section(doc, 5, "Slow start for new and returning workers",
             acclim or "No state rule. NIOSH: 20% on day 1, then up to 20% more each day.",
             "New workers: 20%, 40%, 60%, 80%, then 100% of the shift in the heat. Workers back after a week "
             "or more away: 50%, 60%, 80%, then 100%. The calendar below is for this crew.",
             f"{rule_short}: {source}; {NIOSH}, Table 4-1, p. 34")
    if calendar_table is not None and len(calendar_table):
        _table(doc, calendar_table)
    else:
        doc.add_paragraph("No workers need a slow start in these dates.")

    # 6. Watching workers
    _section(doc, 6, "Watching for heat illness",
             NOT_IN_RULES_FILE,
             "Workers use a buddy system. A supervisor checks on every new or returning worker "
             "at least every 2 hours. Warning signs: headache, dizziness, heavy sweating or no sweating, "
             "confusion, throwing up.",
             f"{NIOSH}: {NIOSH_URL}")

    # 7. Emergencies
    er = survey.get("er") or "(write the nearest emergency room here)"
    _section(doc, 7, "Emergency response",
             NOT_IN_RULES_FILE,
             f"If a worker is confused, faints, or stops sweating: call 911, then cool them right away "
             f"(shade, cold water, ice on neck and armpits). Never leave them alone. "
             f"Nearest emergency room: {er}. Every supervisor knows the site address to give 911.",
             f"{NIOSH}: {NIOSH_URL}")

    # 8. Training
    langs = ", ".join(survey["languages"]) or "the languages workers speak"
    _section(doc, 8, "Training",
             NOT_IN_RULES_FILE,
             f"Every worker gets heat training on their first day and before each summer, in {langs}. "
             "The 10-minute toolbox talk and the wallet card cover signs of heat illness, water, rest, "
             "shade, and the right to take a break.",
             f"{NIOSH}: {NIOSH_URL}")

    # 9. Records
    _section(doc, 9, "Records",
             NOT_IN_RULES_FILE,
             "Keep this plan, the training sign-in sheets, and heat forecasts for each hot day for at "
             "least one year. Do not write workers' health details in these records.",
             f"{NIOSH}: {NIOSH_URL}")

    _footer(doc, rule, rules_date, today)
    return doc


def to_bytes(doc):
    """Word file as bytes, for a download button."""
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
