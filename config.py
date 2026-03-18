import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token (from BotFather)
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Your personal Telegram user ID (only you can use /stats)
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# Hugging Face model — runs locally
MODEL_NAME = "facebook/mms-tts-khm"