"""All the words workers read, in English and Spanish, in one place.

Keeping them here means a Spanish reviewer can check everything in one file.

SPANISH STATUS: first draft, NOT yet reviewed by a fluent speaker.
(ChiEAC rule 6: a fluent person must review before it is called final.)
When the review is done, change SPANISH_REVIEWED to True.

Sources for the health facts:
- OSHA heat illness signs and first aid: https://www.osha.gov/heat-exposure/illness-first-aid
- NIOSH 2016-106: https://www.cdc.gov/niosh/docs/2016-106/pdfs/2016-106.pdf
- Right to report without punishment (OSH Act Section 11(c)): https://www.osha.gov/workers/file-complaint
"""

SPANISH_REVIEWED = False
OSHA_PHONE = "1-800-321-6742"

TEXT = {
    "en": {
        "language": "English",
        "draft_note": "",
        # ---------- Wallet card ----------
        "card_title": "Heat Safety Card",
        "card_stroke_title": "HEAT STROKE - CALL 911",
        "card_stroke_signs": ["Confused or acting strange", "Passes out or has a seizure",
                              "Very hot skin"],
        "card_stroke_do": "Call 911. Cool them fast with cold water or ice. Stay with them.",
        "card_exhaust_title": "HEAT EXHAUSTION - ACT NOW",
        "card_exhaust_signs": ["Headache or dizzy", "Feels sick or throws up", "Weak, very thirsty, heavy sweat"],
        "card_exhaust_do": "Move to shade. Drink water. Loosen clothes. Not better in 1 hour? Call 911.",
        "card_911_title": "What to say to 911",
        "card_911_words": "\"A worker is sick from the heat. We are at: ________.\"",
        "card_get_title": "What you should get",
        "card_get": ["Cool water, shade, and rest when it is hot",
                     "A slow start if you are new or coming back"],
        "card_right": "Your right: report a danger to OSHA. Your boss cannot punish you for it.",
        "card_osha": f"OSHA: {OSHA_PHONE}",
        "card_er": "Nearest hospital:",
        # ---------- Toolbox talk ----------
        "talk_title": "Toolbox Talk: Working Safely in the Heat (10 minutes)",
        "talk_sections": [
            ("Why this matters (1 minute)",
             "Heat can make you very sick, fast. Heat can kill. New workers are at the highest risk. "
             "Many heat deaths happen in a worker's first few days on the job."),
            ("Drink water (1 minute)",
             "Drink a cup of water every 15 to 20 minutes, even if you are not thirsty. "
             "Water is free. Ask if you cannot find it."),
            ("Rest in the shade (2 minutes)",
             "On hot days we take extra rest breaks in the shade. You can rest any time you feel too hot. "
             "Tell your supervisor. You will not get in trouble."),
            ("Slow start for new workers (2 minutes)",
             "If you are new, or back after a week or more away, your body is not used to the heat yet. "
             "You will work fewer hours in the heat for the first days. This keeps you safe."),
            ("Know the signs (2 minutes)",
             "Heat exhaustion: headache, dizzy, sick to your stomach, weak, heavy sweat. Move to shade and drink water. "
             "Heat stroke: confused, passing out, very hot skin. Call 911 right away and cool the person."),
            ("Watch each other (1 minute)",
             "Work with a buddy. Check on each other. A person with heat stroke may not know they are sick."),
            ("Questions (1 minute)",
             "Ask the group: What will you do if your buddy feels dizzy? Where is the water? Where is the shade?"),
        ],
        "signin_title": "Sign-in sheet",
        "signin_columns": ["Date", "Print name", "Signature", "Language of talk"],
        # ---------- Wall summary ----------
        "summary_title": "Heat Plan for This Site",
        "summary_triggers": "When the {measure} reaches {initial}F: water and shade ready. "
                            "At {high}F: extra rest breaks and watch each other closely.",
        "measure_heat_index": "heat index",
        "measure_air_temp": "temperature",
        "summary_rest_title": "Rest breaks by heat index",
        "summary_slow_title": "Slow start",
        "summary_slow": "New workers: 20% of the shift in the heat on day 1, then 40%, 60%, 80%, 100%. "
                        "Back after a week or more: 50%, 60%, 80%, 100%.",
        "summary_emergency_title": "Emergency",
        "summary_emergency": "Confused, passed out, or very hot skin: CALL 911. Cool them with cold water or ice. "
                             "Never leave them alone.",
        "not_legal_advice": "This supports heat safety. It does not replace a safety professional or a lawyer.",
    },
    "es": {
        "language": "Español",
        "draft_note": "BORRADOR - falta revisión",
        # ---------- Wallet card ----------
        "card_title": "Tarjeta de Seguridad contra el Calor",
        "card_stroke_title": "GOLPE DE CALOR - LLAME AL 911",
        "card_stroke_signs": ["Confundido o actúa raro", "Se desmaya o tiene convulsiones",
                              "Piel muy caliente"],
        "card_stroke_do": "Llame al 911. Enfríe a la persona rápido con agua fría o hielo. Quédese con ella.",
        "card_exhaust_title": "AGOTAMIENTO POR CALOR - ACTÚE YA",
        "card_exhaust_signs": ["Dolor de cabeza o mareo", "Náuseas o vómito", "Débil, mucha sed, sudor fuerte"],
        "card_exhaust_do": "Vaya a la sombra. Tome agua. Afloje la ropa. ¿No mejora en 1 hora? Llame al 911.",
        "card_911_title": "Qué decir al 911",
        "card_911_words": "\"Un trabajador está enfermo por el calor. Estamos en: ________.\"",
        "card_get_title": "Lo que debe recibir",
        "card_get": ["Agua fresca, sombra y descanso cuando hace calor",
                     "Empezar poco a poco si es nuevo o regresa"],
        "card_right": "Su derecho: reportar un peligro a OSHA. Su jefe no puede castigarle por eso.",
        "card_osha": f"OSHA: {OSHA_PHONE}",
        "card_er": "Hospital más cercano:",
        # ---------- Toolbox talk ----------
        "talk_title": "Charla de Seguridad: Trabajar sin Peligro en el Calor (10 minutos)",
        "talk_sections": [
            ("Por qué es importante (1 minuto)",
             "El calor puede enfermarle mucho y muy rápido. El calor puede matar. Los trabajadores nuevos corren "
             "el mayor riesgo. Muchas muertes por calor pasan en los primeros días de trabajo."),
            ("Tome agua (1 minuto)",
             "Tome un vaso de agua cada 15 a 20 minutos, aunque no tenga sed. "
             "El agua es gratis. Pregunte si no la encuentra."),
            ("Descanse en la sombra (2 minutos)",
             "En días de calor tomamos descansos extra en la sombra. Puede descansar cuando sienta mucho calor. "
             "Avise a su supervisor. No tendrá problemas."),
            ("Empezar poco a poco (2 minutos)",
             "Si es nuevo, o regresa después de una semana o más, su cuerpo todavía no está acostumbrado al calor. "
             "Trabajará menos horas en el calor los primeros días. Esto le protege."),
            ("Conozca las señales (2 minutos)",
             "Agotamiento por calor: dolor de cabeza, mareo, náuseas, debilidad, sudor fuerte. Vaya a la sombra y tome agua. "
             "Golpe de calor: confusión, desmayo, piel muy caliente. Llame al 911 de inmediato y enfríe a la persona."),
            ("Cuídense entre todos (1 minuto)",
             "Trabaje con un compañero. Revísense uno al otro. Una persona con golpe de calor puede no darse cuenta."),
            ("Preguntas (1 minuto)",
             "Pregunte al grupo: ¿Qué hará si su compañero se siente mareado? ¿Dónde está el agua? ¿Dónde está la sombra?"),
        ],
        "signin_title": "Hoja de asistencia",
        "signin_columns": ["Fecha", "Nombre (letra de molde)", "Firma", "Idioma de la charla"],
        # ---------- Wall summary ----------
        "summary_title": "Plan contra el Calor de Este Lugar",
        "summary_triggers": "Cuando {measure} llega a {initial}F: agua y sombra listas. "
                            "A {high}F: descansos extra y cuídense mucho entre todos.",
        "measure_heat_index": "el índice de calor",
        "measure_air_temp": "la temperatura",
        "summary_rest_title": "Descansos según el índice de calor",
        "summary_slow_title": "Empezar poco a poco",
        "summary_slow": "Nuevos: 20% del turno en el calor el día 1, luego 40%, 60%, 80%, 100%. "
                        "Si regresa después de una semana o más: 50%, 60%, 80%, 100%.",
        "summary_emergency_title": "Emergencia",
        "summary_emergency": "Confusión, desmayo o piel muy caliente: LLAME AL 911. Enfríe con agua fría o hielo. "
                             "Nunca le deje solo.",
        "not_legal_advice": "Esto apoya la seguridad contra el calor. No reemplaza a un profesional de seguridad ni a un abogado.",
    },
}

# Rest bands in both languages (same numbers as workrest.OREGON_BANDS)
REST_BANDS = {
    "en": [("Below 80", "Normal breaks"), ("80 - 89", "Rest whenever you need it"),
           ("90 - 94", "10 min every 2 hours"), ("95 - 99", "20 min every hour"),
           ("100 - 104", "30 min every hour"), ("105 and up", "40 min every hour")],
    "es": [("Menos de 80", "Descansos normales"), ("80 - 89", "Descanse cuando lo necesite"),
           ("90 - 94", "10 min cada 2 horas"), ("95 - 99", "20 min cada hora"),
           ("100 - 104", "30 min cada hora"), ("105 o más", "40 min cada hora")],
}