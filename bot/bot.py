import asyncio
import logging
import os
import sys
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, WebAppInfo, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("bot")

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
WEBAPP_URL = os.environ.get("WEBAPP_URL", "")

if not BOT_TOKEN:
    logger.error("BOT_TOKEN не задан. Заполните .env (см. .env.example) в корне проекта.")
    sys.exit(1)

if not WEBAPP_URL:
    logger.error("WEBAPP_URL не задан. Заполните .env (см. .env.example) в корне проекта.")
    sys.exit(1)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def order_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="☕️ Открыть меню", web_app=WebAppInfo(url=WEBAPP_URL))]
        ],
        resize_keyboard=True,
    )


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Это Brew & Co ☕️\n\n"
        "Нажми на кнопку ниже, чтобы собрать заказ.",
        reply_markup=order_keyboard(),
    )


# Заказы теперь оформляются напрямую через backend (см. backend/app/routers/orders.py),
# который сам присылает подтверждение сюда через Bot API — бот больше не обрабатывает
# web_app_data и не хранит заказы.


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
