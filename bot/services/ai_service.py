import requests
import time
from bot.config import config

MODEL = "gemini-2.5-flash-image"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

last_request_time = 0
MIN_REQUEST_INTERVAL = 5

SYSTEM_PROMPT = """Ты — эксперт по оптимизации карточек товаров на Wildberries с фокусом на максимизацию CTR (кликабельность).

ЗАДАЧА: Создай продающее главное изображение для карточки товара, которое будет привлекать больше кликов, чем у конкурентов.

АНАЛИЗ:
- Твой товар: {own_link}
- Конкуренты: {competitor_links}

Требования к изображению:
1. Выдели главное УТП (уникальное торговое предложение) товара
2. Сделай акцент на том, что выгодно отличает товар от конкурентов
3. Используй яркие, цепляющие элементы
4. Добавь элемент срочности или выгоды
5. Главное изображение должно быть читабельным и привлекательным
6. Стиль: современный, минималистичный, продающий
7. Язык: русский

Создай изображение, которое заставит пользователя кликнуть именно на этот товар!"""

async def generate_infograf(own_link: str, competitor_links: str) -> bytes | None:
    global last_request_time
    
    prompt = SYSTEM_PROMPT.format(
        own_link=own_link,
        competitor_links=competitor_links
    )

    try:
        elapsed = time.time() - last_request_time
        if elapsed < MIN_REQUEST_INTERVAL:
            wait_time = MIN_REQUEST_INTERVAL - elapsed
            print(f"Waiting {wait_time:.1f}s before request...")
            time.sleep(wait_time)
        
        last_request_time = time.time()
        print(f"Generating image for: {own_link}")
        
        headers = {"Content-Type": "application/json"}
        data = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }
        
        response = requests.post(
            f"{API_URL}?key={config.GEMINI_API_KEY}",
            headers=headers,
            json=data,
            timeout=60
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if "candidates" in result:
                for candidate in result["candidates"]:
                    for part in candidate.get("content", {}).get("parts", []):
                        if "inlineData" in part:
                            import base64
                            image_data = base64.b64decode(part["inlineData"]["data"])
                            print(f"Got image: {len(image_data)} bytes")
                            return image_data
        
        print(f"Response: {response.text[:500]}")
        return None
    except Exception as e:
        print(f"Gemini API error: {e}")
        return None
