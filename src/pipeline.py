"""parse -> generate -> validate, with a limited regeneration loop."""
from __future__ import annotations

from dataclasses import dataclass, field

from src import generate, parse, validate
from src.llm import LLMError


@dataclass
class Result:
    available: list[str]
    recipe: dict | None
    violations: list[str] = field(default_factory=list)
    attempts: int = 0

    @property
    def ok(self) -> bool:
        return self.recipe is not None and not self.violations


def run(text: str, max_minutes: int, diet: str | None = None, lang: str = "en", max_retries: int = 1) -> Result:
    available = parse.parse_ingredients(text)
    if not available:
        return Result(available, None, ["no food ingredients recognized"], 0)

    feedback: list[str] | None = None
    recipe, violations = None, []
    for attempt in range(1, max_retries + 2):
        try:
            recipe = generate.generate_recipe(available, max_minutes, diet, lang, feedback)
            violations = validate.validate(recipe, available, max_minutes, diet)
        except LLMError as e:
            recipe, violations = None, [f"LLM error: {e}"]
        if not violations:
            return Result(available, recipe, [], attempt)
        feedback = violations
    return Result(available, recipe, violations, max_retries + 1)
