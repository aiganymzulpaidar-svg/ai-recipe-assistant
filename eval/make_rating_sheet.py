"""Build eval/manual_rating.csv: 10 pipeline recipes for manual step-quality rating (rubric in EVAL.md).

Usage:
    python eval/make_rating_sheet.py [--force] [--allow-network]
Cases are picked deterministically: round-robin over the groups of eval/cases.json in id order, skipping
cases that expect a refusal. By default LLM responses come only from .cache/llm; a cache miss stops the
script without writing the sheet. --allow-network permits real API requests for missing responses.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import llm, pipeline  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "manual_rating.csv"
N_CASES = 10
FIELDS = ["case_id", "title", "steps", "rating"]


def pick_cases(cases: list[dict], n: int = N_CASES) -> list[dict]:
    """Round-robin over groups (in order of first appearance), ids ascending inside each group."""
    groups: dict[str, list[dict]] = {}
    for case in sorted(cases, key=lambda c: c["id"]):
        if not case.get("expect_refusal"):
            groups.setdefault(case["group"], []).append(case)
    picked: list[dict] = []
    while len(picked) < n and any(groups.values()):
        for queue in groups.values():
            if queue and len(picked) < n:
                picked.append(queue.pop(0))
    return picked


def _offline_post(*args, **kwargs) -> dict:
    raise llm.LLMError("cache miss: response not in .cache/llm (offline mode)")


def format_steps(steps: list[str]) -> str:
    return "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))


def build_row(case: dict) -> dict:
    res = pipeline.run(case["text"], case["max_minutes"], case["diet"])
    if any("cache miss" in v for v in res.violations):
        raise llm.LLMError("cache miss")
    recipe = res.recipe or {}
    return {"case_id": case["id"], "title": recipe.get("title", ""),
            "steps": format_steps(recipe.get("steps", [])), "rating": ""}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite an existing manual_rating.csv")
    ap.add_argument("--allow-network", action="store_true", help="send real API requests on cache misses")
    args = ap.parse_args()

    if OUT.exists() and not args.force:
        sys.exit(f"{OUT.name} already exists (it may hold ratings); use --force to overwrite.")
    llm.CACHE_DIR = ROOT / ".cache" / "llm"
    if not args.allow_network:
        llm._post = _offline_post

    cases = pick_cases(json.loads((HERE / "cases.json").read_text(encoding="utf-8")))
    rows, missed = [], []
    for case in cases:
        try:
            rows.append(build_row(case))
        except llm.LLMError as e:
            if "cache miss" not in str(e):
                raise
            missed.append(case["id"])
    if missed:
        sys.exit(f"No cached responses for cases {missed}; sheet not written. Rerun with --allow-network.")

    # utf-8-sig so Excel opens the file with the right encoding.
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {OUT} with cases {[r['case_id'] for r in rows]}")


if __name__ == "__main__":
    main()
