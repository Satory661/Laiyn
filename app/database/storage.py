import sqlite3
from pathlib import Path
from contextlib import closing

DB_PATH = Path(__file__).resolve().parents[2] / "data/laiyn.db"


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                completed INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                memory_key TEXT NOT NULL UNIQUE,
                content TEXT NOT NULL,
                category TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)


def save_message(role, content):
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)",
            (role, content)
        )


def get_history(limit=20):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages "
            "ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()

    return [
        {"role": role, "content": content}
        for role, content in reversed(rows)
    ]


def save_memory(memory_key, content, category):
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute(
            """
            INSERT INTO memories (memory_key, content, category)
            VALUES (?, ?, ?)
            ON CONFLICT(memory_key) DO UPDATE SET
                content = excluded.content,
                category = excluded.category,
                updated_at = CURRENT_TIMESTAMP
            """,
            (memory_key, content, category)
        )


def get_memories(limit=30):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        rows = conn.execute(
            """
            SELECT memory_key, content, category
            FROM memories
            ORDER BY updated_at DESC, id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [
        {
            "key": key,
            "content": content,
            "category": category
        }
        for key, content, category in rows
    ]


def delete_memory(memory_key):
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        cursor = conn.execute(
            "DELETE FROM memories WHERE memory_key = ?",
            (memory_key,)
        )

        return cursor.rowcount > 0


def add_note(content):
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        cursor = conn.execute(
            "INSERT INTO notes (content) VALUES (?)",
            (content,)
        )
        return cursor.lastrowid


def get_notes(limit=20):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        rows = conn.execute(
            """
            SELECT id, content, created_at
            FROM notes
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [
        {
            "id": note_id,
            "content": content,
            "created_at": created_at
        }
        for note_id, content, created_at in rows
    ]


def add_task(content):
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        cursor = conn.execute(
            "INSERT INTO tasks (content) VALUES (?)",
            (content,)
        )
        return cursor.lastrowid


def get_tasks(limit=20):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        rows = conn.execute(
            """
            SELECT id, content, completed, created_at
            FROM tasks
            ORDER BY completed ASC, id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [
        {
            "id": task_id,
            "content": content,
            "completed": bool(completed),
            "created_at": created_at
        }
        for task_id, content, completed, created_at in rows
    ]


def complete_task(task_id):
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        cursor = conn.execute(
            """
            UPDATE tasks
            SET completed = 1
            WHERE id = ? AND completed = 0
            """,
            (task_id,)
        )
        return cursor.rowcount > 0
