import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "alumni.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return salt.hex() + ":" + digest.hex()

def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split(":", 1)
        candidate = hash_password(password, bytes.fromhex(salt_hex))
        return candidate.split(":", 1)[1] == digest_hex
    except (ValueError, AttributeError):
        return False

def init_db():
    with get_connection() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS alumni (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            mobile TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            enrollment_no TEXT UNIQUE NOT NULL,
            department TEXT NOT NULL,
            graduation_year INTEGER NOT NULL,
            organization TEXT DEFAULT '',
            job_position TEXT DEFAULT '',
            city TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            event_date TEXT NOT NULL,
            event_time TEXT DEFAULT '',
            venue TEXT NOT NULL,
            category TEXT DEFAULT 'Alumni Meet',
            deadline TEXT NOT NULL,
            capacity INTEGER NOT NULL DEFAULT 100,
            status TEXT NOT NULL DEFAULT 'Upcoming'
        );
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alumni_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            registered_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Registered',
            UNIQUE(alumni_id, event_id),
            FOREIGN KEY(alumni_id) REFERENCES alumni(id) ON DELETE CASCADE,
            FOREIGN KEY(event_id) REFERENCES events(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration_id INTEGER NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'Absent',
            marked_at TEXT,
            FOREIGN KEY(registration_id) REFERENCES registrations(id) ON DELETE CASCADE
        );
        """)
        admin = con.execute("SELECT id FROM admins WHERE username='admin'").fetchone()
        if not admin:
            con.execute("INSERT INTO admins(username, password_hash) VALUES(?, ?)",
                        ("admin", hash_password("admin123")))

def create_alumni(data):
    with get_connection() as con:
        con.execute("""INSERT INTO alumni
        (full_name,email,mobile,password_hash,enrollment_no,department,graduation_year,
         organization,job_position,city,created_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (data["full_name"], data["email"].lower(), data["mobile"], hash_password(data["password"]),
         data["enrollment_no"], data["department"], data["graduation_year"],
         data.get("organization",""), data.get("job_position",""), data.get("city",""),
         datetime.now().isoformat(timespec="seconds")))

def authenticate(username, password, role):
    with get_connection() as con:
        if role == "Admin":
            row = con.execute("SELECT * FROM admins WHERE username=?", (username,)).fetchone()
        else:
            row = con.execute("SELECT * FROM alumni WHERE email=?", (username.lower(),)).fetchone()
        if row and verify_password(password, row["password_hash"]):
            return dict(row)
    return None

def fetch_all(sql, params=()):
    with get_connection() as con:
        return [dict(r) for r in con.execute(sql, params).fetchall()]

def execute(sql, params=()):
    with get_connection() as con:
        cur = con.execute(sql, params)
        return cur.lastrowid

def count(sql, params=()):
    with get_connection() as con:
        return con.execute(sql, params).fetchone()[0]

def change_alumni_password(alumni_id, new_password):
    execute("UPDATE alumni SET password_hash=? WHERE id=?",
            (hash_password(new_password), alumni_id))
