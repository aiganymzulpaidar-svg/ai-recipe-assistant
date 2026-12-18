"""Command line entry point: python -m src.cli "eggs, rice, onion" --time 20 --diet vegetarian"""
from __future__ import annotations

import argparse
import sys

from src import pipeline
from src.llm import LLMError
from src.validate import DIET_FORBIDDEN

# Typographic characters that LLMs emit but default Windows console fonts
# (cmd: Consolas, Lucida Console, raster) lack, so they render as boxes.
_CONSOLE_SAFE = str.maketrans({
    "\u2010": "-",  # hyphen
    "\u2011": "-",  # non-breaking hyphen
    "\u2012": "-",  # figure dash
    "\u2013": "-",  # en dash
    "\u2014": "-",  # em dash
    "\u2212": "-",  # minus sign
    "\u00a0": " ",  # no-break space
    "\u202f": " ",  # narrow no-break space
    "\u00ad": None,  # soft hyphen
})


def console_safe(text: str) -> str:
    """Replace dashes and spaces that Windows console fonts cannot display."""
    return text.translate(_CONSOLE_SAFE)


def _out(text: str) -> None:
    print(console_safe(text))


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
        print(console_safe(f"Error: LLM request failed: {e}"), file=sys.stderr)
        return 1
    if res.recipe is None:
        _out("No recipe: " + "; ".join(res.violations))
        return 1
    r = res.recipe
    _out(f"{r['title']}  ({r['time_minutes']} min)")
    _out("Ingredients: " + ", ".join(r["ingredients"]))
    _out("Missing: " + (", ".join(r["missing_ingredients"]) or "nothing"))
    for i, step in enumerate(r["steps"], 1):
        _out(f"{i}. {step}")
    if res.violations:
        _out("\nWarning, the recipe did not pass all checks: " + "; ".join(res.violations))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
