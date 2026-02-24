import re
from aiogram import Router, F
from aiogram.types import Message, BufferedInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()

class GenerationState(StatesGroup):
    waiting_own_link = State()
    waiting_competitor_links = State()
    generating = State()

WB_LINK_PATTERN = re.compile(r'wildberries\.ru/catalog/\d+')

def extract_link(text: str) -> str | None:
    match = WB_LINK_PATTERN.search(text)
    if match:
        return "https://" + match.group()
    return None

@router.message(GenerationState.waiting_own_link)
async def process_own_link(message: Message, state: FSMContext):
    link = extract_link(message.text or "")
    
    if not link:
        await message.answer("❌ Не нашёл ссылку на Wildberries. Отправь ссылку вида: wildberries.ru/catalog/123456789")
        return
    
    await state.update_data(own_link=link)
    await state.set_state(GenerationState.waiting_competitor_links)
    
    await message.answer(
        f"✅ Ссылка на твой товар сохранена!\n\n"
        f"Теперь отправь ссылки на карточки конкурентов (от 1 до 5 ссылок).\n"
        f"Если конкурентов нет — отправь /skip"
    )

@router.message(GenerationState.waiting_competitor_links)
async def process_competitor_links(message: Message, state: FSMContext):
    if message.text == "/skip":
        await state.update_data(competitor_links="")
        await generate_image(message, state)
        return
    
    links = []
    text = message.text or ""
    for word in text.split():
        link = extract_link(word)
        if link:
            links.append(link)
    
    if not links:
        await message.answer("❌ Не нашёл ссылок на Wildberries. Отправь ссылки или /skip")
        return
    
    if len(links) > 5:
        await message.answer("❌ Максимум 5 ссылок конкурентов")
        return
    
    competitor_links = "\n".join(links)
    await state.update_data(competitor_links=competitor_links)
    await generate_image(message, state)

async def generate_image(message: Message, state: FSMContext):
    data = await state.get_data()
    own_link = data.get("own_link", "")
    competitor_links = data.get("competitor_links", "")
    
    await state.set_state(GenerationState.generating)
    await message.answer("🎨 Генерирую инфографику... (может занять 10-30 секунд)")
    
    try:
        from bot.services.ai_service import generate_infograf
        image_data = await generate_infograf(own_link, competitor_links)
        
        if not image_data:
            await message.answer("❌ Не удалось сгенерировать изображение. Попробуй ещё раз.")
            await state.clear()
            return
        
        from bot.services.image_service import add_watermark, save_image
        from bot.database.db import add_generation, get_user_attempts, decrement_attempts
        
        watermarked = add_watermark(image_data)
        
        attempts = await get_user_attempts(message.from_user.id)
        
        if attempts > 0:
            await decrement_attempts(message.from_user.id)
            generation_id = 1
            img_path = save_image(watermarked, message.from_user.id, generation_id)
            await add_generation(message.from_user.id, own_link, competitor_links, img_path)
        
        photo = BufferedInputFile(watermarked, filename="infograf.jpg")
        await message.answer_photo(photo=photo, caption="🎉 Инфографика готова!")
        
        new_attempts = await get_user_attempts(message.from_user.id)
        await message.answer(f"Осталось попыток: {new_attempts}")
        
    except Exception as e:
        print(f"Error: {e}")
        await message.answer("❌ Что-то пошло не так, попробуйте позже.")
    
    await state.clear()
