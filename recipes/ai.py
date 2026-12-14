"""Gemini арқылы рецепт жасау және өзгерту."""
import json
import os
import time

from google import genai
from google.genai import types

MODELS = ["gemini-3.8-flash", "gemini-3.1-flash-lite"]

SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "minutes": {"type": "integer"},
        "ingredients": {"type": "array", "items": {"type": "string"}},
        "steps": {"type": "array", "items": {"type": "string"}},
        "tip": {"type": "string"},
    },
    "required": ["title", "minutes", "ingredients", "steps", "tip"],
}

SYSTEM = (
    "Сен SmartChef — қысқа әрі нақты рецепт жазатын аспазсың. "
    "Тек берілген өнімдерді және қарапайым қоймадағы заттарды (тұз, су, май) қолдан. "
    "Жауапты орыс тілінде, 4–7 қысқа қадаммен бер. Қадамдарға нөмір қоспа."
)


class AIError(Exception):
    pass


def _ask(prompt: str) -> dict:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise AIError("GEMINI_API_KEY .env файлында жоқ")
    client = genai.Client(api_key=key, http_options={"timeout": 25000})
    cfg = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        response_mime_type="application/json",
        response_schema=SCHEMA,
        temperature=0.8,
    )
    last = None
    for model in MODELS:
        for attempt in range(3):
            try:
                r = client.models.generate_content(model=model, contents=prompt, config=cfg)
                data = json.loads(r.text)
                data["ingredients"] = [str(x).strip() for x in data["ingredients"]]
                data["steps"] = [str(x).strip() for x in data["steps"]]
                return data
            except Exception as exc:  # 503/404/квота
                last = exc
                if "503" in str(exc) or "429" in str(exc):
                    time.sleep(2 * (attempt + 1))
                    continue
                break  # басқа қате — келесі модельге өту
    raise AIError("Gemini қазір бос емес (Google жағында жүктеме жоғары). Бір минуттан кейін қайталап көріңіз.")


def make_recipe(products: list[str]) -> dict:
    return _ask("Өнімдер: " + ", ".join(products) + ". Осыдан бір рецепт құр.")


def modify_recipe(recipe: dict, wish: str) -> dict:
    return _ask(
        "Мына рецептті өзгерт, құрылымын сақта.\n"
        f"Рецепт: {json.dumps(recipe, ensure_ascii=False)}\n"
        f"Өтініш: {wish}"
    )
