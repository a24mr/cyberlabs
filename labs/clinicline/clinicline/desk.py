"""Front desk pages for clinic staff."""

import functools
from datetime import date

from flask import Blueprint, abort, g, render_template

from .auth import login_required
from .db import get_db
from .seed import open_day

bp = Blueprint("desk", __name__, url_prefix="/desk")


def staff_required(view):
    @functools.wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if g.user["role"] != "receptionist":
            abort(403)
        return view(*args, **kwargs)

    return wrapped


@bp.get("")
@staff_required
def overview():
    day = open_day(date.today()).isoformat()
    schedule = get_db().execute(
        "SELECT a.*, u.full_name AS patient_name FROM appointments a JOIN users u ON u.id = a.patient_id"
        " WHERE a.visit_date = ? ORDER BY a.visit_time, a.id",
        (day,),
    ).fetchall()
    reports = get_db().execute("SELECT id, title, summary, audience FROM reports ORDER BY id").fetchall()
    handover_code = get_db().execute("SELECT flag FROM lab_stages WHERE id = 2").fetchone()["flag"]
    return render_template("desk.html", day=day, schedule=schedule, reports=reports, handover_code=handover_code)


@bp.get("/reports/<int:report_id>")
@staff_required
def report(report_id):
    row = get_db().execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
    if row is None:
        abort(404)
    return render_template("report.html", report=row)
