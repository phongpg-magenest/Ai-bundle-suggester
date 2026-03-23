import os
import json
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash-lite")

PROMPT_TEMPLATE = """You are a fashion and lifestyle product expert.
Given a product, suggest 2-3 types of complementary products a customer would buy together.
Return ONLY a JSON array of short English search keywords, no explanation.

Product: {product_name}
Category: {category}

Example output: ["jogger pants", "sneakers", "baseball cap"]"""

async def get_keywords(product_name: str, category: str) -> list[str]:
    try:
        prompt = PROMPT_TEMPLATE.format(product_name=product_name, category=category)
        response = await model.generate_content_async(prompt)
        text = response.text.strip().strip("```json").strip("```").strip()
        keywords = json.loads(text)
        return [k for k in keywords if isinstance(k, str)][:3]
    except Exception:
        return []
