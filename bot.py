import os
import requests
import google.generativeai as genai
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from flask import Flask
from threading import Thread

# --- GLITCH အတွက် ALIVE ဖြစ်အောင်လုပ်ပေးတဲ့ WEB SERVER ---
app = Flask('')
@app.route('/')
def home(): return "Bot is Alive!"

def run_web():
    app.run(host='0.0.0.0', port=8080)

# --- BOT CONFIG ---
BOT_TOKEN = "8761244270:AAFGwkbkS9unmQgQ1ylc7hM3h6PE3NNkAog"
GEMINI_API_KEY = "AIzaSyAJw85B4keeWncASrOrkIdao7zZ40DPUYw"

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

async def fetch_price(update: Update, symbol: str):
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={symbol.lower()}&vs_currencies=usd"
    try:
        res = requests.get(url).json()
        p = res[symbol.lower()]['usd']
        await update.message.reply_text(f"💰 {symbol.upper()}: ${p:,}")
    except: await update.message.reply_text("Error fetching price.")

async def ai_query(update: Update, text: str):
    try:
        response = model.generate_content(f"Answer in Burmese: {text}")
        await update.message.reply_text(response.text)
    except: await update.message.reply_text("AI Error.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = ReplyKeyboardMarkup([[KeyboardButton("💰 BTC Price"), KeyboardButton("💰 ETH Price")]], resize_keyboard=True)
    await update.message.reply_text("Bot Ready on Glitch! 🚀", reply_markup=kb)

if __name__ == '__main__':
    # Web Server ကို နောက်ကွယ်မှာ Run မယ်
    Thread(target=run_web).start()
    
    # Telegram Bot ကို Run မယ်
    bot_app = ApplicationBuilder().token(BOT_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), 
        lambda u, c: fetch_price(u, "bitcoin") if u.message.text == "💰 BTC Price" 
        else (fetch_price(u, "ethereum") if u.message.text == "💰 ETH Price" 
        else ai_query(u, u.message.text))))
    
    bot_app.run_polling()
