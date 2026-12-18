"""Turn free text (Russian or English, with typos and quantities) into a list of ingredient names."""
from __future__ import annotations

from src import llm
from src.validate import normalize

SYSTEM = (
    "You extract food ingredients from a user's message. Reply with JSON only: "
    '{"ingredients": ["name", ...]}. Rules: English names, lowercase, singular, no quantities, '
    "fix spelling mistakes, translate from Russian or other languages, keep only edible food items "
    "(ignore household items and non-food), no duplicates."
)


def parse_ingredients(text: str) -> list[str]:
    if not text or not text.strip():
        return []
    data = llm.complete_json(f"User message: {text}", system=SYSTEM)
    items = data.get("ingredients", [])
    if not isinstance(items, list):
        return []
    seen, out = set(), []
    for item in items:
        if not isinstance(item, str):
            continue
        n = normalize(item)
        if n and n not in seen:
            seen.add(n)
            out.append(n)
    return out
