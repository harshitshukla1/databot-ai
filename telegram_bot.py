import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from src.config import config
from src.agents.graph import run_agent

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 DataBot AI Ready!\n\nPucho kuch bhi:\n- How many customers?\n- Top customer by revenue?\n- Show failed pipelines")

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤔 Thinking...")
    try:
        reply = run_agent(update.message.text)
        await update.message.reply_text(reply)
    except Exception as e:
        await update.message.reply_text(f"Error: {str(e)[:200]}")

def main():
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
    print("🤖 Bot started!")
    app.run_polling()

if __name__ == "__main__":
    main()
