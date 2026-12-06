import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).with_name("newyear.db")


def connect():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT NOT NULL,
            username TEXT,
            points INTEGER NOT NULL DEFAULT 0,
            invited_by INTEGER,
            joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(invited_by) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS daily_actions (
            user_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            action_date TEXT NOT NULL,
            PRIMARY KEY(user_id, action, action_date),
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS santa_rooms (
            code TEXT PRIMARY KEY,
            owner_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'open',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(owner_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS santa_members (
            code TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            full_name TEXT NOT NULL,
            PRIMARY KEY(code, user_id),
            FOREIGN KEY(code) REFERENCES santa_rooms(code) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        );
        """)


def upsert_user(user_id: int, full_name: str, username: str | None = None):
    with connect() as db:
        db.execute(
            """INSERT INTO users(user_id, full_name, username)
               VALUES (?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET
               full_name=excluded.full_name, username=excluded.username""",
            (user_id, full_name, username),
        )


def get_user(user_id: int):
    with connect() as db:
        return db.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()


def add_points(user_id: int, amount: int):
    with connect() as db:
        db.execute("UPDATE users SET points=points+? WHERE user_id=?", (amount, user_id))


def get_points(user_id: int) -> int:
    row = get_user(user_id)
    return int(row["points"]) if row else 0


def claim_daily_action(user_id: int, action: str) -> bool:
    today = date.today().isoformat()
    with connect() as db:
        try:
            db.execute(
                "INSERT INTO daily_actions(user_id, action, action_date) VALUES(?,?,?)",
                (user_id, action, today),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def leaderboard(limit: int = 10):
    with connect() as db:
        return db.execute(
            "SELECT full_name, points FROM users ORDER BY points DESC, joined_at ASC LIMIT ?",
            (limit,),
        ).fetchall()


def register_referral(new_user_id: int, inviter_id: int) -> bool:
    if new_user_id == inviter_id:
        return False
    with connect() as db:
        inviter = db.execute("SELECT user_id FROM users WHERE user_id=?", (inviter_id,)).fetchone()
        new_user = db.execute("SELECT invited_by FROM users WHERE user_id=?", (new_user_id,)).fetchone()
        if not inviter or not new_user or new_user["invited_by"] is not None:
            return False
        db.execute("UPDATE users SET invited_by=? WHERE user_id=?", (inviter_id, new_user_id))
        db.execute("UPDATE users SET points=points+10 WHERE user_id=?", (inviter_id,))
        return True


def create_santa_room(code: str, owner_id: int, title: str):
    with connect() as db:
        db.execute(
            "INSERT INTO santa_rooms(code, owner_id, title) VALUES(?,?,?)",
            (code, owner_id, title),
        )


def get_santa_room(code: str):
    with connect() as db:
        return db.execute("SELECT * FROM santa_rooms WHERE code=?", (code.upper(),)).fetchone()


def join_santa_room(code: str, user_id: int, full_name: str) -> bool:
    with connect() as db:
        room = db.execute(
            "SELECT status FROM santa_rooms WHERE code=?", (code.upper(),)
        ).fetchone()
        if not room or room["status"] != "open":
            return False
        try:
            db.execute(
                "INSERT INTO santa_members(code, user_id, full_name) VALUES(?,?,?)",
                (code.upper(), user_id, full_name),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def santa_members(code: str):
    with connect() as db:
        return db.execute(
            "SELECT user_id, full_name FROM santa_members WHERE code=? ORDER BY full_name",
            (code.upper(),),
        ).fetchall()


def close_santa_room(code: str):
    with connect() as db:
        db.execute("UPDATE santa_rooms SET status='drawn' WHERE code=?", (code.upper(),))
