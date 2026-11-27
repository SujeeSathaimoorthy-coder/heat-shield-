"""Excel and calendar (ICS) downloads for Heat Shield.

- schedule_xlsx: one Excel file with 4 sheets (daily triggers, heat index
  bands, hour-by-hour work/rest, slow-start calendar)
- calendar_ics:  the slow-start calendar as events for Google/Outlook calendars

Privacy: only worker_id codes (like W001) go into these files, never names.
"""

from datetime import date, datetime, timedelta
from io import BytesIO

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from acclimatization import worker_status
from plan import NOT_LEGAL_ADVICE, VERSION

NEWLINE = "\r\n"          # calendar files must use this kind of line ending


def schedule_xlsx(days, bands, hourly, calendar_table, rule_name, today=None):
    """Excel file as bytes."""
    today = today or date.today()
    sheets = {
        "Daily triggers": days,
        "Heat index bands": pd.DataFrame(bands),
        "Work-rest by hour": hourly[["time", "temp_f", "rh", "heat_index", "advice", "source"]],
        "Slow start": calendar_table if calendar_table is not None and len(calendar_table)
        else pd.DataFrame({"note": ["No workers need a slow start in these dates."]}),
    }
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for name, table in sheets.items():
            table.to_excel(writer, sheet_name=name, index=False, startrow=2)
            ws = writer.sheets[name]
            ws["A1"] = f"Heat Shield v{VERSION} | {rule_name} | made {today} | {NOT_LEGAL_ADVICE}"
            ws["A1"].font = Font(italic=True, size=9)
            for cell in ws[3]:                                   # header row
                cell.font = Font(bold=True)
                cell.fill = PatternFill("solid", fgColor="FFE699")
            for i, col in enumerate(table.columns, start=1):     # column widths
                longest = max([len(str(col))] + [len(str(v)) for v in table[col].head(50)])
                ws.column_dimensions[get_column_letter(i)].width = min(longest + 2, 60)
            ws.freeze_panes = "A4"
    return buf.getvalue()


def _ics_text(text):
    """Calendar files need commas, semicolons and backslashes marked with a backslash."""
    return str(text).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")


def _fold(line):
    """Calendar lines longer than 75 characters are split; each new part starts with a space."""
    parts = []
    while len(line) > 75:
        parts.append(line[:75])
        line = " " + line[75:]
    parts.append(line)
    return NEWLINE.join(parts)


def calendar_ics(roster, first_day, days=7, shift_hours=8, shift_start_hour=7):
    """Slow-start calendar as an .ics file (bytes).

    One event per worker per day while they are below 100%. The event lasts
    as long as the worker should spend in the heat that day.
    """
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Heat Shield//Slow start calendar//EN",
             "CALSCALE:GREGORIAN"]
    for _, worker in roster.iterrows():
        for i in range(days):
            day = first_day + timedelta(days=i)
            pct, kind = worker_status(worker, day)
            if pct is None or pct == 100:
                continue
            hours = shift_hours * pct / 100
            start = datetime(day.year, day.month, day.day, shift_start_hour)
            end = start + timedelta(minutes=round(hours * 60))
            about = (f"{kind.capitalize()} worker ({worker['job']}, {worker['site']}). "
                     f"Slow start from NIOSH 2016-106 Table 4-1. {NOT_LEGAL_ADVICE}")
            lines += [
                "BEGIN:VEVENT",
                f"UID:{worker['worker_id']}-{day:%Y%m%d}@heat-shield",
                f"DTSTAMP:{stamp}",
                f"DTSTART:{start:%Y%m%dT%H%M%S}",
                f"DTEND:{end:%Y%m%dT%H%M%S}",
                f"SUMMARY:{_ics_text(worker['worker_id'])}: {pct}% in the heat ({hours:.1f} h)",
                f"DESCRIPTION:{_ics_text(about)}",
                "END:VEVENT",
            ]
    lines.append("END:VCALENDAR")
    return (NEWLINE.join(_fold(x) for x in lines) + NEWLINE).encode("utf-8")
