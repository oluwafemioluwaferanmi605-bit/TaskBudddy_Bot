import logging
import asyncio
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 1. Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

USER_NOTES = {}
MAIN_KEYBOARD = [['/help', '/time'], ['/notes', '/clear_notes']]
REPLY_MARKUP = ReplyKeyboardMarkup(MAIN_KEYBOARD, resize_keyboard=True)

# --- Command Handlers ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.first_name
    welcome_text = (
        f"Hi {user}! 👋 Welcome to UtilixBot.\n\n"
        "I am a self-contained utility bot running 24/7. "
        "Type any text to see my formatting tools, or use the menu below!"
    )
    await update.message.reply_text(welcome_text, reply_markup=REPLY_MARKUP)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🤖 **Available Commands:**\n\n"
        "/start - Start the bot\n"
        "/help - Show this guide\n"
        "/time - Get current UTC time\n"
        "/notes - View your saved text notes\n"
        "/clear_notes - Erase your saved notes\n\n"
        "💡 **Tip:** Send me any normal text message, and I will instantly analyze it for you!"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    await update.message.reply_text(f"🕒 Current Server Time:\n`{now}`", parse_mode="Markdown")

async def view_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    notes = USER_NOTES.get(user_id, [])
    
    if not notes:
        await update.message.reply_text("📋 Your notepad is empty. Send me text messages to save them as notes.")
    else:
        notes_str = "\n".join([f"{i+1}. {note}" for i, note in enumerate(notes)])
        await update.message.reply_text(f"📋 **Your Saved Notes:**\n\n{notes_str}", parse_mode="Markdown")

async def clear_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    USER_NOTES[user_id] = []
    await update.message.reply_text("🗑️ All your temporary notes have been cleared!")

# --- Message Handler ---

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id
    
    if user_id not in USER_NOTES:
        USER_NOTES[user_id] = []
    if len(USER_NOTES[user_id]) < 10:
        USER_NOTES[user_id].append(text)
    
    char_count = len(text)
    word_count = len(text.split())
    uppercase = text.upper()
    lowercase = text.lower()
    reversed_text = text[::-1]
    
    response = (
        f"📝 **Text Analyzed & Saved to Notes!**\n\n"
        f"🔢 **Stats:**\n"
        f"• Words: {word_count}\n"
        f"• Characters: {char_count}\n\n"
        f"🔀 **Transformations:**\n"
        f"• **UPPERCASE:** `{uppercase}`\n"
        f"• **lowercase:** `{lowercase}`\n"
        f"• **Reversed:** `{reversed_text}`"
    )
    await update.message.reply_text(response, parse_mode="Markdown")

# --- Asynchronous Main Loop ---

async def run_bot():
    import os
    TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not TOKEN:
        logger.error("CRITICAL ERROR: TELEGRAM_BOT_TOKEN environment variable is missing!")
        return

    # Initialize the bot application
    application = Application.builder().token(TOKEN).build()

    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("time", time_command))
    application.add_handler(CommandHandler("notes", view_notes))
    application.add_handler(CommandHandler("clear_notes", clear_notes))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Manually handle the lifecycle asynchronously to ensure Python 3.14 compatibility
    await application.initialize()
    await application.updater.start_polling(drop_pending_updates=True)
    await application.start()
    
    logger.info("Bot is successfully polling in the async loop...")
    
    # Keep running until the background worker is stopped by Render
    try:
        while True:
            await asyncio.sleep(3600)
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()

def main():
    # Use asyncio.run to properly establish a MainThread event loop
    asyncio.run(run_bot())

if __name__ == '__main__':
    main()
