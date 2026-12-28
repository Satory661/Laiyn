from app.services.calendar_tools import execute_calendar_action

from app.services.reminder_tools import execute_reminder_action

from app.database.storage import (
    add_note,
    get_notes,
    add_task,
    get_tasks,
    complete_task
)


def execute_action(action):
    if not isinstance(action, dict):
        return "Некорректное действие."

    name = action.get("name")
    content = action.get("content")

    if name in ("add_note", "add_task"):
        if not isinstance(content, str):
            return "Не указано содержание."

        content = content.strip()

        if not 0 < len(content) <= 1000:
            return "Некорректная длина текста."

        if name == "add_note":
            note_id = add_note(content)
            return f"Сохранил заметку №{note_id}: {content}"

        task_id = add_task(content)
        return f"Добавил задачу №{task_id}: {content}"

    if name == "get_notes":
        notes = get_notes(limit=20)

        if not notes:
            return "У тебя пока нет заметок."

        return "Твои заметки:\n\n" + "\n".join(
            f"#{n['id']} — {n['content']}"
            for n in notes
        )

    if name == "get_tasks":
        tasks = get_tasks(limit=20)

        if not tasks:
            return "У тебя пока нет задач."

        lines = []

        for task in tasks:
            status = "✅" if task["completed"] else "⬜"
            lines.append(
                f"{status} #{task['id']} — {task['content']}"
            )

        return "Твои задачи:\n\n" + "\n".join(lines)

    if name == "complete_task":
        task_id = action.get("id")

        if (
            type(task_id) is not int
            or not 1 <= task_id <= 9223372036854775807
        ):
            return "Уточни номер задачи."

        if complete_task(task_id):
            return f"Отметил задачу №{task_id} выполненной."

        return "Задача не найдена или уже выполнена."

    if name in (
        "add_reminder",
        "get_reminders",
        "cancel_reminder",
        "reschedule_reminder"
    ):
        return execute_reminder_action(action)

    if name in (
        "add_event",
        "get_schedule",
        "cancel_event"
    ):
        return execute_calendar_action(action)

    return "Такой инструмент пока недоступен."
