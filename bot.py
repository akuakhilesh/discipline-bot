import logging
from datetime import datetime, timedelta, time
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = "8210179278:AAH5NuQZJMYloOAqEBMkCpqHVvsPp1IayS8"
CHAT_ID = 8561219091  # your chat id

logging.basicConfig(level=logging.INFO)

streak = 0
last_completed_date = None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⚔ Command Center Activated")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global streak, last_completed_date

    text = update.message.text.lower()

    if text.startswith("done"):
        today = datetime.now().date()
        if last_completed_date != today:
            streak += 1
            last_completed_date = today
        await update.message.reply_text(f"✅ Logged. Streak: {streak}")

    elif text.startswith("later"):
        try:
            minutes = int(text.split()[1])
        except:
            minutes = 30

        context.job_queue.run_once(send_reminder, minutes * 60)
        await update.message.reply_text(f"⏳ Rescheduled in {minutes} minutes")

    elif text.startswith("skip"):
        await update.message.reply_text("❌ Skipped. Recovery required.")

    else:
        await update.message.reply_text("Reply with DONE / LATER 30 / SKIP")


async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=CHAT_ID,
        text="⚔ Reminder: Produce output. Reply DONE / LATER 30 / SKIP"
    )


def main():
    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Access job queue properly
    job_queue = app.job_queue

    # Daily reminders
    job_queue.run_daily(send_reminder, time(hour=6, minute=0))
    job_queue.run_daily(send_reminder, time(hour=15, minute=0))
    job_queue.run_daily(send_reminder, time(hour=19, minute=0))
    job_queue.run_daily(send_reminder, time(hour=21, minute=30))

    app.run_polling()


if __name__ == "__main__":
    main()
