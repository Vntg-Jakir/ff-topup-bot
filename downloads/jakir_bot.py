import telebot
from telebot import types
import re

# ==================== CONFIGURATION ====================
# 1. Your main bot token (used by customers to order)
API_TOKEN = '8264168310:AAG3iNyqsa6tjevs94CyT0FnP0PxI_ybnoc'
bot = telebot.TeleBot(API_TOKEN)

# 2. Your notification bot token (used to send alerts to you)
NOTIFY_BOT_TOKEN = '8204365791:AAH-Ob26cI6SKILQBZ4fSxfoxGahNPPtJcg'
notify_bot = telebot.TeleBot(NOTIFY_BOT_TOKEN)

# 3. Your personal Telegram Chat ID (where you will receive alerts)
ADMIN_CHAT_ID = '8304133627' 
# =======================================================

# Payment Numbers
NAGAD_NUMBER = "01910503920"
BKASH_NUMBER = "01718079456"

# User data storage
user_data = {}

# Product Price List Database
PRICE_LIST = {
    "likes": {"200 FF LIKE (1 per day)": 35},
    "uid_bd": {
        "WEEKLY": 158, "MONTHLY": 790, "25 Diamond": 22, "50 Diamond": 36,
        "115 Diamond": 79, "240 Diamond": 158, "355 Diamond": 237, "480 Diamond": 316,
        "610 Diamond": 400, "850 Diamond": 558, "1240 Diamond": 800, "2530 Diamond": 1610,
        "5060 Diamond": 3220, "10120 Diamond": 6440
    },
    "weekly_monthly_offer": {
        "WEEKLY": 158, "2X WEEKLY": 316, "3X WEEKLY": 474, "MONTHLY": 790,
        "2X MONTHLY": 1580, "1WEEKLY+1MONTHLY": 948, "3WEEKLY+1MONTHLY": 1265
    },
    "weekly_lite": {
        "1X Weekly Lite": 45, "2X Weekly Lite": 90, "3X Weekly Lite": 135, "5X Weekly Lite": 225
    },
    "evo_access": {
        "3 Days Evo Access": 80, "7 Days Evo Access": 120, "14 Days Evo Access": 240, "30 Days Evo Access": 355
    },
    "level_up": {
        "Level Up - Lvl 6": 43, "Level Up - Lvl 10": 75, "Level Up - Lvl 15": 75,
        "Level Up - Lvl 20": 75, "Level Up - Lvl 25": 75, "Level Up - Lvl 30": 105,
        "Full Level Up (1270 Dia)": 448
    },
    "indo_server": {
        "5 Diamond (Indo)": 10, "50 Diamond (Indo)": 65, "70 Diamond (Indo)": 90,
        "100 Diamond (Indo)": 130, "140 Diamond (Indo)": 180, "355 Diamond (Indo)": 445,
        "720 Diamond (Indo)": 890, "7290 Diamond (Indo)": 8800, "Weekly (Indo)": 255
    }
}

# Dummy Player Name Checker
def get_player_name(uid):
    if uid.isdigit() and len(uid) >= 5:
        return "Jakir_Gaming_FF"
    return None

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    user_data[message.chat.id] = {}
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("🔥 Free Fire - 200 Likes", "💎 UID TOPUP (BD)", "📦 Weekly/Monthly Offer", 
               "⚡ Weekly Lite (BD)", "⭐ E-Badge/Evo Access", "📈 LEVEL UP PASS", "🇮🇩 Indonesia Server (UID)")
    bot.send_message(message.chat.id, "👋 Welcome to Jakir Top-Up Bot! Choose a category from below:", reply_markup=markup)

@bot.message_handler(func=lambda message: True)
def handle_menu(message):
    chat_id = message.chat.id
    text = message.text

    category_map = {
        "🔥 Free Fire - 200 Likes": "likes",
        "💎 UID TOPUP (BD)": "uid_bd",
        "📦 Weekly/Monthly Offer": "weekly_monthly_offer",
        "⚡ Weekly Lite (BD)": "weekly_lite",
        "⭐ E-Badge/Evo Access": "evo_access",
        "📈 LEVEL UP PASS": "level_up",
        "🇮🇩 Indonesia Server (UID)": "indo_server"
    }

    if text in category_map:
        cat = category_map[text]
        user_data[chat_id] = {'category': cat}
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        for item, price in PRICE_LIST[cat].items():
            markup.add(types.InlineKeyboardButton(text=f"{item} - {price} BDT", callback_data=f"item_{item}"))
        
        bot.send_message(chat_id, f"🛒 Available packages for **{text}**:", reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('item_'))
def handle_item_selection(call):
    chat_id = call.message.chat.id
    item_name = call.data.replace('item_', '')
    cat = user_data.get(chat_id, {}).get('category')
    
    if not cat:
        bot.send_message(chat_id, "❌ Error! Please restart the bot using /start")
        return

    price = PRICE_LIST[cat][item_name]
    user_data[chat_id]['item'] = item_name
    user_data[chat_id]['price'] = price

    msg = bot.send_message(chat_id, "🆔 Please enter your Free Fire **Player UID**:")
    bot.register_next_step_handler(msg, process_uid)

def process_uid(message):
    chat_id = message.chat.id
    uid = message.text.strip()
    
    player_name = get_player_name(uid)
    if not player_name:
        msg = bot.send_message(chat_id, "❌ Invalid UID! Please enter a valid Player UID:")
        bot.register_next_step_handler(msg, process_uid)
        return

    user_data[chat_id]['uid'] = uid
    user_data[chat_id]['player_name'] = player_name

    # Payment Method Selection
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(types.InlineKeyboardButton("bKash", callback_data="pay_bkash"),
               types.InlineKeyboardButton("Nagad", callback_data="pay_nagad"))
    
    info_text = f"👤 **Player Info Found:**\n" \
                f"🔹 Name: `{player_name}`\n" \
                f"🔹 UID: `{uid}`\n" \
                f"📦 Package: {user_data[chat_id]['item']}\n" \
                f"💰 Price: {user_data[chat_id]['price']} BDT\n\n" \
                f"💳 Select your payment method below:"
    
    bot.send_message(chat_id, info_text, reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('pay_'))
def handle_payment(call):
    chat_id = call.message.chat.id
    method = call.data.split('_')[1]
    user_data[chat_id]['method'] = method

    num = BKASH_NUMBER if method == "bkash" else NAGAD_NUMBER
    price = user_data[chat_id]['price']

    pay_instruction = f"💵 You selected **{method.upper()}**.\n\n" \
                      f"⚠️ Please **Send Money** of **{price} BDT** to:\n" \
                      f"📱 **{num}** (Personal)\n\n" \
                      f"After completing the payment, reply with your **Transaction ID (TxnID)** below:"
    
    msg = bot.send_message(chat_id, pay_instruction, parse_mode="Markdown")
    bot.register_next_step_handler(msg, process_txid)

def process_txid(message):
    chat_id = message.chat.id
    txid = message.text.strip()
    user_name = message.from_user.username if message.from_user.username else "No Username"
    
    # Validates standard alphanumeric TxID (8 to 12 characters long)
    if not re.match(r"^[A-Z0-9]{8,12}$", txid.upper()):
        msg = bot.send_message(chat_id, "❌ Invalid Transaction ID! Please enter the correct TxID:")
        bot.register_next_step_handler(msg, process_txid)
        return

    user_data[chat_id]['txid'] = txid
    
    # Send success message to customer from Bot 1
    success_text = f"✅ **Your order has been placed successfully!**\n\n" \
                   f"🆔 UID: `{user_data[chat_id]['uid']}`\n" \
                   f"👤 Name: `{user_data[chat_id]['player_name']}`\n" \
                   f"📦 Package: {user_data[chat_id]['item']}\n" \
                   f"💰 Amount: {user_data[chat_id]['price']} BDT\n" \
                   f"💳 Method: {user_data[chat_id]['method'].upper()}\n" \
                   f"🆔 TxID: `{txid}`\n\n" \
                   f"🚀 Your diamonds/likes will be added shortly. Thank you!"
    bot.send_message(chat_id, success_text, parse_mode="Markdown")

    # Send order notification to admin via Bot 2
    admin_alert_text = f"🚨 **NEW ORDER RECEIVED!** 🚨\n\n" \
                       f"👤 **Customer Telegram:** @{user_name} (ID: `{chat_id}`)\n" \
                       f"🆔 **Game UID:** `{user_data[chat_id]['uid']}`\n" \
                       f"📛 **Game Name:** `{user_data[chat_id]['player_name']}`\n" \
                       f"📦 **Ordered Item:** {user_data[chat_id]['item']}\n" \
                       f"💰 **Amount to Pay:** {user_data[chat_id]['price']} BDT\n" \
                       f"💳 **Payment Gateway:** {user_data[chat_id]['method'].upper()}\n" \
                       f"🔑 **Transaction ID:** `{txid}`\n\n" \
                       f"📌 Please verify the TxID and complete the top-up!"
    
    try:
        notify_bot.send_message(ADMIN_CHAT_ID, admin_alert_text, parse_mode="Markdown")
    except Exception as e:
        print(f"Failed to send notification to admin: {e}")

# Run the Bot
print("🤖 Jakir Top-Up Bot (with Notification System) is running...")
bot.infinity_polling()
