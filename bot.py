import os
import threading
from flask import Flask
import telebot
from telebot import types

TOKEN = "8896394282:AAGgAALOFVCxjbm-IIYU5StueZAG_yvzEFw"
ADMIN_ID = 8777364477
KANAL_ID = -1003938431083
KARTA = "6262910222888828 (Ism Familiya)"
NARX = "40 000 so'm"

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot 24/7 ishlayapti!"

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("💳 Sotib olish", callback_data="buy")
    markup.add(btn)
    bot.send_message(
        message.chat.id, 
        f"Salom! Yopiq kanalga obuna narxi: **{NARX}**\nSotib olish uchun tugmani bosing:", 
        reply_markup=markup, 
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data == "buy")
def buy(call):
    msg = f"To'lov summasi: **{NARX}**\nKarta raqami:\n`{KARTA}`\n\nTo'lovni o'tkazib, **chek (skrinshot)** rasmini shu yerga yuboring:"
    bot.send_message(call.message.chat.id, msg, parse_mode="Markdown")

@bot.message_handler(content_types=['photo'])
def get_check(message):
    user_id = message.chat.id
    bot.send_message(user_id, "⏳ Chek qabul qilindi. Admin tasdiqlashini kuting...")
    
    markup = types.InlineKeyboardMarkup()
    yes_btn = types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"ok_{user_id}")
    no_btn = types.InlineKeyboardButton("❌ Rad etish", callback_data=f"no_{user_id}")
    markup.add(yes_btn, no_btn)
    
    bot.send_photo(
        ADMIN_ID, 
        message.photo[-1].file_id, 
        caption=f"Yangi to'lov! Mijoz ID: `{user_id}`", 
        reply_markup=markup, 
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith(("ok_", "no_")))
def admin_decision(call):
    action, user_id = call.data.split("_")
    user_id = int(user_id)
    
    if action == "ok":
        link = bot.create_chat_invite_link(KANAL_ID, member_limit=1)
        bot.edit_message_caption("✅ To'lov tasdiqlandi va bir martalik havola yuborildi!", call.message.chat.id, call.message.message_id)
        bot.send_message(
            user_id, 
            f"🎉 To'lovingiz tasdiqlandi! Yopiq kanalga kirish uchun shaxsiy havolangiz (faqat 1 marta ishlaydi):\n\n{link.invite_link}"
        )
    else:
        bot.edit_message_caption("❌ To'lov rad etildi.", call.message.chat.id, call.message.message_id)
        bot.send_message(user_id, "❌ Kechirasiz, to'lov tasdiqlanmadi. Qaytadan urinib ko'ring.")

def run_bot():
    bot.polling(none_stop=True)

if __name__ == "__main__":
    threading.Thread(target=run_bot).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
      
