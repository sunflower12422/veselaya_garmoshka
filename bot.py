import asyncio
import logging
from aiogram import Bot, Dispatcher

from config import BOT_TOKEN, BOT_NAME
from handlers import router
from database import init_db

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher()
dp.include_router(router)

async def main():
    await init_db()
    print(f"✅ Бот «{BOT_NAME}» запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())