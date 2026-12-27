DROP TABLE IF EXISTS appointments;
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS lab_stages;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    session_token TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '',
    date_of_birth TEXT NOT NULL DEFAULT '',
    preferred_clinic TEXT NOT NULL DEFAULT 'Harbor Street',
    role TEXT NOT NULL DEFAULT 'patient' CHECK (role IN ('patient', 'receptionist'))
);

CREATE TABLE appointments (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES users (id),
    clinic TEXT NOT NULL,
    service TEXT NOT NULL,
    clinician TEXT NOT NULL,
    visit_date TEXT NOT NULL,
    visit_time TEXT NOT NULL,
    reason TEXT NOT NULL,
    desk_note TEXT NOT NULL DEFAULT '',
    UNIQUE (clinician, visit_date, visit_time)
);

CREATE TABLE reports (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    audience TEXT NOT NULL,
    body TEXT NOT NULL
);

CREATE TABLE lab_stages (
    id INTEGER PRIMARY KEY,
    flag TEXT NOT NULL,
    hints_shown INTEGER NOT NULL DEFAULT 0,
    solved INTEGER NOT NULL DEFAULT 0
);
