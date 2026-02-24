from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from bot.handlers.links import GenerationState
from bot.database.db import get_user, create_user, get_user_attempts

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    tg_id = message.from_user.id
    username = message.from_user.username or ""
    
    await create_user(tg_id, username)
    attempts = await get_user_attempts(tg_id)
    
    await state.set_state(GenerationState.waiting_own_link)
    
    text = f"""Привет! Я бот для создания инфографики на Wildberries.

📌 Как это работает:
1. Введи ссылку на свой товар
2. Введи ссылки конкурентов (если есть)
3. Получи готовую инфографику

🎯 Тебе доступно {attempts} бесплатных попыток.

Отправь ссылку на свой товар (wildberries.ru/catalog/...)"""

    await message.answer(text)

@router.message(Command("help"))
async def cmd_help(message: Message):
    text = """📋 Команды:
/start — Начать заново
/help — Это сообщение

Просто отправь ссылку на товар Wildberries."""
    await message.answer(text)
