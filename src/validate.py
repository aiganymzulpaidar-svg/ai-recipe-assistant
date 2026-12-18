"""Deterministic checks of a generated recipe. No LLM is used here.

A recipe is a dict:
    {"title": str, "time_minutes": int, "ingredients": [str],
     "missing_ingredients": [str], "steps": [str]}
"""
from __future__ import annotations

import re

# Assumed to be in every kitchen. Documented in README.
STAPLES = {
    "salt", "pepper", "black pepper", "water",
    "oil", "olive oil", "vegetable oil", "sunflower oil",
}

# Plant-based products whose names contain a dairy word; never diet violations.
PLANT_BASED = {"peanut butter", "almond milk", "coconut milk", "oat milk"}

DIET_FORBIDDEN: dict[str, list[str]] = {
    "vegetarian": [
        "meat", "chicken", "beef", "pork", "lamb", "mutton", "horse meat", "fish",
        "salmon", "tuna", "shrimp", "bacon", "ham", "sausage", "turkey", "duck",
    ],
    "vegan": [
        "meat", "chicken", "beef", "pork", "lamb", "mutton", "horse meat", "fish",
        "salmon", "tuna", "shrimp", "bacon", "ham", "sausage", "turkey", "duck",
        "egg", "milk", "cheese", "butter", "cream", "sour cream", "yogurt", "kefir",
        "honey", "mayonnaise", "cottage cheese", "parmesan",
    ],
    "gluten-free": [
        "wheat", "flour", "bread", "pasta", "noodle", "semolina", "couscous",
        "barley", "soy sauce", "bulgur", "breadcrumb",
    ],
    "halal": ["pork", "bacon", "ham", "lard", "wine", "beer", "alcohol", "vodka", "rum", "gelatin"],
    "lactose-free": [
        "milk", "cheese", "butter", "cream", "sour cream", "yogurt", "kefir",
        "cottage cheese", "parmesan", "mayonnaise",
    ],
}


def normalize(name: str) -> str:
    """Lowercase, trim, light singularization (eggs -> egg, tomatoes -> tomato)."""
    n = re.sub(r"\s+", " ", str(name).strip().lower())
    if n.endswith("ies") and len(n) > 4:
        return n[:-3] + "y"
    if n.endswith("oes") and len(n) > 4:
        return n[:-2]
    if n.endswith("s") and not n.endswith(("ss", "us")) and len(n) > 3:
        return n[:-1]
    return n


def _set(names) -> set[str]:
    return {normalize(n) for n in names if str(n).strip()}


def forbidden_for_diet(ingredient: str, diet: str | None) -> bool:
    if not diet or diet not in DIET_FORBIDDEN:
        return False
    n = normalize(ingredient)
    if n in PLANT_BASED:
        return False
    return any(re.search(rf"\b{re.escape(kw)}s?\b", n) for kw in DIET_FORBIDDEN[diet])


def check_schema(recipe) -> list[str]:
    if not isinstance(recipe, dict):
        return ["recipe is not an object"]
    problems = []
    if not isinstance(recipe.get("title"), str) or not recipe["title"].strip():
        problems.append("title missing")
    if not isinstance(recipe.get("time_minutes"), (int, float)) or isinstance(recipe.get("time_minutes"), bool):
        problems.append("time_minutes must be a number")
    for key in ("ingredients", "missing_ingredients", "steps"):
        val = recipe.get(key)
        if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
            problems.append(f"{key} must be a list of strings")
    if isinstance(recipe.get("steps"), list) and not recipe["steps"]:
        problems.append("steps are empty")
    if isinstance(recipe.get("ingredients"), list) and not recipe["ingredients"]:
        problems.append("ingredients are empty")
    return problems


def true_missing(recipe: dict, available: list[str]) -> set[str]:
    return _set(recipe["ingredients"]) - _set(available) - STAPLES


def score_recipe(recipe: dict, available: list[str], max_minutes: int, diet: str | None) -> dict:
    """Metrics used by validation and by the evaluation script."""
    required = _set(recipe["ingredients"])
    declared = _set(recipe["missing_ingredients"])
    allowed = _set(available) | STAPLES | declared
    adherence = (len(required & allowed) / len(required)) if required else 0.0
    return {
        "adherence": adherence,
        "missing_correct": declared == true_missing(recipe, available),
        "time_ok": float(recipe["time_minutes"]) <= max_minutes,
        "diet_ok": not any(forbidden_for_diet(i, diet) for i in recipe["ingredients"]),
    }


def validate(recipe, available: list[str], max_minutes: int, diet: str | None = None) -> list[str]:
    """Return a list of violations; empty list means the recipe passes."""
    problems = check_schema(recipe)
    if problems:
        return problems
    out = []
    avail = _set(available)
    required = _set(recipe["ingredients"])
    declared = _set(recipe["missing_ingredients"])

    undeclared = required - avail - STAPLES - declared
    if undeclared:
        out.append(f"ingredients not available and not declared missing: {sorted(undeclared)}")
    wrongly_declared = declared - (required - avail - STAPLES)
    if wrongly_declared:
        out.append(f"declared missing but available or not used: {sorted(wrongly_declared)}")
    if float(recipe["time_minutes"]) > max_minutes:
        out.append(f"time {recipe['time_minutes']} min exceeds limit {max_minutes} min")
    bad = [i for i in recipe["ingredients"] if forbidden_for_diet(i, diet)]
    if bad:
        out.append(f"ingredients not allowed for diet '{diet}': {bad}")
    return out
