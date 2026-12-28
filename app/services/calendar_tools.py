import sqlite3

from contextlib import closing
from datetime import datetime, timedelta
from app.config import get_timezone
from app.database import storage


def init_calendar():
    with closing(sqlite3.connect(storage.DB_PATH)) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                start_at INTEGER NOT NULL,
                end_at INTEGER NOT NULL,
                cancelled INTEGER NOT NULL DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)


def execute_calendar_action(action):
    init_calendar()

    tz = get_timezone()
    now = datetime.now(tz)
    name = action.get("name")

    def parse_time(value):
        return datetime.strptime(
            value, "%Y-%m-%d %H:%M"
        ).replace(tzinfo=tz)

    def format_time(value):
        return datetime.fromtimestamp(
            value, tz
        ).strftime("%d.%m.%Y %H:%M")

    with closing(sqlite3.connect(storage.DB_PATH)) as conn, conn:

        if name == "add_event":
            title = action.get("title")

            if not isinstance(title, str):
                return "Уточни название события."

            title = title.strip()

            if not 0 < len(title) <= 500:
                return "Некорректное название события."

            try:
                start = parse_time(action.get("start"))
                end = parse_time(action.get("end"))
            except (ValueError, TypeError):
                return "Уточни время начала и окончания."

            if end <= start:
                return "Окончание должно быть позже начала."

            if start <= now:
                return "Время начала события уже прошло."

            if end - start > timedelta(days=1):
                return "Событие пока не может длиться больше суток."

            start_at = int(start.timestamp())
            end_at = int(end.timestamp())

            conn.execute("BEGIN IMMEDIATE")

            conflict = conn.execute("""
                SELECT title, start_at, end_at
                FROM events
                WHERE cancelled = 0
                AND start_at < ?
                AND end_at > ?
                LIMIT 1
            """, (end_at, start_at)).fetchone()

            if conflict:
                return (
                    "Это время уже занято:\n"
                    f"{conflict[0]}\n"
                    f"{format_time(conflict[1])} — "
                    f"{format_time(conflict[2])}"
                )

            cursor = conn.execute("""
                INSERT INTO events (title, start_at, end_at)
                VALUES (?, ?, ?)
            """, (title, start_at, end_at))

            return (
                f"Событие №{cursor.lastrowid} добавлено.\n"
                f"{title}\n"
                f"{format_time(start_at)} — "
                f"{format_time(end_at)}"
            )

        if name == "get_schedule":
            try:
                day = action.get(
                    "date", now.strftime("%Y-%m-%d")
                )

                start = datetime.strptime(
                    day, "%Y-%m-%d"
                ).replace(tzinfo=tz)

                days = action.get("days", 1)

                if type(days) is not int or not 1 <= days <= 7:
                    raise ValueError

            except (ValueError, TypeError):
                return "Уточни дату расписания."

            end = start + timedelta(days=days)

            rows = conn.execute("""
                SELECT id, title, start_at, end_at
                FROM events
                WHERE cancelled = 0
                AND start_at < ?
                AND end_at > ?
                ORDER BY start_at
            """, (
                int(end.timestamp()),
                int(start.timestamp())
            )).fetchall()

            if not rows:
                return "На этот период событий нет."

            lines = ["Твое расписание:"]

            for rid, title, start_at, end_at in rows:
                lines.append(
                    f"#{rid} — {title}\n"
                    f"{format_time(start_at)} — "
                    f"{format_time(end_at)}"
                )

            return "\n\n".join(lines)

        if name == "cancel_event":
            rid = action.get("id")

            if type(rid) is not int or not 1 <= rid <= 9223372036854775807:
                return "Уточни номер события."

            cursor = conn.execute("""
                UPDATE events SET cancelled = 1
                WHERE id = ? AND cancelled = 0
            """, (rid,))

            if cursor.rowcount:
                return f"Событие №{rid} отменено."

            return "Активное событие не найдено."

    return "Неизвестное действие календаря."
