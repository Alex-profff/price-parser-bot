import asyncio
import os
import requests
from telegram import Bot
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram import Update
import schedule
import time
import threading
from dotenv import load_dotenv

load_dotenv()

# Конфигурация
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = int(os.getenv("CHAT_ID"))
ALERT_THRESHOLD = 2.0  # Алерт при изменении цены на 2%

# Монеты для отслеживания
COINS = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL"
}

# Хранение последних цен
last_prices = {}


def get_prices():
    """Получить текущие цены с CoinGecko"""
    ids = ",".join(COINS.keys())
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd&include_24hr_change=true"
    try:
        response = requests.get(url, timeout=10)
        return response.json()
    except Exception as e:
        print(f"Ошибка получения цен: {e}")
        return None


async def send_alert(bot, message):
    """Отправить алерт в Telegram"""
    await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="HTML")


def check_prices(bot):
    """Проверить цены и отправить алерты при изменении"""
    data = get_prices()
    if not data:
        return

    for coin_id, symbol in COINS.items():
        if coin_id not in data:
            continue

        current_price = data[coin_id]["usd"]
        change_24h = data[coin_id].get("usd_24h_change", 0)

        if coin_id in last_prices:
            last_price = last_prices[coin_id]
            change_pct = ((current_price - last_price) / last_price) * 100

            if abs(change_pct) >= ALERT_THRESHOLD:
                direction = "📈" if change_pct > 0 else "📉"
                message = (
                    f"{direction} <b>{symbol} Price Alert!</b>\n\n"
                    f"Цена: <b>${current_price:,.2f}</b>\n"
                    f"Изменение: <b>{change_pct:+.2f}%</b>\n"
                    f"За 24ч: <b>{change_24h:+.2f}%</b>"
                )
                asyncio.run(send_alert(bot, message))
                print(f"Алерт отправлен: {symbol} {change_pct:+.2f}%")

        last_prices[coin_id] = current_price
        print(f"{symbol}: ${current_price:,.2f} | 24h: {change_24h:+.2f}%")


# Команды бота
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 <b>Price Alert Bot</b>\n\n"
        "Отслеживаю цены BTC, ETH, SOL\n"
        "Алерт при изменении цены на 2%+\n\n"
        "Команды:\n"
        "/price — текущие цены\n"
        "/status — статус бота",
        parse_mode="HTML"
    )


async def price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = get_prices()
    if not data:
        await update.message.reply_text("Ошибка получения цен, попробуй позже.")
        return

    text = "💰 <b>Текущие цены:</b>\n\n"
    for coin_id, symbol in COINS.items():
        if coin_id in data:
            p = data[coin_id]["usd"]
            ch = data[coin_id].get("usd_24h_change", 0)
            icon = "📈" if ch > 0 else "📉"
            text += f"{icon} <b>{symbol}:</b> ${p:,.2f} ({ch:+.2f}%)\n"

    await update.message.reply_text(text, parse_mode="HTML")


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ <b>Бот работает</b>\n\n"
        f"Отслеживаю: {', '.join(COINS.values())}\n"
        f"Порог алерта: {ALERT_THRESHOLD}%\n"
        f"Проверка каждые: 5 минут",
        parse_mode="HTML"
    )


def run_scheduler(bot):
    """Запуск планировщика в отдельном потоке"""
    schedule.every(5).minutes.do(check_prices, bot=bot)
    # Первая проверка сразу
    check_prices(bot)
    while True:
        schedule.run_pending()
        time.sleep(1)


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("price", price))
    app.add_handler(CommandHandler("status", status))

    # Запуск планировщика в фоне
    bot = Bot(token=BOT_TOKEN)
    scheduler_thread = threading.Thread(target=run_scheduler, args=(bot,), daemon=True)
    scheduler_thread.start()

    print("Бот запущен! Проверка цен каждые 5 минут.")
    app.run_polling()


if __name__ == "__main__":
    main()
