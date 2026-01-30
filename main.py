import os
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ConversationHandler, ContextTypes, filters
)

CODE, SUM, PERCENT, FIX = range(4)

def fmt(x: float) -> str:
    return f"{x:,.2f}".replace(",", " ")

def parse_num(s: str) -> float:
    return float(s.strip().replace(" ", "").replace(",", "."))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Введи код заявки:")
    return CODE

async def get_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["code"] = (update.message.text or "").strip()
    await update.message.reply_text("Введи суму (число):")
    return SUM

async def get_sum(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data["sum"] = parse_num(update.message.text or "")
    except:
        await update.message.reply_text("Не зрозумів суму. Приклад: 8020")
        return SUM
    await update.message.reply_text("Введи процент (0 якщо без %):")
    return PERCENT

async def get_percent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data["percent"] = parse_num(update.message.text or "")
    except:
        await update.message.reply_text("Не зрозумів процент. Приклад: 0.5 або 0")
        return PERCENT
    await update.message.reply_text("Введи фікс (0 якщо нема):")
    return FIX

async def get_fix(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data["fix"] = parse_num(update.message.text or "")
    except:
        await update.message.reply_text("Не зрозумів фікс. Приклад: 10 або 0")
        return FIX

    code = context.user_data["code"]
    s = float(context.user_data["sum"])
    p = float(context.user_data["percent"])
    f = float(context.user_data["fix"])

    fee = s * p / 100.0 + f
    credited = s - fee

    reply = (
        "ПРИЙНЯТО\n"
        f"Унікальний код: {code}\n\n"
        f"Сума до внесення: {fmt(s)} USD\n"
        f"Сума нарахування: {fmt(credited)} USD\n"
        f"Комісія: {fmt(fee)} USD ({p}% + {fmt(f)} USD)\n\n"
        "Каса: Dnipro"
    )
    await update.message.reply_text(reply)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Скасовано. /start щоб почати знову.")
    return ConversationHandler.END

def main():
    token = 7698309829:AAEY6rSH1l3v6SXAhYyBwyOXEXi2Un7EvYU
    if not token:
        raise RuntimeError("BOT_TOKEN is not set")

    app = Application.builder().token(token).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_code)],
            SUM: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_sum)],
            PERCENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_percent)],
            FIX: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_fix)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv)
    app.run_polling()

if __name__ == "__main__":
    main()
