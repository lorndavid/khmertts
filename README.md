# 🇰🇭 Khmer TTS Telegram Bot — V2 (Local Model)

Converts Khmer text to speech using Facebook MMS — runs **100% locally**, no API needed!

## 📁 File Structure
```
khmer-tts-bot/
├── bot.py            # Main bot
├── tts.py            # Local TTS — runs Facebook MMS model
├── config.py         # Settings (only BOT_TOKEN needed)
├── requirements.txt  # Python packages
├── .env              # Your bot token (never share!)
└── .env.example      # Template for .env
```

## ⚙️ Setup

### Step 1 — Create .env file
Copy `.env.example` to `.env`:
```
BOT_TOKEN=your_telegram_bot_token_here
```
No HuggingFace token needed!

### Step 2 — Install packages
```bash
pip install -r requirements.txt
```
> First time takes a few minutes (installing PyTorch + Transformers)

### Step 3 — Run
```bash
python bot.py
```
> First run downloads the Khmer model (~500MB). Cached forever after that.

## ✅ Expected Output
```
[TTS] 🔄 Loading Khmer TTS model...
[TTS] ✅ Model loaded successfully!
✅ BOT_TOKEN loaded.
✅ Bot is running! Open Telegram and send a message.
```

## 🛠 Stack
- Facebook MMS (`facebook/mms-tts-khm`) — runs locally
- Hugging Face Transformers
- python-telegram-bot v21
- PyTorch + SciPy

## 📌 Commands
- `/start` — Welcome
- `/help`  — How to use  
- `/about` — About the bot