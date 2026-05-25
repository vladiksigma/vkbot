"""Telegram bot handlers."""

import asyncio
import logging

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile, Message

from bot.vk_client import (
    cleanup_file,
    download_track,
    get_playlist_tracks,
    parse_playlist_url,
)

logger = logging.getLogger(__name__)
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "👋 Привет! Отправь мне ссылку на VK плейлист, и я скину все треки.\n\n"
        "Поддерживаемые форматы ссылок:\n"
        "• https://vk.com/music/playlist/123_456_hash\n"
        "• https://vk.com/audio?act=audio_playlist123_456_hash"
    )


@router.message(F.text.regexp(r"https?://vk\.com/"))
async def handle_playlist_link(message: Message) -> None:
    url = message.text.strip()

    # Parse the URL
    try:
        owner_id, album_id, access_hash = parse_playlist_url(url)
    except ValueError as e:
        await message.answer(str(e))
        return

    status_msg = await message.answer("🔍 Получаю список треков...")

    # Fetch tracks (blocking call, run in executor)
    loop = asyncio.get_event_loop()
    try:
        tracks = await loop.run_in_executor(
            None, get_playlist_tracks, owner_id, album_id, access_hash
        )
    except Exception as e:
        logger.exception("Failed to fetch playlist")
        await status_msg.edit_text(f"❌ Ошибка при получении плейлиста: {e}")
        return

    if not tracks:
        await status_msg.edit_text("❌ Плейлист пуст или недоступен.")
        return

    await status_msg.edit_text(f"📋 Найдено {len(tracks)} треков. Начинаю скачивание и отправку...")

    sent_count = 0
    fail_count = 0

    for i, track in enumerate(tracks, 1):
        filepath = await download_track(track, i)
        if filepath is None:
            fail_count += 1
            continue

        try:
            audio_file = FSInputFile(filepath)
            await message.answer_audio(
                audio=audio_file,
                title=track.title,
                performer=track.artist,
                duration=track.duration,
            )
            sent_count += 1
        except Exception as e:
            logger.warning("Failed to send track %s: %s", track.title, e)
            fail_count += 1
        finally:
            cleanup_file(filepath)

        # Small delay to avoid Telegram rate limits
        if i % 5 == 0:
            await asyncio.sleep(1)

    # Final status
    result_parts = [f"✅ Отправлено: {sent_count}/{len(tracks)}"]
    if fail_count:
        result_parts.append(f"⚠️ Не удалось: {fail_count}")
    await status_msg.edit_text("\n".join(result_parts))


@router.message()
async def handle_unknown(message: Message) -> None:
    if message.text:
        await message.answer(
            "Отправь ссылку на VK плейлист, например:\nhttps://vk.com/music/playlist/123_456_hash"
        )
