import time

from datetime import datetime

from app.config import get_timezone
from app.database.reminders import (
    add_reminder,
    cancel_reminder,
    reschedule_reminder,
    get_pending_reminders
)


def execute_reminder_action(action):
    timezone = get_timezone()

    if action["name"] == "get_reminders":
        reminders = get_pending_reminders()

        if not reminders:
            return "У тебя нет ожидающих напоминаний."

        lines = ["Ближайшие напоминания:\n"]

        for reminder in reminders:
            date = datetime.fromtimestamp(
                reminder["remind_at"], timezone
            )

            lines.append(
                f"#{reminder['id']} — "
                f"{date:%d.%m.%Y %H:%M}\n"
                f"{reminder['content']}"
            )

        return "\n\n".join(lines)


    name = action.get("name")

    if name in ("cancel_reminder", "reschedule_reminder"):
        reminder_id = action.get("id")

        if (
            type(reminder_id) is not int
            or not 1 <= reminder_id <= 9223372036854775807
        ):
            return "Уточни номер напоминания."

        if name == "cancel_reminder":
            if cancel_reminder(reminder_id):
                return f"Напоминание №{reminder_id} отменено."

            return "Активное напоминание не найдено."

    repeat_days = action.get("repeat_days", 0)

    if type(repeat_days) is not int or repeat_days not in (0, 1, 7):
        return "Поддерживаются ежедневные и еженедельные повторения."

    content = action.get("content")
    minutes = action.get("minutes")
    at = action.get("at")

    if name == "reschedule_reminder":
        content = "Перенос напоминания"

    if not isinstance(content, str):
        return "Уточни, о чем напомнить."

    content = content.strip()

    if not 0 < len(content) <= 1000:
        return "Некорректное содержание напоминания."

    if minutes is not None and at is not None:
        return "Уточни время напоминания."

    if type(minutes) is int and 1 <= minutes <= 525600:
        remind_at = int(time.time()) + minutes * 60

    elif isinstance(at, str) and minutes is None:
        try:
            date = datetime.strptime(
                at, "%Y-%m-%d %H:%M"
            ).replace(tzinfo=timezone)

            remind_at = int(date.timestamp())

        except ValueError:
            return "Не удалось определить время."

    else:
        return "Уточни, когда тебе напомнить."

    if remind_at <= time.time():
        return "Указанное время уже прошло."

    if name == "reschedule_reminder":
        if not reschedule_reminder(reminder_id, remind_at):
            return "Активное напоминание не найдено."

        date = datetime.fromtimestamp(remind_at, timezone)
        return f"Напоминание №{reminder_id} перенесено на {date:%d.%m.%Y %H:%M}."

    reminder_id = add_reminder(
        content, remind_at, repeat_days
    )

    date = datetime.fromtimestamp(
        remind_at, timezone
    )

    return (
        f"Напоминание №{reminder_id} создано.\n"
        f"{date:%d.%m.%Y %H:%M} ({timezone.key})\n"
        f"{content}"
        + (
            "\nПовторение: ежедневно" if repeat_days == 1
            else "\nПовторение: еженедельно" if repeat_days == 7
            else ""
        )
    )
