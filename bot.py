from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ================== CONFIG ==================
TOKEN = "8744993400:AAHG-oiAMgOpV2ixjrsD7QPzNW2TfBgD4gY"
ADMIN_ID = 8170952537  # apna telegram id

QR_IMAGE = "https://kommodo.ai/i/qF4FLWL7wK3SjLsyNmH1"

PLANS = {
    "1": {"days": "1", "price": "₹120"},
    "7": {"days": "7", "price": "₹220"},
    "15": {"days": "15", "price": "₹350"},
    "30": {"days": "30", "price": "₹700"}
}

# ================== START ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("1 Day - ₹120", callback_data="1")],
        [InlineKeyboardButton("7 Day - ₹220", callback_data="7")],
        [InlineKeyboardButton("15 Day - ₹350", callback_data="15")],
        [InlineKeyboardButton("30 Day - ₹700", callback_data="30")]
    ]

    await update.message.reply_text(
        "🔥 Welcome to Key Shop 🔥\n\nSelect Your Plan:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ================== PLAN SELECT ==================
async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    plan = PLANS[query.data]
    context.user_data["days"] = plan["days"]

    await context.bot.send_photo(
        chat_id=query.message.chat_id,
        photo=QR_IMAGE,
        caption=f"💰 Plan: {plan['days']} Days\n"
                f"Price: {plan['price']}\n\n"
                "📲 QR scan karke payment karo\n\n"
                "📸 Payment ke baad screenshot bhejo"
    )

# ================== SCREENSHOT ==================
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    days = context.user_data.get("days", "1")

    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=update.message.photo[-1].file_id,
        caption=f"💸 Payment Request\n\n"
                f"👤 User ID: {user.id}\n"
                f"📦 Plan: {days} Days\n\n"
                f"Send key:\n/send {user.id} YOUR_KEY_HERE"
    )

    await update.message.reply_text("⏳ Payment sent to admin for approval")

# ================== MANUAL SEND KEY ==================
async def send_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    try:
        user_id = int(context.args[0])
        key = " ".join(context.args[1:])

        await context.bot.send_message(
            chat_id=user_id,
            text=f"✅ Payment Approved!\n\n🔑 Your Key:\n{key}"
        )

        await update.message.reply_text("✅ Key Sent Successfully")

    except:
        await update.message.reply_text("❌ Use: /send user_id KEY")

# ================== RUN ==================
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buy))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.add_handler(CommandHandler("send", send_key))

print("🤖 Bot Running (Manual Key Mode)...")
app.run_polling()