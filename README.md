# Price Alert Bot

Telegram бот для отслеживания цен BTC, ETH, SOL с алертами при изменении цены.

## Функции
- Мониторинг цен каждые 5 минут
- Алерт при изменении цены на 2%+
- Команды: /price, /status

## Стек
Python, python-telegram-bot, CoinGecko API

## Запуск
1. Создай .env файл с BOT_TOKEN и CHAT_ID
2. pip install -r requirements.txt
3. python bot.py
