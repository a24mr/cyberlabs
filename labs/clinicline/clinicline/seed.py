"""Build the fictional data set. Every person and event here is invented."""

import random
import secrets
from datetime import date, timedelta
from pathlib import Path

from .db import connect

CLINICS = {
    "Harbor Street": {"address": "14 Harbor Street, Port Solmere", "hours": "Mon to Sat, 08:00 to 18:00"},
    "Elm Rise": {"address": "201 Elm Rise, Port Solmere", "hours": "Mon to Sat, 08:00 to 18:00"},
    "Northgate": {"address": "7 Northgate Square, Port Solmere", "hours": "Mon to Sat, 08:00 to 18:00"},
}

SERVICES = {
    "General practice": {"clinician": "Dr. Imre Castell", "about": "Check-ups, new symptoms, and referrals"},
    "Physiotherapy": {"clinician": "Tova Lindqvist", "about": "Recovery plans for joints, back, and sports injuries"},
    "Dermatology": {"clinician": "Dr. Priya Vantongeren", "about": "Skin checks and treatment reviews"},
    "Dental care": {"clinician": "Dr. Osei Marlowe", "about": "Examinations, cleaning, and fillings"},
}

TIMES = ["08:30", "09:15", "10:00", "10:45", "11:30", "13:00", "13:45", "14:30", "15:15", "16:00"]

PATIENTS = [
    "Alba Ferrow", "Bram Okonjo", "Celia Dunmore", "Dario Whitlock", "Esme Tarrant",
    "Felix Aranyi", "Greta Solberg", "Hugo Pemberly", "Ines Calloway", "Jonas Birch",
    "Keiko Ransome", "Lionel Greaves", "Mara Eastwick", "Nico Vellacott", "Orla Fenwright",
    "Pavel Thornbury", "Quinn Ashdown", "Rosa Lindgate",
]

REASONS = {
    "General practice": ["Annual check-up", "Persistent cough", "Travel vaccination advice", "Repeat prescription review"],
    "Physiotherapy": ["Knee pain after running", "Shoulder follow-up", "Lower back stiffness", "Ankle recovery plan"],
    "Dermatology": ["Mole check", "Eczema review", "Skin irritation", "Treatment follow-up"],
    "Dental care": ["Routine cleaning", "Sensitive tooth", "Filling replacement", "Six-month examination"],
}

FIRST_APPOINTMENT_ID = 1001
SEEDED_APPOINTMENTS = 40
HANDOVER_APPOINTMENT_ID = 1036


def make_flag():
    return f"CLINICLINE{{{secrets.token_hex(8)}}}"


def open_day(day):
    """Clinics close on Sunday, so move Sunday visits to Monday."""
    return day + timedelta(days=1) if day.weekday() == 6 else day


def reset_database(path):
    """Rebuild every table and generate new flags."""
    connection = connect(path)
    try:
        connection.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
        flags = {stage: make_flag() for stage in (1, 2, 3)}
        _seed_users(connection)
        _seed_appointments(connection, flags[1])
        _seed_reports(connection, flags[3])
        connection.executemany("INSERT INTO lab_stages (id, flag) VALUES (?, ?)", flags.items())
        connection.commit()
    finally:
        connection.close()


def _seed_users(connection):
    # "!" is not a valid password hash, so nobody can sign in to these accounts.
    people = [(name, "patient") for name in PATIENTS] + [("Nadia Quill", "receptionist")]
    for number, (name, role) in enumerate(people, start=1):
        connection.execute(
            "INSERT INTO users (id, email, password_hash, session_token, full_name, phone,"
            " date_of_birth, preferred_clinic, role) VALUES (?, ?, '!', ?, ?, ?, ?, ?, ?)",
            (
                number,
                name.lower().replace(" ", ".") + "@example.com",
                secrets.token_hex(24),
                name,
                f"555-01{number:02d}",
                f"{1950 + number * 2}-{number % 12 + 1:02d}-{number + 5:02d}",
                list(CLINICS)[number % len(CLINICS)],
                role,
            ),
        )


def _seed_appointments(connection, flag):
    # A fixed seed keeps the schedule the same shape after every reset.
    rng = random.Random(2041)
    today = date.today()
    used = set()
    for offset in range(SEEDED_APPOINTMENTS):
        appointment_id = FIRST_APPOINTMENT_ID + offset
        service = rng.choice(list(SERVICES))
        clinician = SERVICES[service]["clinician"]
        while True:
            # The first ten visits are today, so the front desk always has a schedule.
            shift = 0 if offset < 10 else rng.randint(-20, 14)
            slot = (clinician, open_day(today + timedelta(days=shift)).isoformat(), rng.choice(TIMES))
            if slot not in used:
                used.add(slot)
                break
        patient_id = rng.randint(1, len(PATIENTS))
        reason = rng.choice(REASONS[service])
        note = ""
        if appointment_id == HANDOVER_APPOINTMENT_ID:
            patient_id = len(PATIENTS) + 1
            reason = "Portal migration test, please ignore"
            note = (
                "Test booking by Nadia, front desk.\n"
                "The new front desk pages are live at /desk. They open for any account whose role is"
                " receptionist instead of patient.\n"
                "IT has not built the screen for changing roles yet, so ask them to set it on your profile.\n"
                f"Migration reference: {flag}"
            )
        connection.execute(
            "INSERT INTO appointments VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (appointment_id, patient_id, rng.choice(list(CLINICS)), service, *slot, reason, note),
        )


def _seed_reports(connection, flag):
    reports = [
        (
            "Waiting times", "Average wait by clinic over the last four weeks", "receptionist",
            "Harbor Street averaged 11 minutes, Elm Rise 9 minutes, and Northgate 16 minutes.\n\n"
            "Northgate is short one receptionist on Mondays. Offer Elm Rise to patients who can travel.",
        ),
        (
            "Missed visits", "Visits missed without notice, by service", "receptionist",
            "Physiotherapy had 7 missed visits, dental care 5, general practice 4, and dermatology 2.\n\n"
            "Please confirm phone numbers when patients check in.",
        ),
        (
            "Supplies and rooms", "Room closures and stock for the front desk", "receptionist",
            "Room 3 at Elm Rise is closed for repainting until the end of the month.\n\n"
            "Visitor badges are running low at Harbor Street. A new box is on order.",
        ),
        (
            "Portal access review", "Findings from the pre-launch review of the patient portal", "manager",
            "Prepared for clinical managers. Do not share with front desk teams.\n\n"
            "The portal went live before its access review was finished. The review team warned that several"
            " pages trust the browser to decide what a person should see.\n\n"
            "Decision: launch on schedule and commission an outside assessment afterward.\n\n"
            f"Review reference: {flag}",
        ),
    ]
    connection.executemany("INSERT INTO reports (title, summary, audience, body) VALUES (?, ?, ?, ?)", reports)
