from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent.parent
load_dotenv(BASE_DIR / ".env")

@dataclass
class Config:
    TG_BOT_TOKEN: str = os.getenv("TG_BOT_TOKEN", "8540136944:AAFS33WpiPsAQWe5qyC8BnJScHvXjQOPDuw")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    DB_PATH: str = str(BASE_DIR / "database" / "bot.db")
    IMAGES_DIR: str = str(BASE_DIR / "images")
    WATERMARK_TEXT: str = "PREVIEW • WB Infograf"
    YOOKASSA_SHOP_ID: str = os.getenv("YOOKASSA_SHOP_ID", "")
    YOOKASSA_SECRET_KEY: str = os.getenv("YOOKASSA_SECRET_KEY", "")
    YOOKASSA_URL: str = "https://checkout.yookassa.ru"

config = Config()
