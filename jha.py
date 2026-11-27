"""Job Hazard Analysis (JHA) sheets for Heat Shield (Word file).

One page per job, in the format of OSHA's JHA booklet (OSHA 3071):
job steps, the heat hazards in each step, and the controls.
Heat controls are filled in; the supervisor adds the job's other hazards.

Source for the format: OSHA 3071, Job Hazard Analysis
https://www.osha.gov/sites/default/files/publications/osha3071.pdf
"""

from datetime import date
from io import BytesIO

from docx import Document
from docx.enum.text import WD_BREAK
from docx.shared import Pt

from plan import NOT_LEGAL_ADVICE, VERSION

OSHA_3071_URL = "https://www.osha.gov/sites/default/files/publications/osha3071.pdf"

# (step, heat hazard, controls). Controls follow the hierarchy of controls:
# change the work first, then the schedule, then what workers wear.
HEAT_STEPS = [
    ("Before the shift: check the heat forecast",
     "Not knowing a hot day is coming",
     "Check the heat index each morning. Plan heavy work for the cooler early hours."),
    ("Start of shift: set up the site",
     "No water or shade ready when work starts",
     "Set up cool water and shade before work starts. Water within a short walk of every worker."),
    ("Doing the work: {job}",
     "Body heats up from hard work, sun, and hot surfaces",
     "Follow the work/rest schedule. Rotate heavy tasks. Use machines or carts to cut heavy lifting. "
     "Wear light, loose clothing; cooling vests if available."),
    ("New or returning workers",
     "Body not used to the heat (highest risk in the first days)",
     "Follow the slow-start calendar: 20% of the shift on day 1 for new workers, 50% for workers coming back."),
    ("Breaks",
     "Skipping breaks to finish faster",
     "Paid rest breaks in the shade. Workers may rest any time they feel too hot. Drink water every 15-20 minutes."),
    ("During the whole shift: watch each other",
     "Heat illness not noticed in time",
     "Buddy system. Know the signs: headache, dizziness, confusion, throwing up. Call 911 for confusion or fainting."),
]


def build_jha(jobs, today=None):
    """One JHA page per job. jobs: a list of job names (from the roster)."""
    today = today or date.today()
    doc = Document()
    doc.styles["Normal"].font.size = Pt(10)
    jobs = sorted(set(jobs))

    for n, job in enumerate(jobs):
        doc.add_heading(f"Job Hazard Analysis: {job}", level=1)
        doc.add_paragraph(f"Date: {today}    Prepared by (role): ____________    Reviewed by: ____________")
        doc.add_paragraph("Heat hazards are filled in below. Add the other hazards of this job "
                          "(falls, tools, lifting) in the empty rows.")

        table = doc.add_table(rows=1, cols=3)
        table.style = "Light Grid Accent 1"
        for i, title in enumerate(["Job step", "Hazard", "How we control it"]):
            table.rows[0].cells[i].text = title
        for step, hazard, control in HEAT_STEPS:
            cells = table.add_row().cells
            cells[0].text = step.format(job=job.lower())
            cells[1].text = hazard
            cells[2].text = control
        for _ in range(3):                      # blank rows for the supervisor
            table.add_row()

        p = doc.add_paragraph()
        run = p.add_run(f"Format: OSHA 3071, Job Hazard Analysis ({OSHA_3071_URL}).")
        run.italic = True
        run.font.size = Pt(8)

        if n < len(jobs) - 1:                   # new page for the next job
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    footer = doc.sections[0].footer.paragraphs[0]
    footer.text = f"Made with Heat Shield v{VERSION} on {today}. {NOT_LEGAL_ADVICE}"
    return doc


def to_bytes(doc):
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
