import asyncio
import logging

from aiogram import Bot, Dispatcher, F

from app.config import load_config

from app.database.storage import init_db
from app.database.reminders import init_reminders
from app.services.scheduler import scheduler_loop
from app.handlers import commands, chat

BOT_TOKEN, OWNER_ID = load_config()

dp = Dispatcher()

dp.message.filter(
    F.chat.type == "private",
    F.from_user.id == OWNER_ID
)

dp.include_router(commands.router)
dp.include_router(chat.router)


async def main():
    logging.basicConfig(level=logging.INFO)

    init_db()

    async with Bot(token=BOT_TOKEN) as bot:
        print("Laiyn is online")
        init_reminders()

        scheduler_task = asyncio.create_task(
            scheduler_loop(bot, OWNER_ID)
        )

        try:
            await dp.start_polling(
                bot,
                handle_as_tasks=False
            )
        finally:
            scheduler_task.cancel()
            await asyncio.gather(
                scheduler_task,
                return_exceptions=True
            )



if __name__ == "__main__":
    asyncio.run(main())
