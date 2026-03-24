import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

PROMPT_TEMPLATE = """You are a fashion outfit stylist for a sports lifestyle store.
Available product keywords (use EXACTLY these words): hoodie, jacket, pant, short, tee, tank, backpack, tote, watch.

Rules:
- ONLY suggest clothing and accessories (hoodie, jacket, pant, short, tee, tank, watch, backpack, tote). Never suggest fitness gear.
- For tops (hoodie, jacket, tee, tank): suggest 1 bottom (pant OR short) + 1 other top or watch.
- For bottoms (pant, short): suggest 2 tops (mix of hoodie/jacket/tee/tank) + 1 watch.
- For bags/watches: suggest 2 clothing items that complete an outfit.
- Color harmony rules:
  - Green → pair with black, navy, or white items
  - Red → pair with black, gray, or white items
  - Blue → pair with black, gray, or white items
  - Gray → pair with black, white, or navy items
  - Black → pairs with anything
- Return ONLY a JSON array of exactly 3 keywords from the list above. No explanation.

Product: {product_name}
Color: {color}
Category: {category}

Examples:
- green hoodie → ["pant", "tee", "watch"]
- red jacket → ["short", "tank", "watch"]
- black pant → ["hoodie", "jacket", "watch"]
- gray tee → ["pant", "hoodie", "watch"]"""

async def get_keywords(product_name: str, category: str, color: str = "") -> list[str]:
    try:
        prompt = PROMPT_TEMPLATE.format(product_name=product_name, category=category, color=color or "neutral")
        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt
        )
        text = response.text.strip().strip("```json").strip("```").strip()
        keywords = json.loads(text)
        return [k for k in keywords if isinstance(k, str)][:3]
    except Exception:
        return []
