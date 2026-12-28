import asyncio
import logging

from app.database.reminders import (
    get_due_reminders,
    mark_reminder_sent
)


async def deliver_reminders(bot, chat_id):
    for reminder in get_due_reminders():
        try:
            await bot.send_message(
                chat_id=chat_id,
                text=f"🔔 Напоминание:\n\n{reminder['content']}"
            )

            mark_reminder_sent(reminder["id"])

            logging.info(
                "Reminder %s delivered",
                reminder["id"]
            )

        except Exception as error:
            logging.error(
                "Reminder delivery failed: %s",
                type(error).__name__
            )


async def scheduler_loop(bot, chat_id):
    logging.info("Scheduler started")

    while True:
        try:
            await deliver_reminders(bot, chat_id)

        except Exception as error:
            logging.error(
                "Scheduler error: %s",
                type(error).__name__
            )

        await asyncio.sleep(5)
