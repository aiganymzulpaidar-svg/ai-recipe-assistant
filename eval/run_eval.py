"""Evaluate the baseline (one plain prompt) against the pipeline (parse, generate, validate, retry).

Usage:
    python eval/run_eval.py [--limit N] [--system baseline|pipeline|both]
Writes eval/results.csv and eval/summary.md. Metrics use the ground-truth `available` list of each case,
not the pipeline's own parsing, so parsing errors count against the pipeline.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import generate, llm, pipeline, validate  # noqa: E402

HERE = Path(__file__).resolve().parent

BASELINE_SYSTEM = (
    "You are a cooking assistant. Reply with JSON only: " + generate.SCHEMA_TEXT + ". "
    "Ingredient names are lowercase singular English words."
)


def run_baseline(case: dict) -> dict | None:
    prompt = (
        f"I have: {case['text']}. Time limit: {case['max_minutes']} minutes. "
        f"Diet: {case['diet'] or 'none'}. Suggest one recipe and list missing ingredients."
    )
    try:
        return llm.complete_json(prompt, system=BASELINE_SYSTEM)
    except llm.LLMError:
        return None


def run_pipeline(case: dict) -> tuple[dict | None, int]:
    res = pipeline.run(case["text"], case["max_minutes"], case["diet"])
    return res.recipe, res.attempts


def score(recipe: dict | None, case: dict) -> dict:
    if recipe is None or validate.check_schema(recipe):
        return {"valid_schema": False, "adherence": 0.0, "missing_correct": False, "time_ok": False, "diet_ok": False}
    s = validate.score_recipe(recipe, case["available"], case["max_minutes"], case["diet"])
    return {"valid_schema": True, **s}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--system", choices=["baseline", "pipeline", "both"], default="both")
    args = ap.parse_args()

    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))[: args.limit]
    systems = ["baseline", "pipeline"] if args.system == "both" else [args.system]
    rows = []
    for case in cases:
        for name in systems:
            attempts = ""
            if name == "baseline":
                recipe = run_baseline(case) if not case.get("expect_refusal") else None
            else:
                recipe, attempts = run_pipeline(case)
            row = {"case": case["id"], "group": case["group"], "system": name, "attempts": attempts,
                   "expect_refusal": bool(case.get("expect_refusal")), "refused": recipe is None, **score(recipe, case)}
            rows.append(row)
            print(case["id"], name, {k: row[k] for k in ("valid_schema", "adherence", "missing_correct", "time_ok", "diet_ok")})

    fields = ["case", "group", "system", "attempts", "expect_refusal", "refused", "valid_schema", "adherence",
              "missing_correct", "time_ok", "diet_ok"]
    with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    lines = ["| System | n | Valid JSON | Ingredient adherence | Missing list correct | Time ok | Diet ok |", "|---|---|---|---|---|---|---|"]
    for name in systems:
        sub = [r for r in rows if r["system"] == name and not r["expect_refusal"]]
        if not sub:
            continue
        pct = lambda key: f"{100 * sum(bool(r[key]) for r in sub) / len(sub):.0f}%"
        adh = statistics.mean(r["adherence"] for r in sub)
        lines.append(f"| {name} | {len(sub)} | {pct('valid_schema')} | {100 * adh:.0f}% | {pct('missing_correct')} | {pct('time_ok')} | {pct('diet_ok')} |")
    refusal = [r for r in rows if r["expect_refusal"]]
    for r in refusal:
        lines.append(f"\nEmpty-input case, system {r['system']}: refused = {r['refused']}")
    (HERE / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
