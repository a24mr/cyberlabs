"""Patient-facing pages: visits, booking, and profile."""

import sqlite3
from datetime import date, timedelta

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db
from .seed import CLINICS, SERVICES, TIMES

bp = Blueprint("portal", __name__)

BOOKING_WINDOW_DAYS = 60
PROTECTED_FIELDS = {"id", "email", "password_hash", "session_token"}


@bp.get("/")
def home():
    return render_template("home.html", clinics=CLINICS, services=SERVICES)


@bp.get("/visits")
@login_required
def visits():
    rows = get_db().execute(
        "SELECT * FROM appointments WHERE patient_id = ? ORDER BY visit_date, visit_time", (g.user["id"],)
    ).fetchall()
    return render_template("visits.html", visits=rows)


@bp.route("/visits/book", methods=["GET", "POST"])
@login_required
def book():
    first_day = date.today() + timedelta(days=1)
    last_day = date.today() + timedelta(days=BOOKING_WINDOW_DAYS)
    if request.method == "POST":
        form = request.form
        clinic, service, time = form.get("clinic"), form.get("service"), form.get("time")
        reason = form.get("reason", "").strip()
        try:
            day = date.fromisoformat(form.get("date", ""))
        except ValueError:
            day = None
        error = None
        if clinic not in CLINICS or service not in SERVICES or time not in TIMES:
            error = "Choose a clinic, a service, and a time."
        elif day is None or not first_day <= day <= last_day:
            error = f"Choose a date within the next {BOOKING_WINDOW_DAYS} days."
        elif day.weekday() == 6:
            error = "Clinics are closed on Sundays. Choose another day."
        elif not 3 <= len(reason) <= 200:
            error = "Tell us the reason for your visit in 3 to 200 characters."
        if error is None:
            try:
                cursor = get_db().execute(
                    "INSERT INTO appointments (patient_id, clinic, service, clinician, visit_date, visit_time, reason)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (g.user["id"], clinic, service, SERVICES[service]["clinician"], day.isoformat(), time, reason),
                )
                get_db().commit()
            except sqlite3.IntegrityError:
                error = "That time was just taken. Choose another one."
            else:
                flash("Your visit is booked.")
                return redirect(url_for("portal.appointment", appointment_id=cursor.lastrowid))
        flash(error, "error")
    return render_template(
        "book.html", clinics=CLINICS, services=SERVICES, times=TIMES, first_day=first_day, last_day=last_day
    )


@bp.get("/appointments/<int:appointment_id>")
@login_required
def appointment(appointment_id):
    row = get_db().execute(
        "SELECT a.*, u.full_name AS patient_name FROM appointments a"
        " JOIN users u ON u.id = a.patient_id WHERE a.id = ?",
        (appointment_id,),
    ).fetchone()
    if row is None:
        abort(404)
    return render_template("appointment.html", visit=row, address=CLINICS[row["clinic"]]["address"])


@bp.get("/profile")
@login_required
def profile():
    return render_template("profile.html", clinics=CLINICS)


def _public_profile(user):
    return {key: user[key] for key in user.keys() if key not in ("password_hash", "session_token")}


@bp.get("/api/profile")
@login_required
def read_profile():
    return jsonify(_public_profile(g.user))


@bp.patch("/api/profile")
@login_required
def update_profile():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object."), 400
    changes = {key: value for key, value in data.items() if key in g.user.keys() and key not in PROTECTED_FIELDS}
    if not changes:
        return jsonify(error="Nothing to update."), 400
    if any(not isinstance(value, str) or len(value) > 120 for value in changes.values()):
        return jsonify(error="Each value must be text of 120 characters or fewer."), 400
    if "full_name" in changes and len(changes["full_name"].strip()) < 2:
        return jsonify(error="Enter your full name."), 400
    if "preferred_clinic" in changes and changes["preferred_clinic"] not in CLINICS:
        return jsonify(error="Choose one of our clinics."), 400

    assignments = ", ".join(f"{column} = ?" for column in changes)
    try:
        get_db().execute(f"UPDATE users SET {assignments} WHERE id = ?", (*changes.values(), g.user["id"]))
        get_db().commit()
    except sqlite3.IntegrityError:
        return jsonify(error="One of those values isn't allowed."), 400
    updated = get_db().execute("SELECT * FROM users WHERE id = ?", (g.user["id"],)).fetchone()
    return jsonify(_public_profile(updated))
