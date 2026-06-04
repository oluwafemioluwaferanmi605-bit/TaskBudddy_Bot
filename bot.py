import logging
import asyncio
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 1. Enable logging to see outputs in the Render log console
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Simple in-memory storage (Resets if the bot restarts)
USER_NOTES = {}

# Keyboard layout for easy navigation
MAIN_KEYBOARD = [['/help', '/time'], ['/notes', '/clear_notes']]
REPLY_MARKUP = ReplyKeyboardMarkup(MAIN_KEYBOARD, resize_keyboard=True)

# --- Command Handlers ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sends a welcoming message when /start is issued."""
    user = update.effective_user.first_name
    welcome_text = (
        f"Hi {user}! 👋 Welcome to UtilixBot.\n\n"
        "I am a self-contained utility bot running 24/7. "
        "Type any text to see my formatting tools, or use the menu below!"
    )
    await update.message.reply_text(welcome_text, reply_markup=REPLY_MARKUP)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Displays available commands."""
    help_text = (
        "🤖 **Available Commands:**\n\n"
        "/start - Start the bot\n"
        "/help - Show this guide\n"
        "/time - Get current UTC time\n"
        "/notes - View your saved text notes\n"
        "/clear_notes - Erase your saved notes\n\n"
        "💡 **💡 Tip:** Send me any normal text message, and I will instantly analyze it for you!"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Returns the current UTC time."""
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    await update.message.reply_text(f"🕒 Current Server Time:\n`{now}`", parse_mode="Markdown")

async def view_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Shows user notes stored in RAM."""
    user_id = update.effective_user.id
    notes = USER_NOTES.get(user_id, [])
    
    if not notes:
        await update.message.reply_text("📋 Your notepad is empty. Send me text messages to save them as notes.")
    else:
        notes_str = "\n".join([f"{i+1}. {note}" for i, note in enumerate(notes)])
        await update.message.reply_text(f"📋 **Your Saved Notes:**\n\n{notes_str}", parse_mode="Markdown")

async def clear_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clears the user's notes."""
    user_id = update.effective_user.id
    USER_NOTES[user_id] = []
    await update.message.reply_text("🗑️ All your temporary notes have been cleared!")

# --- Message Handler (Text Processing) ---

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Processes incoming text and returns text analytics/transformations."""
    text = update.message.text
    user_id = update.effective_user.id
    
    # Save to temporary in-memory notes
    if user_id not in USER_NOTES:
        USER_NOTES[user_id] = []
    if len(USER_NOTES[user_id]) < 10:  # Cap at 10 items to save memory
        USER_NOTES[user_id].append(text)
    
    # Analyze text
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

# --- Main Application Runner ---

def main():
    """Start the bot using Long Polling."""
    import os
    
    # Fetch token from Render Environment Variables safely
    TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not TOKEN:
        logger.error("CRITICAL ERROR: TELEGRAM_BOT_TOKEN environment variable is missing!")
        return

    # Build the application
    application = Application.builder().token(TOKEN).build()

    # Register commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("time", time_command))
    application.add_handler(CommandHandler("notes", view_notes))
    application.add_handler(CommandHandler("clear_notes", clear_notes))

    # Register text message handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Start polling (This keeps the background worker running forever)
    logger.info("Bot is starting polling...")
    application.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
