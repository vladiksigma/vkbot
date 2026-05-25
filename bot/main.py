"""Entry point for the VK Music Telegram bot."""

import asyncio
import logging
from contextlib import asynccontextmanager

from aiogram import Bot, Dispatcher
from fastapi import FastAPI

from bot.config import TELEGRAM_BOT_TOKEN
from bot.handlers import router

dp = Dispatcher()
dp.include_router(router)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    if TELEGRAM_BOT_TOKEN:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        logging.info("Starting VK Music Bot polling...")
        polling_task = asyncio.create_task(dp.start_polling(bot))
    else:
        polling_task = None
        logging.warning("TELEGRAM_BOT_TOKEN not set — bot polling disabled")
    yield
    if polling_task:
        polling_task.cancel()
        try:
            await polling_task
        except asyncio.CancelledError:
            pass


app = FastAPI(lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok", "bot_configured": bool(TELEGRAM_BOT_TOKEN)}
