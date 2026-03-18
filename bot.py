import logging
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, BotCommand, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)
from tts import generate_khmer_speech
from config import BOT_TOKEN
from voice_profiles import VOICE_PROFILES, DEFAULT_VOICE, VOICE_KEYBOARD
from database import init_db, upsert_user, get_user_voice, set_user_voice, log_usage, get_stats

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ── Simple health check web server (required for Render Web Service) ──────────
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Khmer TTS Bot is running!")

    def log_message(self, format, *args):
        pass  # Suppress HTTP logs


def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    print(f"[WEB] ✅ Health server running on port {port}")
    server.serve_forever()


# ── User voice memory ──────────────────────────────────────────────────────────
def build_voice_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(label, callback_data=cb)
        for label, cb in VOICE_KEYBOARD
    ]
    return InlineKeyboardMarkup([buttons[:3], buttons[3:]])


def register_user(update: Update):
    user = update.effective_user
    upsert_user(
        user_id    = user.id,
        username   = user.username or "",
        first_name = user.first_name or "",
        last_name  = user.last_name or "",
    )


# ── /start ────────────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update)
    user = update.effective_user.first_name
    await update.message.reply_text(
        f"👋 *សួស្តី {user}! Welcome to Khmer TTS Bot!* 🇰🇭\n\n"
        "🔊 ផ្ញើអត្ថបទភាសាខ្មែររបស់អ្នក ហើយខ្ញុំបង្កើតជាសំឡេង!\n"
        "_Send Khmer text and get a voice message!_\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "📌 *Commands:*\n"
        "▪️ /start  — Welcome\n"
        "▪️ /voice  — Choose voice 🎭\n"
        "▪️ /help   — How to use\n"
        "▪️ /about  — About\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "✍️ Just type Khmer text to begin!",
        parse_mode="Markdown"
    )


# ── /voice ─────────────────────────────────────────────────────────────────────
async def voice_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update)
    user_id = update.effective_user.id
    current = VOICE_PROFILES[get_user_voice(user_id)]["label"]
    await update.message.reply_text(
        "🎭 *ជ្រើសរើសសំឡេង / Choose Voice:*\n\n"
        f"🔘 Current: *{current}*\n\n"
        "👨 *Man*   — ជ្រៅ / Deep & slow\n"
        "👩 *Woman* — ស្រាល / Soft & natural\n"
        "👦 *Boy*   — ខ្ពស់ / Fast & high\n"
        "👧 *Girl*  — រីករាយ / Bright\n"
        "😂 *Funny* — ហាហា! / HAHAHA!\n",
        parse_mode="Markdown",
        reply_markup=build_voice_keyboard()
    )


# ── /help ─────────────────────────────────────────────────────────────────────
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update)
    await update.message.reply_text(
        "📖 *របៀបប្រើ / How to Use:*\n\n"
        "1️⃣ Pick a voice → /voice\n\n"
        "2️⃣ Type Khmer text & send\n"
        "   `សួស្ដី ខ្ញុំឈ្មោះ សុខា`\n\n"
        "3️⃣ Wait a moment ⏳\n\n"
        "4️⃣ Get voice message 🔊\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🎭 Voices: 👨 Man • 👩 Woman • 👦 Boy • 👧 Girl • 😂 Funny\n\n"
        "⚠️ Max *500 characters* per message",
        parse_mode="Markdown"
    )


# ── /stats (ADMIN ONLY) ────────────────────────────────────────────────────────
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from config import ADMIN_ID
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("❌ Sorry, this command is not available.")
        return
    register_user(update)
    s = get_stats()
    top_profile = VOICE_PROFILES.get(s["top_voice"], {}).get("label", s["top_voice"])
    await update.message.reply_text(
        "📊 *Bot Statistics (Admin Only):*\n\n"
        f"👥 Total Users:  *{s['total_users']}*\n"
        f"🔊 Total Uses:   *{s['total_uses']}*\n"
        f"🏆 Top Voice:    *{top_profile}*\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "❤️ Khmer TTS Bot 🇰🇭",
        parse_mode="Markdown"
    )


# ── /about ────────────────────────────────────────────────────────────────────
async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update)
    await update.message.reply_text(
        "🤖 *Khmer TTS Bot* 🇰🇭\n\n"
        "បំប្លែងអក្សរខ្មែរទៅជាសំឡេង!\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🛠 *Tech Stack:*\n"
        "▪️ Facebook MMS Khmer TTS\n"
        "▪️ 100% local — no API needed!\n"
        "▪️ 5 voice types + pitch control\n"
        "▪️ SQLite database for all users\n"
        "▪️ Hosted on Render.com free\n\n"
        "💡 *100% Free* ✅ | ❤️ For Khmer community 🇰🇭",
        parse_mode="Markdown"
    )


# ── Voice callback ─────────────────────────────────────────────────────────────
async def voice_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query     = update.callback_query
    user_id   = query.from_user.id
    voice_key = query.data.replace("voice_", "")
    await query.answer()
    if voice_key not in VOICE_PROFILES:
        await query.edit_message_text("❌ Unknown voice.")
        return
    set_user_voice(user_id, voice_key)
    profile = VOICE_PROFILES[voice_key]
    await query.edit_message_text(
        f"✅ *Voice changed!*\n\n"
        f"🎙️ Now using: *{profile['label']}*\n"
        f"📝 {profile['description']}\n\n"
        f"_Send any Khmer text to try it!_ 🔊",
        parse_mode="Markdown"
    )
    logger.info(f"User {user_id} → voice: {voice_key}")


# ── Handle text ────────────────────────────────────────────────────────────────
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update)
    user_text = update.message.text.strip()
    user_id   = update.effective_user.id
    user_name = update.effective_user.first_name
    voice_key = get_user_voice(user_id)
    profile   = VOICE_PROFILES.get(voice_key, VOICE_PROFILES[DEFAULT_VOICE])

    logger.info(f"'{user_name}' [{voice_key}]: {user_text}")

    if not user_text:
        await update.message.reply_text("⚠️ Please send some text!")
        return

    if len(user_text) > 500:
        await update.message.reply_text(
            f"⚠️ *Too long!* ({len(user_text)} chars)\n"
            "Max *500 characters* please.\n"
            "សូមផ្ញើអត្ថបទមិនលើស ៥០០ តួអក្សរ។",
            parse_mode="Markdown"
        )
        return

    proc = await update.message.reply_text(
        f"⏳ *កំពុងបង្កើតសំឡេង...*\n"
        f"🎙️ *{profile['label']}* — _please wait..._",
        parse_mode="Markdown"
    )

    audio = generate_khmer_speech(user_text, voice_key)

    try:
        await proc.delete()
    except Exception:
        pass

    if audio is None:
        await update.message.reply_text(
            "❌ *Failed to generate speech.*\n"
            "Please try again. សូមព្យាយាមម្តងទៀត។",
            parse_mode="Markdown"
        )
        return

    await update.message.reply_voice(voice=audio)
    log_usage(user_id, voice_key, len(user_text))
    logger.info(f"✅ Voice sent to '{user_name}' [{voice_key}]")


# ── Error handler ──────────────────────────────────────────────────────────────
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Error: {context.error}", exc_info=True)


# ── Post init ─────────────────────────────────────────────────────────────────
async def post_init(app):
    await app.bot.set_my_commands([
        BotCommand("start", "👋 Welcome"),
        BotCommand("voice", "🎭 Choose voice"),
        BotCommand("help",  "📖 How to use"),
        BotCommand("about", "🤖 About"),
    ])
    print("✅ Bot commands registered.")


# ── Main ───────────────────────────────────────────────────────────────────────
import os

def main():
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN missing! Check your .env file.")
        return

    init_db()
    print("✅ BOT_TOKEN loaded.")
    print("🚀 Starting bot...\n")

    # Start health check server in background thread (needed for Render)
    thread = threading.Thread(target=run_health_server, daemon=True)
    thread.start()

    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("voice", voice_command))
    app.add_handler(CommandHandler("help",  help_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("about", about_command))
    app.add_handler(CallbackQueryHandler(voice_callback, pattern="^voice_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_error_handler(error_handler)

    print("✅ Bot is running! Open Telegram and test it.")
    print("Press Ctrl+C to stop.\n")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()