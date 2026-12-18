import html
from aiogram import Router, types
from aiogram.filters import Command

from keyboards.main import game_invite_kb, choice_kb
from database import (
    create_game, add_player, get_game, save_round,
    update_game_state, find_game_by_player
)
from utils.helpers import format_history

router = Router()
pending_invites = {}

async def start_game_round(bot, game_id: int):
    game = await get_game(game_id)
    if not game:
        return

    if game["current_round"] > game["total_rounds"]:
        history_text = format_history(game["history"])
        try:
            await bot.send_message(game["player1"], history_text, parse_mode="HTML")
            await bot.send_message(game["player2"], history_text, parse_mode="HTML")
        except Exception as e:
            print(f"Ошибка отправки истории: {e}")
        return

    await bot.send_message(
        chat_id=game["q_player"],
        text=f"✍️ <b>Раунд {game['current_round']}/{game['total_rounds']}.</b>\n"
             f"Напиши вопрос для соперника:",
        parse_mode="HTML"
    )
    await bot.send_message(
        chat_id=game["a_player"],
        text="⏳ Подожди, пока соперник напишет вопрос..."
    )

@router.message(Command("game"))
async def game_command(message: types.Message):
    if message.reply_to_message is None:
        await message.answer("❌ Ответь на сообщение человека.")
        return

    player1 = message.from_user
    player2 = message.reply_to_message.from_user

    if player1.id == player2.id or player2.is_bot:
        return

    pending_invites[player2.id] = {
        "player1_id": player1.id,
        "player1_name": player1.first_name,
        "player2_id": player2.id,
        "player2_name": player2.first_name,
        "chat_id": message.chat.id,
    }

    safe_name = html.escape(player1.first_name)
    try:
        await message.bot.send_message(
            chat_id=player2.id,
            text=f"🎮 <b>{safe_name}</b> хочет сыграть с тобой.\n\nСогласен?",
            reply_markup=game_invite_kb(player1.id),
            parse_mode="HTML"
        )
    except Exception:
        await message.answer(
            f"❌ Не могу написать {safe_name}. Попроси его нажать /start в боте."
        )
        pending_invites.pop(player2.id, None)
        return

    await message.answer(f"✅ Приглашение отправлено {safe_name}.")

@router.callback_query(lambda c: c.data.startswith("game_accept_") or c.data.startswith("game_decline_"))
async def handle_invite_callback(callback: types.CallbackQuery):
    data = callback.data
    user_id = callback.from_user.id

    if data.startswith("game_accept_"):
        player1_id = int(data.split("_")[2])
        if user_id not in pending_invites:
            await callback.answer("❌ Приглашение устарело.", show_alert=True)
            return

        invite = pending_invites.pop(user_id)
        game_id = player1_id * 100000 + user_id
        chat_id = invite.get("chat_id")

        await add_player(player1_id, invite["player1_name"])
        await add_player(user_id, invite["player2_name"])
        await create_game(game_id, chat_id, player1_id, user_id)

        await callback.message.edit_text("✅ Игра начинается!")
        await start_game_round(callback.bot, game_id)

    elif data.startswith("game_decline_"):
        player1_id = int(data.split("_")[2])
        if user_id in pending_invites:
            pending_invites.pop(user_id)
        await callback.message.edit_text("❌ Ты отказался.")
        await callback.bot.send_message(player1_id, "😔 Игрок отказался.")

    await callback.answer()

@router.message(lambda m: m.text and not m.text.startswith("/"))
async def catch_all_text(message: types.Message):
    user_id = message.from_user.id
    game_id, game = await find_game_by_player(user_id)

    if not game_id:
        return

    if game["state"] == "waiting_question":
        if user_id != game["q_player"]:
            return

        await update_game_state(
            game_id,
            state="waiting_answers",
            current_question=message.text
        )
        await message.answer(
            "✅ <b>Вопрос сохранён!</b>\n\n"
            "✍️ Теперь напиши <b>2 или 3 варианта ответа</b> "
            "(каждый с новой строки).\n"
            "<i>Если 2 варианта — третьим напиши </i><code>none</code>.",
            parse_mode="HTML"
        )
        return

    if game["state"] == "waiting_answers":
        if user_id != game["q_player"]:
            return

        lines = [line.strip() for line in message.text.split("\n") if line.strip()]
        answers = lines[:2] if (len(lines) >= 3 and lines[2].lower() == "none") else lines[:3]

        if len(answers) < 2:
            await message.answer("❌ Нужно минимум 2 варианта! Попробуй ещё раз:")
            return

        await update_game_state(
            game_id,
            state="waiting_choice",
            current_answers=answers
        )
        game = await get_game(game_id)

        await message.answer("✅ Ответы приняты! Передаю ход второму игроку...")
        safe_question = html.escape(game["current_question"])

        await message.bot.send_message(
            chat_id=game["a_player"],
            text=f"🤔 <b>Вопрос:</b>\n«{safe_question}»\n\nВыбери вариант ответа:",
            reply_markup=choice_kb(answers),
            parse_mode="HTML"
        )
        return

@router.callback_query(lambda c: c.data.startswith("choose_"))
async def process_choice(callback: types.CallbackQuery):
    chosen_index = int(callback.data.split("_")[1])
    user_id = callback.from_user.id

    game_id, game = await find_game_by_player(user_id)

    if not game_id or game["state"] != "waiting_choice":
        await callback.answer("❌ Кнопка устарела.", show_alert=True)
        return

    if user_id != game["a_player"]:
        await callback.answer("❌ Сейчас не твой ход!", show_alert=True)
        return

    if chosen_index < 0 or chosen_index >= len(game["current_answers"]):
        await callback.answer("❌ Неверный вариант ответа.", show_alert=True)
        return

    chosen_answer = game["current_answers"][chosen_index]

    round_data = {
        "question_player": game["q_player"],
        "answer_player": game["a_player"],
        "question": game["current_question"],
        "answer": chosen_answer
    }

    await save_round(game_id, round_data)

    safe_answer = html.escape(chosen_answer)
    await callback.message.edit_text(
        f"✅ Ты выбрал: <b>{safe_answer}</b>",
        parse_mode="HTML"
    )

    await start_game_round(callback.bot, game_id)
    await callback.answer()