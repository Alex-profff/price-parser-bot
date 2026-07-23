# Price Alert Bot

A Telegram bot that tracks BTC, ETH and SOL prices and alerts on price moves.

## Features
- Price monitoring every 5 minutes
- Alert on a 2%+ price move
- Commands: `/price`, `/status`

## Stack
Python · python-telegram-bot · CoinGecko API

## Run
1. Create a `.env` file with `BOT_TOKEN` and `CHAT_ID`
2. `pip install -r requirements.txt`
3. `python bot.py`
