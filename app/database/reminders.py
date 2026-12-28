import sqlite3
import time
from contextlib import closing

from app.database import storage


def init_reminders():
    with closing(sqlite3.connect(storage.DB_PATH)) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                remind_at INTEGER NOT NULL,
                sent INTEGER NOT NULL DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)


        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(reminders)"
            )
        }

        if "repeat_days" not in columns:
            conn.execute(
                "ALTER TABLE reminders ADD COLUMN "
                "repeat_days INTEGER NOT NULL DEFAULT 0"
            )


def add_reminder(content, remind_at, repeat_days=0):
    with closing(sqlite3.connect(storage.DB_PATH)) as conn, conn:
        cursor = conn.execute(
            """
            INSERT INTO reminders (content, remind_at, repeat_days)
            VALUES (?, ?, ?)
            """,
            (content, remind_at, repeat_days)
        )
        return cursor.lastrowid


def get_due_reminders():
    now = int(time.time())

    with closing(sqlite3.connect(storage.DB_PATH)) as conn:
        rows = conn.execute(
            """
            SELECT id, content, remind_at
            FROM reminders
            WHERE sent = 0 AND remind_at <= ?
            ORDER BY remind_at ASC
            """,
            (now,)
        ).fetchall()

    return [
        {
            "id": reminder_id,
            "content": content,
            "remind_at": remind_at
        }
        for reminder_id, content, remind_at in rows
    ]



def mark_reminder_sent(reminder_id):
    with closing(sqlite3.connect(storage.DB_PATH)) as conn, conn:
        row = conn.execute(
            "SELECT remind_at, repeat_days FROM reminders "
            "WHERE id = ? AND sent = 0",
            (reminder_id,)
        ).fetchone()

        if row is None:
            return

        remind_at, repeat_days = row

        if repeat_days:
            period = repeat_days * 86400
            now = int(time.time())
            steps = max(1, (now - remind_at) // period + 1)
            next_at = remind_at + steps * period

            conn.execute(
                "UPDATE reminders SET remind_at = ? "
                "WHERE id = ? AND sent = 0",
                (next_at, reminder_id)
            )
        else:
            conn.execute(
                "UPDATE reminders SET sent = 1 WHERE id = ?",
                (reminder_id,)
            )


def get_pending_reminders(limit=20):
    with closing(sqlite3.connect(storage.DB_PATH)) as conn:
        rows = conn.execute(
            """
            SELECT id, content, remind_at
            FROM reminders
            WHERE sent = 0
            ORDER BY remind_at ASC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [
        {"id": rid, "content": content, "remind_at": remind_at}
        for rid, content, remind_at in rows
    ]


def cancel_reminder(reminder_id):
    with closing(sqlite3.connect(storage.DB_PATH)) as conn, conn:
        cursor = conn.execute(
            "UPDATE reminders SET sent = 2 "
            "WHERE id = ? AND sent = 0",
            (reminder_id,)
        )
        return cursor.rowcount > 0


def reschedule_reminder(reminder_id, remind_at):
    with closing(sqlite3.connect(storage.DB_PATH)) as conn, conn:
        cursor = conn.execute(
            "UPDATE reminders SET remind_at = ? "
            "WHERE id = ? AND sent = 0",
            (remind_at, reminder_id)
        )
        return cursor.rowcount > 0
