"""Accounts, sessions, and form protection."""

import functools
import hmac
import secrets
import sqlite3

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db

bp = Blueprint("auth", __name__)


def init_app(app):
    app.before_request(load_user)
    app.before_request(check_form_token)
    app.jinja_env.globals["form_token"] = form_token


def load_user():
    g.user = None
    token = session.get("token")
    if token:
        g.user = get_db().execute("SELECT * FROM users WHERE session_token = ?", (token,)).fetchone()


def form_token():
    if "form_token" not in session:
        session["form_token"] = secrets.token_hex(16)
    return session["form_token"]


def check_form_token():
    # JSON calls use PATCH, which browsers never send across origins without
    # permission, so only regular form posts need a token.
    if request.method == "POST":
        expected = session.get("form_token", "")
        if not expected or not hmac.compare_digest(expected.encode(), request.form.get("form_token", "").encode()):
            abort(400)


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            if request.path.startswith("/api/"):
                return jsonify(error="Sign in to continue."), 401
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def _start_session(token):
    session.clear()
    session["token"] = token


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        error = None
        if not 2 <= len(full_name) <= 80:
            error = "Enter your full name, between 2 and 80 characters."
        elif "@" not in email or len(email) > 120:
            error = "Enter a valid email address. An invented one works in this lab."
        elif not 8 <= len(password) <= 128:
            error = "Choose a password between 8 and 128 characters."
        if error is None:
            token = secrets.token_hex(24)
            try:
                get_db().execute(
                    "INSERT INTO users (email, password_hash, session_token, full_name) VALUES (?, ?, ?, ?)",
                    (email, generate_password_hash(password), token, full_name),
                )
                get_db().commit()
            except sqlite3.IntegrityError:
                error = "That email already has an account. Sign in instead."
            else:
                _start_session(token)
                flash("Your account is ready. Book your first visit when it suits you.")
                return redirect(url_for("portal.visits"))
        flash(error, "error")
    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", (request.form.get("email", "").strip().lower(),)
        ).fetchone()
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            _start_session(user["session_token"])
            return redirect(url_for("portal.visits"))
        flash("That email and password don't match. Try again.", "error")
    return render_template("login.html")


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("portal.home"))
