from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from bot.config import config
import os

def add_watermark(image_data: bytes) -> bytes:
    img = Image.open(BytesIO(image_data)).convert("RGBA")
    
    overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    try:
        font = ImageFont.truetype("arial.ttf", 50)
    except:
        font = ImageFont.load_default()
    
    text = config.WATERMARK_TEXT
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    img_width, img_height = img.size
    
    for y in range(0, img_height, text_height + 50):
        for x in range(0, img_width, text_width + 100):
            angle = 30
            rotated_text = Image.new("RGBA", (text_width, text_height), (255, 255, 255, 0))
            text_draw = ImageDraw.Draw(rotated_text)
            text_draw.text((0, 0), text, font=font, fill=(255, 255, 255, 80))
            
            rotated = rotated_text.rotate(angle, expand=True)
            overlay.paste(rotated, (x, y), rotated)
    
    watermarked = Image.alpha_composite(img, overlay)
    
    output = BytesIO()
    watermarked.convert("RGB").save(output, format="JPEG", quality=85)
    return output.getvalue()

def save_image(image_data: bytes, tg_id: int, generation_id: int) -> str:
    os.makedirs(config.IMAGES_DIR, exist_ok=True)
    filename = f"{tg_id}_{generation_id}.jpg"
    filepath = os.path.join(config.IMAGES_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(image_data)
    return filepath
