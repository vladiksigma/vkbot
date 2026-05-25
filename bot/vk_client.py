"""VK Audio client — fetches playlist tracks and downloads them."""

import os
import re
from dataclasses import dataclass

import aiohttp
import vk_api
from vk_api.audio import VkAudio

from bot.config import DOWNLOAD_DIR, VK_LOGIN, VK_PASSWORD, VK_TOKEN


@dataclass
class Track:
    title: str
    artist: str
    url: str
    duration: int


def _create_vk_session() -> vk_api.VkApi:
    """Create and authenticate a VK session."""
    if VK_TOKEN:
        session = vk_api.VkApi(token=VK_TOKEN)
    else:
        session = vk_api.VkApi(login=VK_LOGIN, password=VK_PASSWORD)
        session.auth()
    return session


_vk_session: vk_api.VkApi | None = None
_vk_audio: VkAudio | None = None


def get_vk_audio() -> VkAudio:
    """Get or create a VkAudio instance."""
    global _vk_session, _vk_audio
    if _vk_audio is None:
        _vk_session = _create_vk_session()
        _vk_audio = VkAudio(_vk_session)
    return _vk_audio


def parse_playlist_url(url: str) -> tuple[int, int, str | None]:
    """Parse a VK playlist URL and extract owner_id, album_id, access_hash.

    Supported formats:
    - https://vk.com/music/playlist/OWNER_ID_ALBUM_ID_ACCESS_HASH
    - https://vk.com/music/playlist/OWNER_ID_ALBUM_ID
    - https://vk.com/audio?act=audio_playlist{OWNER_ID}_{ALBUM_ID}_{ACCESS_HASH}
    - https://vk.com/audios{OWNER_ID}?section=playlists&z=audio_playlist{OWNER_ID}_{ALBUM_ID}
    """
    # Pattern: /music/playlist/{owner_id}_{album_id}_{access_hash}
    match = re.search(
        r"/music/playlist/(-?\d+)_(\d+)(?:_([a-f0-9]+))?",
        url,
    )
    if match:
        owner_id = int(match.group(1))
        album_id = int(match.group(2))
        access_hash = match.group(3)
        return owner_id, album_id, access_hash

    # Pattern: audio_playlist{owner_id}_{album_id}_{access_hash}
    match = re.search(
        r"audio_playlist(-?\d+)_(\d+)(?:[/_]([a-f0-9]+))?",
        url,
    )
    if match:
        owner_id = int(match.group(1))
        album_id = int(match.group(2))
        access_hash = match.group(3)
        return owner_id, album_id, access_hash

    raise ValueError(
        "Не удалось распарсить ссылку на плейлист. "
        "Поддерживаемые форматы:\n"
        "• https://vk.com/music/playlist/OWNER_ALBUM_HASH\n"
        "• https://vk.com/audio?act=audio_playlistOWNER_ALBUM_HASH"
    )


def get_playlist_tracks(owner_id: int, album_id: int, access_hash: str | None) -> list[Track]:
    """Fetch all tracks from a VK playlist."""
    audio = get_vk_audio()
    raw_tracks = audio.get(owner_id=owner_id, album_id=album_id, access_hash=access_hash or "")
    tracks = []
    for t in raw_tracks:
        if not t.get("url"):
            continue
        tracks.append(
            Track(
                title=t.get("title", "Unknown"),
                artist=t.get("artist", "Unknown"),
                url=t["url"],
                duration=t.get("duration", 0),
            )
        )
    return tracks


async def download_track(track: Track, index: int) -> str | None:
    """Download a single track to disk and return the file path."""
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    safe_name = re.sub(r'[\\/*?:"<>|]', "", f"{track.artist} - {track.title}")
    filename = f"{index:03d}_{safe_name[:80]}.mp3"
    filepath = os.path.join(DOWNLOAD_DIR, filename)

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(track.url) as resp:
                if resp.status != 200:
                    return None
                with open(filepath, "wb") as f:
                    async for chunk in resp.content.iter_chunked(1024 * 64):
                        f.write(chunk)
        return filepath
    except Exception:
        return None


def cleanup_file(filepath: str) -> None:
    """Remove a downloaded file."""
    try:
        os.remove(filepath)
    except OSError:
        pass
