"""Mission board: objectives, hints, and flag checking.

Spoiler warning: this file contains every hint.
"""

import hmac

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .db import get_db

bp = Blueprint("lab", __name__, url_prefix="/lab")

HINT_COST = 10

STAGES = {
    1: {
        "title": "Someone else's visit",
        "points": 100,
        "goal": "Find a front desk note that a patient should never be able to read.",
        "hints": [
            "Create an account and book a visit. Look closely at the address of the confirmation page.",
            "Visits are numbered in order. What decides which visit the server sends you?",
            "Open visits 1031 to 1040 one at a time by changing the number in the address. Go by visit number, not date."
            " A staff member booked one of them, and its front desk note isn't empty.",
        ],
    },
    2: {
        "title": "Behind the counter",
        "points": 150,
        "goal": "Open the front desk pages from the patient account you registered.",
        "hints": [
            "The note from the first objective explains what the front desk pages check.",
            "Save your profile with the browser's network tools open. Compare what you send with what comes back.",
            "The server accepts more profile fields than the form shows. Repeat the PATCH request with one extra field.",
        ],
    },
    3: {
        "title": "Not for this desk",
        "points": 200,
        "goal": "Read the report that front desk staff are not supposed to open.",
        "hints": [
            "Compare the reports you can open with the one you can't. What is different in the page?",
            "A missing link is not the same as a locked door.",
            "Open a permitted report and look at its address. Work out the address of the restricted one.",
        ],
    },
}


@bp.get("")
def board():
    progress = {row["id"]: row for row in get_db().execute("SELECT * FROM lab_stages")}
    stages, score = [], 0
    for number, stage in STAGES.items():
        row = progress[number]
        value = stage["points"] - HINT_COST * row["hints_shown"]
        score += value if row["solved"] else 0
        stages.append(
            {
                "number": number,
                "title": stage["title"],
                "goal": stage["goal"],
                "value": value,
                "solved": row["solved"],
                "hints": stage["hints"][: row["hints_shown"]],
                "hints_left": len(stage["hints"]) - row["hints_shown"],
            }
        )
    total = sum(stage["points"] for stage in STAGES.values())
    return render_template("lab.html", stages=stages, score=score, total=total, hint_cost=HINT_COST)


@bp.post("/<int:number>/hint")
def hint(number):
    if number not in STAGES:
        abort(404)
    get_db().execute(
        "UPDATE lab_stages SET hints_shown = hints_shown + 1 WHERE id = ? AND solved = 0 AND hints_shown < ?",
        (number, len(STAGES[number]["hints"])),
    )
    get_db().commit()
    return redirect(url_for("lab.board", _anchor=f"stage-{number}"))


@bp.post("/<int:number>/flag")
def submit_flag(number):
    if number not in STAGES:
        abort(404)
    flag = get_db().execute("SELECT flag FROM lab_stages WHERE id = ?", (number,)).fetchone()["flag"]
    if hmac.compare_digest(flag.encode(), request.form.get("flag", "").strip().encode()):
        get_db().execute("UPDATE lab_stages SET solved = 1 WHERE id = ?", (number,))
        get_db().commit()
        flash(f"Correct. Objective {number} is complete.")
    else:
        flash(f"That isn't the flag for objective {number}. Copy the whole value, including the braces.", "error")
    return redirect(url_for("lab.board", _anchor=f"stage-{number}"))
