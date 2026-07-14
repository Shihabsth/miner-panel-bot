import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# লগিং কনফিগারেশন
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ⚠️ আপনার টেলিগ্রাম বট টোকেন এবং অ্যাডমিন আইডি
TOKEN = '8807088976:AAF7hjSsPY3YWwETYArQ4fOR-7uwZJOx3O4'
ADMIN_ID = 5016558486

# ডিফল্ট লাইভ রেট (প্রতি ১০০০ কয়েনের দাম টাকায়)
COIN_RATES = {
    "niva": 2.7,
    "topfollow": 2.5,
    "topfollower": 3.6,
    "ns": 8.3
}

user_data = {}

def main_menu():
    keyboard = [
        [KeyboardButton("🔥 SELL NOW 🔥"), KeyboardButton("📊 Live Rates")],
        [KeyboardButton("👤 My Account"), KeyboardButton("📞 Support")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 স্বাগতম Miner Panel X বটের অফিশিয়াল এক্সচেঞ্জ সিস্টেমে!\n\n"
        "এখানে আপনি আপনার Niva, Top Follow, NS Coin এর প্রোমো কোড বিক্রি করে ইনস্ট্যান্ট বিকাশ/নগদে টাকা নিতে পারবেন।",
        reply_markup=main_menu()
    )

async def change_rate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("❌ আপনি এই বটের অ্যাডমিন নন।")
        return
        
    try:
        coin_name = context.args[0].lower()
        new_price = float(context.args[1])
        
        if coin_name in COIN_RATES:
            COIN_RATES[coin_name] = new_price
            await update.message.reply_text(f"✅ সফলভাবে **{coin_name.upper()}** এর রেট পরিবর্তন করে **{new_price} ৳** করা হয়েছে!", parse_mode="Markdown")
        else:
            await update.message.reply_text("❌ ভুল কয়েনের নাম! সঠিক নামগুলো: `niva`, `topfollow`, `topfollower`, `ns`", parse_mode="Markdown")
    except (IndexError, ValueError):
        await update.message.reply_text("⚠️ সঠিক নিয়ম: `/rate [কয়েনের নাম] [নতুন দাম]`\n\nউদাহরণ: `/rate topfollow 3.5`", parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id
    
    if text == "📊 Live Rates":
        rate_text = (
            "📈 **Live Market Rates (Per 1,000 Coins):**\n\n"
            f"🔹 NIVA COIN: {COIN_RATES['niva']} ৳\n"
            f"🔸 TOP FOLLOW: {COIN_RATES['topfollow']} ৳\n"
            f"🔻 TOPFOLLOWER: {COIN_RATES['topfollower']} ৳\n"
            f"🔸 NS COIN: {COIN_RATES['ns']} ৳\n\n"
            "⚡ Updates Real-time"
        )
        await update.message.reply_text(rate_text, parse_mode="Markdown")
        
    elif text == "🔥 SELL NOW 🔥":
        keyboard = [
            [InlineKeyboardButton("🔹 NIVA COIN", callback_data='sell_niva')],
            [InlineKeyboardButton("🔸 TOP FOLLOW", callback_data='sell_topfollow')],
            [InlineKeyboardButton("🔻 TOPFOLLOWER", callback_data='sell_topfollower')],
            [InlineKeyboardButton("🔸 NS COIN", callback_data='sell_ns')]
        ]
        await update.message.reply_text("🎯 কোন কয়েনটি বিক্রি করতে চান? নিচে সিলেক্ট করুন:", reply_markup=InlineKeyboardMarkup(keyboard))
        
    elif text == "👤 My Account":
        await update.message.reply_text(f"👤 **আপনার অ্যাকাউন্ট:**\n\n🆔 ইউজার আইডি: `{user_id}`\n✅ স্ট্যাটাস: একটিভ\n⚡ পেমেন্ট মোড: বিকাশ/নগদ রিভিউ পেমেন্ট", parse_mode="Markdown")
        
    elif text == "📞 Support":
        await update.message.reply_text("📞 যেকোনো পেমেন্ট বা কোড সংক্রান্ত সমস্যার জন্য অ্যাডমিনকে নক দিন।")
        
    elif user_id in user_data and user_data[user_id].get('state') == 'WAITING_FOR_COINS':
        try:
            amount = int(text)
            coin_type = user_data[user_id]['coin_type']
            rate = COIN_RATES[coin_type]
            total_pay = (amount / 1000) * rate
            
            user_data[user_id]['amount'] = amount
            user_data[user_id]['payable'] = total_pay
            user_data[user_id]['state'] = 'WAITING_FOR_CODE'
            
            await update.message.reply_text(
                f"💰 **হিসাব:**\nকয়েন: {amount}\nপেমেন্ট পাবেন: {total_pay:.2f} ৳\n\n"
                "👉 এবার আপনার কয়েনের **Gift Code / Promo Code** টি এখানে লিখে মেসেজ পাঠান:"
            )
        except ValueError:
            await update.message.reply_text("❌ অনুগ্রহ করে শুধু সংখ্যায় কয়েনের পরিমাণটি লিখুন (যেমন: 50000)")

    elif user_id in user_data and user_data[user_id].get('state') == 'WAITING_FOR_CODE':
        user_data[user_id]['code'] = text
        user_data[user_id]['state'] = 'WAITING_FOR_METHOD'
        
        keyboard = [
            [InlineKeyboardButton("বিকাশ (Bkash)", callback_data='method_Bkash')],
            [InlineKeyboardButton("নগদ (Nagad)", callback_data='method_Nagad')]
        ]
        await update.message.reply_text("📱 কোন মাধ্যমে পেমেন্ট নিতে চান সিলেক্ট করুন:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif user_id in user_data and user_data[user_id].get('state') == 'WAITING_FOR_NUMBER':
        number = text
        coin_info = user_data[user_id]
        
        await update.message.reply_text("⏳ আপনার রিকোয়েস্টটি প্রসেসিংয়ে আছে... অ্যাডমিন কোডটি চেক করছেন।")
        
        admin_msg = (
            "🔔 **নতুন সেল রিকোয়েস্ট এসেছে!**\n\n"
            f"👤 ইউজার আইডি: `{user_id}`\n"
            f"🪙 কয়েন টাইপ: {coin_info['coin_type'].upper()}\n"
            f"📊 পরিমাণ: {coin_info['amount']}\n"
            f"🔑 প্রোমো কোড: `{coin_info['code']}`\n"
            f"💰 পেমেন্ট অ্যামাউন্ট: {coin_info['payable']:.2f} ৳\n"
            f"📱 পেমেন্ট মেথড: {coin_info['method']} ({number})"
        )
        
        keyboard = [
            [InlineKeyboardButton("✅ Approve (Payment Complete)", callback_data=f"adm_app_{user_id}_{coin_info['amount']}_{coin_info['payable']:.2f}")],
            [InlineKeyboardButton("❌ Reject (Expired Code)", callback_data=f"adm_rej_{user_id}_expired")],
            [InlineKeyboardButton("❌ Reject (Wrong Code)", callback_data=f"adm_rej_{user_id}_wrong")]
        ]
        
        await context.bot.send_message(chat_id=ADMIN_ID, text=admin_msg, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
        user_data[user_id] = {}

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    user_id = query.from_user.id
    
    await query.answer()
    
    if data.startswith('sell_'):
        coin_type = data.replace('sell_', '')
        user_data[user_id] = {'coin_type': coin_type, 'state': 'WAITING_FOR_COINS'}
        await query.edit_message_text(f"🪙 আপনি {coin_type.upper()} সিলেক্ট করেছেন।\n\n👉 আপনি কত কয়েন বিক্রি করতে চান তা সংখ্যায় লিখুন:")

    elif data.startswith('method_'):
        method = data.replace('method_', '')
        user_data[user_id]['method'] = method
        user_data[user_id]['state'] = 'WAITING_FOR_NUMBER'
        await query.edit_message_text(f"💳 আপনি {method} সিলেক্ট করেছেন।\n\n👉 আপনার {method} পার্সোনাল নাম্বারটি টাইপ করে পাঠান:")

    elif data.startswith('adm_app_'):
        _, _, target_user_id, coins, amount = data.split('_')
        success_text = (
            "🎉 **Payment Complete** ✅\n\n"
            "আপনার Sell Request টি সফলভাবে সম্পন্ন হয়েছে এবং পেমেন্ট পাঠিয়ে দেওয়া হয়েছে। ধন্যবাদ!\n\n"
            f"🪙 **COIN:** {coins} topfollows\n"
            f"💰 **CashAmount:** {amount}৳"
        )
        try:
            await context.bot.send_message(chat_id=int(target_user_id), text=success_text)
            await query.edit_message_text("✅ রিকোয়েস্ট অ্যাপ্রুভড এবং ইউজারকে কনফার্মেশন পাঠানো হয়েছে।")
        except:
            await query.edit_message_text("❌ ইউজারের চ্যাট ব্লক থাকায় মেসেজ পাঠানো যায়নি।")
            
    elif data.startswith('adm_rej_'):
        _, _, target_user_id, reason = data.split('_')
        reason_text = "Code has expired" if reason == "expired" else "Wrong Code"
        
        reject_text = (
            "❌ **Request Rejected!**\n\n"
            "আপনার Sell Request টি বাতিল করা হয়েছে।\n\n"
            f"📝 **কারণ:** {reason_text}"
        )
        try:
            await context.bot.send_message(chat_id=int(target_user_id), text=reject_text)
            await query.edit_message_text(f"❌ রিকোয়েস্ট রিজেক্টেড (কারণ: {reason_text})।")
        except:
            await query.edit_message_text("❌ ইউজারের কাছে মেসেজ পাঠানো যায়নি।")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('rate', change_rate))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(callback_handler))
    
    print('Miner Panel X Bot is Running Successfully...')
    app.run_polling()

if __name__ == '__main__':
    main()
