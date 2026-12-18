import json
import html
from .db import get_db_users, get_db_chats

async def add_player(user_id: int, first_name: str):
    safe_name = html.escape(first_name)
    async with await get_db_users() as db:
        await db.execute(
            "INSERT OR IGNORE INTO players (user_id, first_name) VALUES (?, ?)",
            (user_id, safe_name)
        )
        await db.commit()

def _row_to_dict(row):
    if not row:
        return None
    return {
        "game_id": row[0],
        "chat_id": row[1],
        "player1": row[2],
        "player2": row[3],
        "current_round": row[4],
        "total_rounds": row[5],
        "state": row[6],
        "q_player": row[7],
        "a_player": row[8],
        "current_question": row[9],
        "current_answers": json.loads(row[10]),
        "history": json.loads(row[11])
    }

async def create_game(game_id: int, chat_id: int, player1: int, player2: int):
    async with await get_db_chats() as db:
        await db.execute(
            "INSERT INTO games (game_id, chat_id, player1, player2, q_player, a_player) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (game_id, chat_id, player1, player2, player1, player2)
        )
        await db.commit()

async def get_game(game_id: int):
    async with await get_db_chats() as db:
        async with db.execute("SELECT * FROM games WHERE game_id = ?", (game_id,)) as cursor:
            return _row_to_dict(await cursor.fetchone())

async def save_round(game_id: int, round_data: dict):
    async with await get_db_chats() as db:
        async with db.execute(
            "SELECT current_round, history, q_player, a_player FROM games WHERE game_id = ?",
            (game_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                return

            curr_round, history_json, q_player, a_player = row
            history = json.loads(history_json)
            history.append(round_data)

            new_q_player, new_a_player = a_player, q_player

            await db.execute(
                "UPDATE games SET current_round = ?, history = ?, "
                "state = 'waiting_question', current_question = '', "
                "current_answers = '[]', q_player = ?, a_player = ? "
                "WHERE game_id = ?",
                (
                    curr_round + 1,
                    json.dumps(history, ensure_ascii=False),
                    new_q_player,
                    new_a_player,
                    game_id
                )
            )
            await db.commit()

async def update_game_state(game_id: int, **kwargs):
    async with await get_db_chats() as db:
        if "current_answers" in kwargs and isinstance(kwargs["current_answers"], list):
            kwargs["current_answers"] = json.dumps(kwargs["current_answers"], ensure_ascii=False)

        set_clause = ", ".join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [game_id]

        await db.execute(f"UPDATE games SET {set_clause} WHERE game_id = ?", tuple(values))
        await db.commit()

async def find_game_by_player(player_id: int):
    async with await get_db_chats() as db:
        async with db.execute(
            "SELECT * FROM games WHERE (state = 'waiting_question' OR state = 'waiting_answers') AND q_player = ?",
            (player_id,)
        ) as cursor:
            game = _row_to_dict(await cursor.fetchone())
            if game:
                return game["game_id"], game

        async with db.execute(
            "SELECT * FROM games WHERE state = 'waiting_choice' AND a_player = ?",
            (player_id,)
        ) as cursor:
            game = _row_to_dict(await cursor.fetchone())
            if game:
                return game["game_id"], game

    return None, None