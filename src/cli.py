"""Command line entry point: python -m src.cli "eggs, rice, onion" --time 20 --diet vegetarian"""
from __future__ import annotations

import argparse
import sys

from src import pipeline
from src.llm import LLMError
from src.validate import DIET_FORBIDDEN


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="AI Recipe Assistant")
    p.add_argument("ingredients", help="free text list of what you have")
    p.add_argument("--time", type=int, default=30, help="time limit in minutes")
    p.add_argument("--diet", choices=sorted(DIET_FORBIDDEN), default=None)
    p.add_argument("--lang", default="en", help="language of title and steps")
    args = p.parse_args(argv)

    try:
        res = pipeline.run(args.ingredients, args.time, args.diet, args.lang)
    except LLMError as e:
        print(f"Error: LLM request failed: {e}", file=sys.stderr)
        return 1
    if res.recipe is None:
        print("No recipe: " + "; ".join(res.violations))
        return 1
    r = res.recipe
    print(f"{r['title']}  ({r['time_minutes']} min)")
    print("Ingredients:", ", ".join(r["ingredients"]))
    print("Missing:", ", ".join(r["missing_ingredients"]) or "nothing")
    for i, step in enumerate(r["steps"], 1):
        print(f"{i}. {step}")
    if res.violations:
        print("\nWarning, the recipe did not pass all checks: " + "; ".join(res.violations))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
