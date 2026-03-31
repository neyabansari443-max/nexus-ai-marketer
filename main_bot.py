import os
import logging
import threading
import json
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, db_config
from ai_engine import generate_manual_intent_content
from intent_utils import IntentUtils

# -- Logging Configuration --
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# -- Flask Keep-Alive Server --
app = Flask(__name__)

@app.route('/')
def home():
    return "NexusLead Intent Bot is active!"

def run_flask():
    logger.info("Starting Flask Keep-Alive server...")
    app.run(host="0.0.0.0", port=10000, use_reloader=False)

# -- Job Queue Functions --
async def refined_intent_job(context: ContextTypes.DEFAULT_TYPE):
    """Periodic job to generate and send manual posting intents with 3-button layout."""
    logger.info("Running job: refined_intent_job")
    
    chat_id = TELEGRAM_CHAT_ID
    if not chat_id:
        logger.error("TELEGRAM_CHAT_ID is not set.")
        return

    # 1. Fetch History Context
    history_context = db_config.get_recent_history(limit=15)
    
    # 2. Generate Refined Content
    content = generate_manual_intent_content(history_context)
    if not content:
        logger.error("Failed to generate AI content.")
        return

    # 3. Create Intent URLs
    iu = IntentUtils()
    x_url = iu.get_x_intent(content['x_post'])
    reddit_url = iu.get_reddit_intent(content['reddit_sub'], content['reddit_title'], content['reddit_body'])

    # 4. Storage for Callback
    context.bot_data[f"pending_{chat_id}"] = content

    # 5. Build Preview Message
    message_text = (
        f"🤖 *Marketing Draft Ready to Post!*\n\n"
        f"📂 *Category:* {content['category']}\n"
        f"📍 *Subreddit:* r/{content['reddit_sub']}\n\n"
        f"🐦 *X (Twitter) Draft:*\n{content['x_post']}\n\n"
        f"🤖 *Reddit Title:*\n{content['reddit_title']}\n\n"
        f"📝 *Reddit Body preview:*\n{content['reddit_body'][:500]}..."
    )

    # 6. Three-Button Layout
    keyboard = [
        [
            InlineKeyboardButton("🚀 Post to X", url=x_url),
            InlineKeyboardButton("🤖 Post to Reddit", url=reddit_url)
        ],
        [
            InlineKeyboardButton("✅ Saved to Memory", callback_data="save_to_memory_refined")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await context.bot.send_message(
        chat_id=chat_id,
        text=message_text,
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

# -- Handlers --
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 NexusLead Refined Intent Bot is active.\n"
                                   "System: I draft, you Post.\n\n"
                                   "Commands:\n"
                                   "/postnow - Get a fresh draft immediately.\n"
                                   "Manual: Click 'Saved to Memory' after you post.")

async def post_now_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🚀 Generating a scroll-stopping hook for you... please wait.")
    await refined_intent_job(context)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "save_to_memory_refined":
        chat_id = query.message.chat_id
        content = context.bot_data.get(f"pending_{chat_id}")

        if not content:
            await query.edit_message_text(text="❌ Error: Content expired from temporary memory.")
            return

        # Save to Database
        success = db_config.save_manual_post(
            content['x_post'],
            content['reddit_title'],
            content['category']
        )

        if success:
            original_text = query.message.text
            await query.edit_message_text(
                text=f"{original_text}\n\n✅ *Status: Logged to MongoDB Memory!*",
                parse_mode="Markdown"
            )
            if f"pending_{chat_id}" in context.bot_data:
                del context.bot_data[f"pending_{chat_id}"]
        else:
            await query.message.reply_text("❌ Database error! Check logs.")

def main():
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN missing.")
        return

    # 1. Flask server Start
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()

    # 2. Application builder
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # 3. Handlers registration
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("postnow", post_now_command))
    application.add_handler(CallbackQueryHandler(button_callback))

    # 4. Scheduling
    job_queue = application.job_queue
    # 12 hours
    job_queue.run_repeating(refined_intent_job, interval=43200, first=10)
    logger.info("Scheduled `refined_intent_job` every 12 hours.")

    # 5. Polling
    logger.info("Starting Refined Intent Bot Polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
