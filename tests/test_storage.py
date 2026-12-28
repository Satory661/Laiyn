import time
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from app.database import storage
from app.database.reminders import (
    init_reminders,
    add_reminder,
    get_due_reminders,
    get_pending_reminders,
    mark_reminder_sent,
    cancel_reminder
)


class StorageTests(unittest.TestCase):

    def setUp(self):
        self.original_path = storage.DB_PATH
        self.temp = TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)
        self.addCleanup(
            setattr, storage, "DB_PATH", self.original_path
        )

        storage.DB_PATH = Path(self.temp.name) / "data/laiyn.db"

        storage.init_db()
        init_reminders()

    def test_database_initialization(self):
        self.assertTrue(storage.DB_PATH.exists())

    def test_tasks(self):
        task_id = storage.add_task("Test task")
        self.assertTrue(storage.complete_task(task_id))
        self.assertTrue(storage.get_tasks()[0]["completed"])

    def test_notes(self):
        storage.add_note("Test note")
        self.assertEqual(
            storage.get_notes()[0]["content"], "Test note"
        )

    def test_memory(self):
        storage.save_memory("color", "Blue", "preferences")
        storage.save_memory("color", "Green", "preferences")

        memories = storage.get_memories()

        self.assertEqual(len(memories), 1)
        self.assertEqual(memories[0]["content"], "Green")
        self.assertTrue(storage.delete_memory("color"))

    def test_history(self):
        storage.save_message("user", "Hello")
        storage.save_message("assistant", "Hi")

        history = storage.get_history()

        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "user")

    def test_reminder(self):
        rid = add_reminder("Test", int(time.time()) - 10)

        self.assertEqual(len(get_due_reminders()), 1)

        mark_reminder_sent(rid)

        self.assertEqual(get_due_reminders(), [])
        self.assertEqual(get_pending_reminders(), [])

    def test_recurring_reminder(self):
        rid = add_reminder(
            "Daily test", int(time.time()) - 10, 1
        )

        mark_reminder_sent(rid)

        self.assertEqual(get_due_reminders(), [])
        self.assertEqual(len(get_pending_reminders()), 1)

    def test_cancel_reminder(self):
        rid = add_reminder("Test", int(time.time()) + 3600)

        self.assertTrue(cancel_reminder(rid))
        self.assertEqual(get_pending_reminders(), [])


if __name__ == "__main__":
    unittest.main()
