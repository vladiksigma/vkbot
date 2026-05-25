import os

from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

VK_LOGIN = os.getenv("VK_LOGIN", "")
VK_PASSWORD = os.getenv("VK_PASSWORD", "")
VK_TOKEN = os.getenv("VK_TOKEN", "")

DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "/tmp/vk_music_downloads")
