"""Heat Shield - Streamlit app.

Run it:  streamlit run app.py
Three tabs: 1 Site survey, 2 Upload, 3 Results.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from acclimatization import SOURCE as ACCLIM_SOURCE
from acclimatization import calendar
from exports import calendar_ics, schedule_xlsx
from jha import build_jha
from jha import to_bytes as jha_bytes
from loaders import RosterError, load_roster
from password_gate import check_password
from plan import build_plan
from plan import to_bytes as plan_bytes
from triggers import daily_triggers, load_rules, rule_for_state, triggers
from worker_docs import summary_pdf, toolbox_talk_docx, toolbox_talk_pdf, wallet_card_pdf
from worker_text import SPANISH_REVIEWED
from weather import WeatherError, load_station_csv, weather_for_zip
from workrest import NIOSH_URL, OREGON_URL, add_work_rest, band_table

ROOT = Path(__file__).resolve().parent
NOT_LEGAL_ADVICE = ("Heat Shield helps you plan for heat safety. It does not replace a licensed "
                    "safety professional or an attorney.")
PRIVACY = ("Privacy: Heat Shield never asks for names. Files you upload are read in memory "
           "and thrown away when you close this page. Nothing is saved.")

st.set_page_config(page_title="Heat Shield", page_icon="☀️", layout="wide")
st.title("☀️ Heat Shield")
st.caption("A heat safety plan for small employers: water, rest, shade, and a slow start for new workers.")
st.info(PRIVACY)

if not check_password():      # password screen (see password_gate.py)
    st.stop()

rules, rules_date = load_rules()
survey_tab, upload_tab, results_tab = st.tabs(["1. Site survey", "2. Upload", "3. Results"])

# ---------------- 1. Site survey ----------------
with survey_tab:
    st.subheader("Tell us about the work site")
    col1, col2 = st.columns(2)
    with col1:
        state = st.selectbox("State", ["MA", "CA", "WA", "OR", "MD", "Other"])
        setting = st.radio("Where is the work done?", ["Outdoors", "Indoors", "Both"], horizontal=True)
        industry = st.selectbox("Industry", ["Landscaping", "Roofing", "Construction", "Warehouse / moving",
                                             "Restaurant kitchen", "Car wash", "Other"])
        sun_label = st.selectbox("During the day, the work is mostly in...",
                                 ["Full sun", "Partly cloudy / some shade", "Shade or indoors"])
        workload_label = st.selectbox(
            "How hard is the work?",
            ["Light (sitting or standing, little arm work)",
             "Moderate (walking, pushing light carts, raking)",
             "Heavy (digging, carrying heavy loads, roofing)"], index=1)
        clothing_label = st.selectbox("What do workers wear?",
                                      ["Normal work clothes", "Non-breathable coveralls or chemical suit"])
        heat_sources = st.multiselect("Indoor heat sources", ["Ovens / grills", "Machinery", "Dryers", "None"])
    with col2:
        shade = st.selectbox("Shade for breaks", ["Natural (trees)", "Structure (tent, building)", "None"])
        water_minutes = st.number_input("Minutes to walk to drinking water", 0, 60, 2)
        crew_size = st.number_input("Crew size", 1, 500, 8)
        shift_hours = st.number_input("Normal shift length (hours)", 4, 14, 8)
        languages = st.multiselect("Languages workers speak",
                                   ["English", "Spanish", "Portuguese", "Haitian Creole", "Vietnamese", "Other"],
                                   default=["English", "Spanish"])
        new_workers = st.radio("Any new or returning workers this season?", ["Yes", "No", "Not sure"],
                               horizontal=True)
        er = st.text_input("Nearest emergency room (hospital name)", placeholder="e.g. Boston Medical Center")

    # Turn the answers into the words the engine uses
    sun = {"Full sun": "full", "Partly cloudy / some shade": "partly", "Shade or indoors": "none"}[sun_label]
    workload = workload_label.split()[0].lower()
    clothing = "normal" if clothing_label == "Normal work clothes" else "chemical_suit"

    if shade == "None":
        st.warning("Every rule in Heat Shield requires shade or a cool-down area once the initial trigger is reached.")
    if water_minutes > 5:
        st.warning("Water should be close by. More than a few minutes away means workers drink less.")

# ---------------- 2. Upload ----------------
with upload_tab:
    st.subheader("Worker roster")
    st.write("One row per worker: `worker_id` (a code like W001, never a name), `site`, `job`, "
             "`start_date`, and `return_date` if they were away a week or more.")
    roster_file = st.file_uploader("Upload roster (.csv or .xlsx)", type=["csv", "xlsx"])
    use_sample_roster = st.checkbox("Use the sample roster (25 made-up workers)", value=roster_file is None)

    st.subheader("Weather")
    weather_choice = st.radio("Weather source", [
        "Sample: real Boston heat wave, June 21-27, 2025",
        "7-day forecast for a ZIP code",
        "Upload a weather station CSV"])
    zip_code = station_file = None
    if weather_choice.startswith("7-day"):
        zip_code = st.text_input("ZIP code", "02125")
    elif weather_choice.startswith("Upload"):
        station_file = st.file_uploader("Station CSV (NOAA, or columns time, temp_f, rh)", type=["csv"])


@st.cache_data(ttl=3600)
def cached_forecast(zip_code):
    return weather_for_zip(zip_code)


def get_roster():
    source = roster_file if roster_file is not None else (ROOT / "sample_roster.csv" if use_sample_roster else None)
    if source is None:
        return None
    roster = load_roster(source)
    if roster.attrs.get("dropped_columns"):
        st.warning("We removed these columns because Heat Shield never needs them: "
                   + ", ".join(roster.attrs["dropped_columns"]))
    return roster


def get_weather():
    if weather_choice.startswith("Sample"):
        return load_station_csv(ROOT / "sample_weather.csv")
    if weather_choice.startswith("7-day"):
        return cached_forecast(zip_code)
    if station_file is None:
        return None
    return load_station_csv(station_file)


# ---------------- 3. Results ----------------
with results_tab:
    try:
        roster = get_roster()
        weather = get_weather()
    except (RosterError, WeatherError) as err:
        st.error(str(err))
        st.stop()

    if weather is None or weather.empty:
        st.warning("Choose or upload weather on the Upload tab.")
        st.stop()


    rule_id, rule_note = rule_for_state(state if state != "Other" else "")
    rule = rules[rule_id]
    st.subheader(f"Rule used: {rule['name']}")
    if rule_note:
        st.write(rule_note)
    st.caption(f"Source: {rule['source_url']} (checked {rule.get('verified_on')})")

    # Daily triggers
    st.subheader("Which rule applies each day")
    days = daily_triggers(weather, rule, clothing)
    st.dataframe(days, hide_index=True, width="stretch")
    alerts = days[days["niosh_heat_alert"]]
    if not alerts.empty:
        st.error("NIOSH heat alert on: " + ", ".join(str(d) for d in alerts["date"])
                 + ". Use extra caution and follow the slow-start calendar strictly.")

    # Work/rest
    st.subheader("Work/rest schedule")
    st.write(f"For **{workload}** work in **{clothing_label.lower()}**, in **{sun_label.lower()}**.")
    st.table(pd.DataFrame(band_table()))
    st.caption(f"Heat index rest breaks: Oregon OSHA OAR 437-002-0156(5)(e)(C), Table 2 ({OREGON_URL}).")

    hourly = add_work_rest(weather, workload, clothing, sun)
    hourly["date"] = pd.to_datetime(hourly["time"]).dt.date
    pick = st.selectbox("Hour by hour for", sorted(hourly["date"].unique()),
                        index=int(days["max_heat_index"].idxmax()))
    day_rows = hourly[(hourly["date"] == pick) & pd.to_datetime(hourly["time"]).dt.hour.between(6, 19)]
    st.dataframe(day_rows[["time", "temp_f", "rh", "heat_index", "advice", "source"]],
                 hide_index=True, width="stretch")
    st.caption("The schedule with more rest wins: the heat index table above, or the NIOSH "
               f"workload and clothing tables (NIOSH 2016-106, p. 76-77, {NIOSH_URL}). "
               "Assumptions: sun counts 7 am to 7 pm; humidity above 60% uses the 60% value.")

    # Acclimatization calendar
    st.subheader("Slow-start calendar (new and returning workers)")
    if roster is None:
        st.info("Upload a roster on the Upload tab to see the calendar.")
    else:
        first_day = min(days["date"])
        cal = calendar(roster, first_day, days=len(days), shift_hours=shift_hours)
        if cal.empty:
            st.success("No workers need a slow start in these dates.")
        else:
            st.write(f"Share of a {shift_hours}-hour shift each worker should spend in the heat.")
            st.dataframe(cal, hide_index=True, width="stretch")
        st.caption(f"Source: {ACCLIM_SOURCE}. New: 20, 40, 60, 80, 100%. Returning: 50, 60, 80, 100%. "
                   "Assumption: the worker works every day from their start or return date.")

    # Downloads (Week 4)
    st.subheader("Download your heat plan")
    survey = {
        "state": state, "setting": setting, "industry": industry,
        "sun": sun, "sun_label": sun_label, "workload": workload,
        "clothing": clothing, "clothing_label": clothing_label,
        "shade": shade, "water_minutes": water_minutes, "crew_size": crew_size,
        "shift_hours": shift_hours, "languages": languages, "er": er, "rule_note": rule_note,
    }
    cal_table = cal if roster is not None else None
    word = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    col_a, col_b = st.columns(2)
    with col_a:
        st.download_button("Written heat plan (Word)",
                           plan_bytes(build_plan(rule, survey, days, cal_table, rules_date)),
                           file_name="heat_plan.docx", mime=word)
        st.download_button("Work/rest schedule and calendar (Excel)",
                           schedule_xlsx(days, band_table(), hourly, cal_table, rule["name"]),
                           file_name="heat_schedule.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with col_b:
        if roster is not None:
            st.download_button("Job hazard sheets, one per job (Word)",
                               jha_bytes(build_jha(roster["job"])),
                               file_name="job_hazard_analysis.docx", mime=word)
            st.download_button("Slow-start calendar (Google / Outlook .ics)",
                               calendar_ics(roster, first_day, len(days), shift_hours),
                               file_name="slow_start_calendar.ics", mime="text/calendar")
        else:
            st.info("Add a roster on the Upload tab to get the job hazard sheets and the calendar file.")

                # Worker materials (Week 5)
    st.subheader("For workers: English and Spanish")
    if not SPANISH_REVIEWED:
        st.warning("The Spanish is a first draft. A fluent speaker must check it before you hand it out.")
    lines = triggers(rule, clothing)
    initial = lines[0][2] if lines else 80
    high = lines[-1][2] if len(lines) > 1 else 90
    measure = lines[0][1] if lines else "heat_index"
    col_c, col_d = st.columns(2)
    with col_c:
        st.download_button("Wallet card (PDF, print double-sided)", wallet_card_pdf(er),
                           file_name="heat_wallet_card.pdf", mime="application/pdf")
        st.download_button("One-page wall summary (PDF)",
                           summary_pdf(initial, high, er, rule["name"], measure),
                           file_name="heat_plan_summary.pdf", mime="application/pdf")
    with col_d:
        st.download_button("10-minute toolbox talk + sign-in sheet (PDF)", toolbox_talk_pdf(),
                           file_name="toolbox_talk.pdf", mime="application/pdf")
        st.download_button("Toolbox talk (Word, to edit)", toolbox_talk_docx(),
                           file_name="toolbox_talk.docx", mime=word)

st.divider()
st.caption(f"{NOT_LEGAL_ADVICE}  Rules file reviewed {rules_date}.  Built by Sujee Sathai for ChiEAC.")
