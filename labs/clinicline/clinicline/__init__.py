"""ClinicLine: a deliberately vulnerable patient portal for local training."""

import os
import secrets
from pathlib import Path

from flask import Flask, render_template
from werkzeug.exceptions import SecurityError

from . import auth, db, desk, lab, portal
from .seed import reset_database

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "instance"


def _load_secret_key(data_dir):
    """Create one random signing key per installation and reuse it."""
    key_file = data_dir / "secret.key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32), encoding="ascii")
    return key_file.read_text(encoding="ascii").strip()


def create_app(data_dir=None):
    data_dir = Path(data_dir or os.environ.get("CLINICLINE_DATA") or DEFAULT_DATA_DIR)
    data_dir.mkdir(parents=True, exist_ok=True)
    database = data_dir / "clinicline.db"
    if not database.exists():
        reset_database(database)

    app = Flask(__name__)
    app.config.update(
        DATABASE=str(database),
        SECRET_KEY=_load_secret_key(data_dir),
        SESSION_COOKIE_NAME="clinicline_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=64 * 1024,
        # Reject unexpected Host headers so other websites cannot reach the
        # lab through DNS rebinding.
        TRUSTED_HOSTS=["127.0.0.1", "localhost"],
    )

    db.init_app(app)
    auth.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(portal.bp)
    app.register_blueprint(desk.bp)
    app.register_blueprint(lab.bp)

    @app.after_request
    def security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        return response

    # URLs cannot be built for an untrusted host, so answer without a template.
    app.register_error_handler(SecurityError, lambda _error: ("Untrusted host.", 400))

    messages = {
        400: ("We couldn't process that request", "Go back, reload the page, and try again."),
        403: ("This area is for clinic staff", "Your account doesn't have access to this page."),
        404: ("We couldn't find that page", "Check the address, or start again from your visits."),
    }
    for code, (title, detail) in messages.items():
        app.register_error_handler(
            code,
            lambda _error, code=code, title=title, detail=detail: (
                render_template("error.html", title=title, detail=detail),
                code,
            ),
        )
    return app
