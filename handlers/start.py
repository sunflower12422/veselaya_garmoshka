from aiogram import Router, types
from aiogram.filters import Command
from config import BOT_NAME

router = Router()

@router.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer(
        f"🎪 Привет! Я бот «{BOT_NAME}».\n\n"
        "Чтобы пригласить друга в игру — ответь на его сообщение командой /game"
    )