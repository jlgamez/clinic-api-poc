import os
import sqlite3

from flask import g

DATABASE = os.path.join(os.path.dirname(__file__), '..', 'clinic.db')


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rows = cur.fetchall()
    cur.close()
    if one:
        return dict(rows[0]) if rows else None
    return [dict(row) for row in rows]


def execute_db(query, args=()):
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    lastrowid = cur.lastrowid
    cur.close()
    return lastrowid


def init_db():
    conn = sqlite3.connect(DATABASE)
    conn.execute('PRAGMA foreign_keys = ON')

    conn.executescript('''
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS treatments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            duration_minutes INTEGER NOT NULL,
            price REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS doctor_treatments (
            doctor_id INTEGER NOT NULL,
            treatment_id INTEGER NOT NULL,
            PRIMARY KEY (doctor_id, treatment_id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id),
            FOREIGN KEY (treatment_id) REFERENCES treatments(id)
        );

        CREATE TABLE IF NOT EXISTS availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            UNIQUE(doctor_id, date, time),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        );

        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id INTEGER NOT NULL,
            treatment_id INTEGER NOT NULL,
            patient_name TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id),
            FOREIGN KEY (treatment_id) REFERENCES treatments(id)
        );
    ''')

    seed_data(conn)
    conn.close()


def seed_data(conn):
    count = conn.execute('SELECT COUNT(*) FROM doctors').fetchone()[0]
    if count > 0:
        return

    conn.execute("INSERT INTO doctors (name) VALUES ('Dr. Smith')")
    conn.execute("INSERT INTO doctors (name) VALUES ('Dr. Lee')")

    conn.execute(
        "INSERT INTO treatments (name, description, duration_minutes, price) "
        "VALUES ('Botox Injection', 'Botulinum toxin injections to reduce fine lines and wrinkles', 30, 250.0)"
    )
    conn.execute(
        "INSERT INTO treatments (name, description, duration_minutes, price) "
        "VALUES ('Dermal Fillers', 'Hyaluronic acid fillers to add volume and smooth facial lines', 45, 350.0)"
    )
    conn.execute(
        "INSERT INTO treatments (name, description, duration_minutes, price) "
        "VALUES ('Laser Hair Removal', 'Laser-based permanent hair reduction treatment', 60, 120.0)"
    )
    conn.execute(
        "INSERT INTO treatments (name, description, duration_minutes, price) "
        "VALUES ('Chemical Peel', 'Exfoliating treatment to improve skin texture and tone', 45, 150.0)"
    )
    conn.execute(
        "INSERT INTO treatments (name, description, duration_minutes, price) "
        "VALUES ('Microdermabrasion', 'Non-invasive skin resurfacing to remove dead skin cells', 30, 90.0)"
    )

    # Dr. Smith: Botox Injection, Dermal Fillers, Chemical Peel
    conn.execute("INSERT INTO doctor_treatments (doctor_id, treatment_id) VALUES (1, 1)")
    conn.execute("INSERT INTO doctor_treatments (doctor_id, treatment_id) VALUES (1, 2)")
    conn.execute("INSERT INTO doctor_treatments (doctor_id, treatment_id) VALUES (1, 4)")
    # Dr. Lee: Laser Hair Removal, Chemical Peel, Microdermabrasion
    conn.execute("INSERT INTO doctor_treatments (doctor_id, treatment_id) VALUES (2, 3)")
    conn.execute("INSERT INTO doctor_treatments (doctor_id, treatment_id) VALUES (2, 4)")
    conn.execute("INSERT INTO doctor_treatments (doctor_id, treatment_id) VALUES (2, 5)")

    # Availability for 2026-04-01
    for time in ['09:00', '09:30', '10:00', '10:30', '11:00']:
        conn.execute(
            "INSERT INTO availability (doctor_id, date, time) VALUES (1, '2026-04-01', ?)",
            (time,)
        )
    for time in ['09:00', '09:30', '10:00', '10:30', '11:00']:
        conn.execute(
            "INSERT INTO availability (doctor_id, date, time) VALUES (2, '2026-04-01', ?)",
            (time,)
        )

    conn.commit()
