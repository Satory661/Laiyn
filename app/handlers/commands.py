import time

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.database.storage import (
    get_memories, delete_memory,
    add_note, get_notes,
    add_task, get_tasks, complete_task
)
from app.database.reminders import add_reminder

router = Router(name="commands")


@router.message(Command("start"))
async def start(message: Message):
    await message.answer("Laiyn online.")



@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "/start — запуск\n"
        "/help — помощь\n"
        "/id — Telegram ID\n\n"
        "Или просто напиши мне."
    )



@router.message(Command("id"))
async def get_id(message: Message):
    await message.answer(str(message.from_user.id))



@router.message(Command("memories"))
async def show_memories(message: Message):
    parts = message.text.split(maxsplit=1)

    try:
        page = int(parts[1]) if len(parts) > 1 else 1
    except ValueError:
        await message.answer("Пример: /memories 2")
        return

    memories = get_memories(limit=-1)

    if not memories:
        await message.answer("Моя долговременная память пока пуста.")
        return

    page_size = 5
    pages = (len(memories) + page_size - 1) // page_size

    if page < 1 or page > pages:
        await message.answer(f"Доступные страницы: 1–{pages}")
        return

    start = (page - 1) * page_size

    lines = [
        f"Долговременная память\n"
        f"Всего записей: {len(memories)}\n"
        f"Страница: {page}/{pages}\n"
    ]

    for memory in memories[start:start + page_size]:
        lines.append(
            f"{memory['key']}\n"
            f"{memory['content']}\n"
            f"Категория: {memory['category']}"
        )

    answer = "\n\n".join(lines)

    for i in range(0, len(answer), 1800):
        await message.answer(answer[i:i + 1800])



@router.message(Command("forget"))
async def forget_memory(message: Message):
    parts = message.text.split(maxsplit=1)

    if len(parts) != 2:
        await message.answer(
            "Укажи ключ воспоминания.\n"
            "Пример: /forget favorite_color"
        )
        return

    key = parts[1].strip()

    if delete_memory(key):
        await message.answer(
            f"Удалено из долговременной памяти: {key}"
        )
    else:
        await message.answer("Такого воспоминания нет.")



@router.message(Command("note"))
async def create_note(message: Message):
    parts = message.text.split(maxsplit=1)

    if len(parts) != 2:
        await message.answer("Пример: /note Идея для проекта")
        return

    note_id = add_note(parts[1].strip())
    await message.answer(f"Заметка №{note_id} сохранена.")



@router.message(Command("notes"))
async def list_notes(message: Message):
    notes = get_notes(limit=20)

    if not notes:
        await message.answer("У тебя пока нет заметок.")
        return

    lines = ["Твои заметки:\n"]

    for note in notes:
        lines.append(
            f"#{note['id']} — {note['content']}"
        )

    answer = "\n\n".join(lines)

    for i in range(0, len(answer), 1800):
        await message.answer(answer[i:i + 1800])



@router.message(Command("task"))
async def create_task(message: Message):
    parts = message.text.split(maxsplit=1)

    if len(parts) != 2:
        await message.answer("Пример: /task Изучить Python")
        return

    task_id = add_task(parts[1].strip())
    await message.answer(f"Задача №{task_id} создана.")



@router.message(Command("tasks"))
async def list_tasks(message: Message):
    tasks = get_tasks(limit=20)

    if not tasks:
        await message.answer("У тебя пока нет задач.")
        return

    lines = ["Твои задачи:\n"]

    for task in tasks:
        status = "✅" if task["completed"] else "⬜"

        lines.append(
            f"{status} #{task['id']} — {task['content']}"
        )

    answer = "\n".join(lines)

    for i in range(0, len(answer), 1800):
        await message.answer(answer[i:i + 1800])



@router.message(Command("done"))
async def finish_task(message: Message):
    parts = message.text.split(maxsplit=1)

    try:
        task_id = int(parts[1])

        if not 1 <= task_id <= 9223372036854775807:
            raise ValueError

    except (IndexError, ValueError):
        await message.answer("Пример: /done 1")
        return

    if complete_task(task_id):
        await message.answer(f"Задача №{task_id} выполнена.")
    else:
        await message.answer(
            "Задача не найдена или уже выполнена."
        )



@router.message(Command("remind"))
async def create_reminder(message: Message):
    parts = message.text.split(maxsplit=2)

    try:
        minutes = int(parts[1])
        content = parts[2].strip()

        if not 1 <= minutes <= 525600:
            raise ValueError

        if not 0 < len(content) <= 1000:
            raise ValueError

    except (IndexError, ValueError):
        await message.answer(
            "Пример: /remind 5 Выпить воды"
        )
        return

    remind_at = int(time.time()) + minutes * 60
    reminder_id = add_reminder(content, remind_at)

    await message.answer(
        f"Напоминание №{reminder_id} создано.\n"
        f"Через {minutes} мин.: {content}"
    )

