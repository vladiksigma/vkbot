"""Entry point for the VK Music Telegram bot."""

import asyncio
import logging

from aiogram import Bot, Dispatcher

from bot.config import TELEGRAM_BOT_TOKEN
from bot.handlers import router


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    bot = Bot(token=TELEGRAM_BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    logging.info("Starting VK Music Bot...")
    asyncio.run(dp.start_polling(bot))


if __name__ == "__main__":
    main()
