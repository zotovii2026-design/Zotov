import aiosqlite
from bot.config import config
import os

DB_PATH = config.DB_PATH

async def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tg_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                attempts INTEGER DEFAULT 3,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS generations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tg_id INTEGER NOT NULL,
                own_link TEXT,
                competitor_links TEXT,
                image_path TEXT,
                is_paid BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def get_user(tg_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                return dict(row)
            return None

async def create_user(tg_id: int, username: str = ""):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (tg_id, username, attempts) VALUES (?, ?, 3)",
            (tg_id, username)
        )
        await db.commit()

async def add_generation(tg_id: int, own_link: str, competitor_links: str, image_path: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO generations (tg_id, own_link, competitor_links, image_path) VALUES (?, ?, ?, ?)",
            (tg_id, own_link, competitor_links, image_path)
        )
        await db.commit()

async def get_user_attempts(tg_id: int) -> int:
    user = await get_user(tg_id)
    return user.get("attempts", 0) if user else 0

async def decrement_attempts(tg_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET attempts = attempts - 1, updated_at = CURRENT_TIMESTAMP WHERE tg_id = ?",
            (tg_id,)
        )
        await db.commit()
