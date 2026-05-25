from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

BOT_TOKEN = "YOUR_BOT_TOKEN"

UPI_ID = "yourupi@paytm"

PDFS = {
    "anova": {
        "name": "ANOVA Notes",
        "price": 49,
        "file": "notes/anova.pdf"
    },
    "design": {
        "name": "Experimental Design Notes",
        "price": 79,
        "file": "notes/design.pdf"
    }
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []

    for key, value in PDFS.items():
        keyboard.append([
            InlineKeyboardButton(
                f"{value['name']} - ₹{value['price']}",
                callback_data=key
            )
        ])

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "📚 Welcome to Agristats Notes Store\n\nChoose your PDF:",
        reply_markup=reply_markup
    )


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = PDFS[query.data]

    payment_text = f"""
💳 Payment Details

📘 PDF: {data['name']}
💰 Price: ₹{data['price']}

🟢 Pay Using UPI:

{UPI_ID}

After payment send screenshot to admin.
"""

    keyboard = [
        [
            InlineKeyboardButton(
                "✅ I Paid",
                callback_data=f"paid_{query.data}"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.message.reply_text(
        payment_text,
        reply_markup=reply_markup
    )


async def paid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    key = query.data.replace("paid_", "")
    data = PDFS[key]

    with open(data["file"], "rb") as pdf:
        await query.message.reply_document(
            document=pdf,
            caption=f"📥 Here is your PDF:\n{data['name']}"
        )


app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button, pattern="^(anova|design)$"))
app.add_handler(CallbackQueryHandler(paid, pattern="^paid_"))

print("Bot Running...")
app.run_polling()