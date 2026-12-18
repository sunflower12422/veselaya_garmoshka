import aiosqlite

DB_USERS = "users.db"
DB_CHATS = "chats.db"

async def init_db():
    async with aiosqlite.connect(DB_USERS) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS players (
                user_id INTEGER PRIMARY KEY,
                first_name TEXT,
                rating INTEGER DEFAULT 1000,
                games_played INTEGER DEFAULT 0
            )
        """)
        await db.commit()

    async with aiosqlite.connect(DB_CHATS) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS games (
                game_id INTEGER PRIMARY KEY,
                chat_id INTEGER, 
                player1 INTEGER,
                player2 INTEGER,
                current_round INTEGER DEFAULT 1,
                total_rounds INTEGER DEFAULT 8,
                state TEXT DEFAULT 'waiting_question',
                q_player INTEGER,
                a_player INTEGER,
                current_question TEXT DEFAULT '',
                current_answers TEXT DEFAULT '[]',
                history TEXT DEFAULT '[]'
            )
        """)
        await db.commit()

async def get_db_users():
    return await aiosqlite.connect(DB_USERS)

async def get_db_chats():
    return await aiosqlite.connect(DB_CHATS)