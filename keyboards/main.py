from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def game_invite_kb(player1_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Согласен", callback_data=f"game_accept_{player1_id}"),
                InlineKeyboardButton(text="❌ Отказаться", callback_data=f"game_decline_{player1_id}")
            ]
        ]
    )

def choice_kb(answers: list) -> InlineKeyboardMarkup:
    buttons = []
    for i, ans in enumerate(answers):
        buttons.append([InlineKeyboardButton(text=f"{i+1}. {ans}", callback_data=f"choose_{i}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)