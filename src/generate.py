"""Recipe generation by the LLM under constraints. Output is checked later by src/validate.py."""
from __future__ import annotations

from src import llm

SCHEMA_TEXT = (
    '{"title": str, "time_minutes": int, "ingredients": [str], '
    '"missing_ingredients": [str], "steps": [str]}'
)

SYSTEM = (
    "You are a cooking assistant. Reply with JSON only, exactly in this shape: "
    + SCHEMA_TEXT
    + ". Rules: 'ingredients' lists every ingredient the recipe uses, as lowercase singular English names "
    "(use the exact names from the available list when an ingredient is available). "
    "Salt, pepper, water and oil are always available and need not be listed as missing. "
    "Any other ingredient that is not available must appear in 'missing_ingredients' (at most 3). "
    "'time_minutes' is the total time and must not exceed the limit. "
    "Respect the diet. 'steps' are short, ordered, executable by a beginner."
)


def build_prompt(available: list[str], max_minutes: int, diet: str | None, lang: str, feedback: list[str] | None) -> str:
    parts = [
        f"Available ingredients: {', '.join(available)}",
        f"Time limit: {max_minutes} minutes",
        f"Diet: {diet or 'none'}",
        f"Write the title and steps in language: {lang}. Ingredient names stay in English.",
    ]
    if feedback:
        parts.append("Your previous answer broke these rules, fix them: " + "; ".join(feedback))
    return "\n".join(parts)


def generate_recipe(
    available: list[str],
    max_minutes: int,
    diet: str | None = None,
    lang: str = "en",
    feedback: list[str] | None = None,
) -> dict:
    return llm.complete_json(build_prompt(available, max_minutes, diet, lang, feedback), system=SYSTEM)
