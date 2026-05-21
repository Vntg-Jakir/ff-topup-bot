import telebot
from telebot import types

# আপনার সঠিক তথ্য এখানে বসানো হয়েছে
BOT_TOKEN = "8264168310:AAG3iNyqsa6tjevs94CyT0FnP0PxI_ybnoc"          
ADMIN_CHAT_ID = "8304133627"  

bot = telebot.TeleBot(BOT_TOKEN)
user_orders = {}

PRICES = {
    "likes": "Free Fire - 200 Likes Daily (BDT 35)",
    "uid_25": "25 Diamond (BDT 22)", "uid_50": "50 Diamond (BDT 36)", "uid_115": "115 Diamond (BDT 79)",
    "uid_240": "240 Diamond (BDT 158)", "uid_355": "355 Diamond (BDT 237)", "uid_480": "480 Diamond (BDT 316)",
    "uid_610": "610 Diamond (BDT 400)", "uid_850": "850 Diamond (BDT 558)", "uid_1240": "1240 Diamond (BDT 800)",
    "uid_2530": "2530 Diamond (BDT 1610)", "uid_5060": "5060 Diamond (BDT 3220)", "uid_10120": "10120 Diamond (BDT 6440)",
    "w_158": "WEEKLY (BDT 158)", "m_790": "MONTHLY (BDT 790)",
    "w_316": "2X WEEKLY (BDT 316)", "w_474": "3X WEEKLY (BDT 474)", "m_1580": "2X MONTHLY (BDT 1580)",
    "wm_948": "1WEEKLY+1MONTHLY (BDT 948)", "wm_1265": "3WEEKLY+1MONTHLY (BDT 1265)",
    "wl_45": "1X Weekly Lite (BDT 45)", "wl_90": "2X Weekly Lite (BDT 90)", "wl_135": "3X Weekly Lite (BDT 135)", "wl_225": "5X Weekly Lite (BDT 225)",
    "evo_3": "3 Days Evo Access (BDT 80)", "evo_7": "7 Days Evo Access (BDT 120)", "evo_14": "14 Days Evo Access (BDT 240)", "evo_30": "30 Days Evo Access (BDT 355)",
    "lv_6": "Level Up Pass - Level 6 (BDT 43)", "lv_10": "Level Up Pass - Level 10 (BDT 75)", "lv_15": "Level Up Pass - Level 15 (BDT 75)",
    "lv_20": "Level Up Pass - Level 20 (BDT 75)", "lv_25": "Level Up Pass - Level 25 (BDT 75)", "lv_30": "Level Up Pass - Level 30 (BDT 105)", "lv_full": "Full Level Up 1270 Dia (BDT 448)",
    "in_5": "5 Diamond Indo (BDT 10)", "in_50": "50 Diamond Indo (BDT 65)", "in_70": "70 Diamond Indo (BDT 90)", "in_100": "100 Diamond Indo (BDT 130)",
    "in_140": "140 Diamond Indo (BDT 180)", "in_355": "355 Diamond Indo (BDT 445)", "in_720": "720 Diamond Indo (BDT 890)", "in_7290": "7290 Diamond Indo (BDT 8800)", "in_w": "Weekly Indo (BDT 255)"
}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🔥 ডায়মন্ড মেনু"), types.KeyboardButton("📞 কন্টাক্ট অ্যাডমিন"))
    bot.send_message(message.chat.id, f"স্বাগতম {message.from_user.first_name}!\nটপআপ করতে নিচের বোতামে ক্লিক করুন।", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "🔥 ডায়মন্ড মেনু")
def main_menu(message):
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("1️⃣ FF 200 Likes - 35 BDT", callback_data="cat_likes"),
        types.InlineKeyboardButton("2️⃣ BD Server UID Topup", callback_data="cat_bd_uid"),
        types.InlineKeyboardButton("3️⃣ Indonesia Server (UID)", callback_data="cat_indo"),
        types.InlineKeyboardButton("4️⃣ Level Up Pass / Evo", callback_data="cat_levelup")
    )
    bot.send_message(message.chat.id, "🛒 ক্যাটাগরি সিলেক্ট করুন:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('cat_'))
def handle_cat(call):
    markup = types.InlineKeyboardMarkup(row_width=2)
    if call.data == "cat_likes":
        user_orders[call.message.chat.id] = {"item": PRICES["likes"], "price": 35}
        ask_uid(call.message)
        return
    elif call.data == "cat_bd_uid":
        markup.add(
            types.InlineKeyboardButton("25 Dia - 22৳", callback_data="item_uid_25"),
            types.InlineKeyboardButton("50 Dia - 36৳", callback_data="item_uid_50"),
            types.InlineKeyboardButton("115 Dia - 79৳", callback_data="item_uid_115"),
            types.InlineKeyboardButton("Weekly - 158৳", callback_data="item_w_158"),
            types.InlineKeyboardButton("Monthly - 790৳", callback_data="item_m_790")
        )
    bot.edit_message_text("👇 প্যাকেজ বেছে নিন:", call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('item_'))
def handle_items(call):
    item_code = call.data.replace("item_", "")
    item_text = PRICES.get(item_code, "Unknown Item")
    price = int(item_text.split("BDT ")[1].replace(")", ""))
    user_orders[call.message.chat.id] = {"item": item_text, "price": price}
    ask_uid(call.message)

def ask_uid(message):
    msg = bot.send_message(message.chat.id, "🎯 আপনার FF UID কোডটি লিখুন:")
    bot.register_next_step_handler(msg, process_uid)

def process_uid(message):
    user_orders[message.chat.id]['uid'] = message.text
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("বিকাশ (bKash)", callback_data="pay_bkash"),
               types.InlineKeyboardButton("নগদ (Nagad)", callback_data="pay_nagad"))
    bot.send_message(message.chat.id, "💳 পেমেন্ট মাধ্যম সিলেক্ট করুন:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('pay_'))
def process_pay(call):
    method = "bKash" if call.data == "pay_bkash" else "Nagad"
    num = "01718079456" if method == "bKash" else "01910503920"
    user_orders[call.message.chat.id]['method'] = method
    price = user_orders[call.message.chat.id]['price']
    
    msg = bot.send_message(call.message.chat.id, f"👉 আমাদের {method} পার্সোনাল নম্বর: `{num}`\nটাকা পাঠানোর পর TxnID টি এখানে লিখুন।")
    bot.register_next_step_handler(msg, process_txnid)

def process_txnid(message):
    chat_id = message.chat.id
    order = user_orders.get(chat_id)
    if order:
        order['txnid'] = message.text
        bot.send_message(chat_id, "✅ অর্ডার সাবমিট হয়েছে! অ্যাডমিন চেক করে ডায়মন্ড পাঠিয়ে দেবে।")
        
        # আপনার কাছে মেসেজ আসা
        admin_text = f"🔔 **নতুন অর্ডার!**\nUID: `{order['uid']}`\nপ্যাকেজ: {order['item']}\nমেথড: {order['method']}\nTxnID: `{order['txnid']}`"
        bot.send_message(ADMIN_CHAT_ID, admin_text, parse_mode="Markdown")
        del user_orders[chat_id]

print("🤖 Bot is Online...")
bot.infinity_polling()

