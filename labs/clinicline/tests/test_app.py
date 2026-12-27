"""Spoiler-free checks that the portal works as a normal product."""

import re
from datetime import date, timedelta
from functools import partial

import pytest
from werkzeug.security import generate_password_hash

import manage
from clinicline import auth, create_app
from clinicline.seed import open_day, reset_database


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Real password hashing is slow by design; use a cheap setting in tests only.
    monkeypatch.setattr(auth, "generate_password_hash", partial(generate_password_hash, method="pbkdf2:sha256:1000"))
    return create_app(tmp_path)


@pytest.fixture
def client(app):
    return app.test_client()


def post(client, page, target=None, **data):
    token = re.search(r'name="form_token" value="(\w+)"', client.get(page).text).group(1)
    return client.post(target or page, data={"form_token": token, **data}, follow_redirects=True)


def register(client, email="robin@example.com"):
    return post(client, "/register", full_name="Robin Vale", email=email, password="training-pass")


def booking(**changes):
    day = open_day(date.today() + timedelta(days=30)).isoformat()
    return {"clinic": "Elm Rise", "service": "Dental care", "date": day, "time": "10:00", "reason": "Check-up", **changes}


@pytest.mark.parametrize("path", ["/", "/login", "/register", "/lab"])
def test_public_pages_load(client, path):
    assert client.get(path).status_code == 200


@pytest.mark.parametrize("path", ["/visits", "/visits/book", "/appointments/1001", "/profile", "/desk", "/desk/reports/1"])
def test_private_pages_need_an_account(client, path):
    response = client.get(path)
    assert response.status_code == 302 and response.location == "/login"


def test_account_lifecycle(client):
    assert "Your account is ready" in register(client).text
    post(client, "/visits", "/logout")
    assert client.get("/visits").status_code == 302
    assert "match" in post(client, "/login", email="robin@example.com", password="wrong-pass").text
    assert "My visits" in post(client, "/login", email="robin@example.com", password="training-pass").text


def test_duplicate_email_is_rejected(client):
    register(client)
    post(client, "/visits", "/logout")
    assert "already has an account" in register(client).text


def test_booking(client):
    register(client)
    assert "Your visit is booked" in post(client, "/visits/book", **booking()).text
    assert "Dental care" in client.get("/visits").text
    assert "just taken" in post(client, "/visits/book", **booking()).text


def test_ordinary_visit_shows_an_empty_desk_note(client):
    register(client)
    page = post(client, "/visits/book", **booking()).text
    assert "<dt>Front desk note</dt><dd class=\"muted\">None</dd>" in page


@pytest.mark.parametrize("changes", [{"date": "2020-01-01"}, {"date": "x"}, {"clinic": "Moon"}, {"reason": ""}])
def test_invalid_bookings_are_rejected(client, changes):
    register(client)
    assert "notice bad" in post(client, "/visits/book", **booking(**changes)).text


def test_profile_update(client):
    register(client)
    assert client.patch("/api/profile", json={"phone": "555-0142"}).json["phone"] == "555-0142"
    assert "555-0142" in client.get("/profile").text
    assert client.patch("/api/profile", json={"preferred_clinic": "Moon"}).status_code == 400


def test_user_text_is_escaped(client):
    register(client)
    page = post(client, "/visits/book", **booking(reason="<script>alert(1)</script>")).text
    assert "<script>alert" not in page and "&lt;script&gt;" in page


def test_forms_need_a_token(client):
    assert client.post("/register", data={"full_name": "A B"}).status_code == 400


def test_hints_are_revealed_one_at_a_time(client):
    assert "3 left" in client.get("/lab").text
    page = post(client, "/lab", "/lab/1/hint").text
    assert page.count('class="hints"') == 1 and "90 points" in page
    for _ in range(4):
        page = post(client, "/lab", "/lab/1/hint").text
    assert "70 points" in page


def test_wrong_flag_scores_nothing(client):
    page = post(client, "/lab", "/lab/1/flag", flag="CLINICLINE{wrong}").text
    assert "isn&#39;t the flag" in page and "<strong>0</strong>" in page


def test_reset_clears_accounts_and_sessions(app, client):
    register(client)
    reset_database(app.config["DATABASE"])
    assert client.get("/visits").status_code == 302


def test_lab_stays_on_this_computer(client):
    assert manage.HOST == "127.0.0.1"
    assert client.get("/", headers={"Host": "attacker.example"}).status_code == 400
