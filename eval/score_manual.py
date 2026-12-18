"""Print the average manual step-quality rating from a filled eval/manual_rating.csv.

Usage:
    python eval/score_manual.py [path]
Ratings must be integers 1-5 (rubric in EVAL.md). Blank ratings are reported and left out of the mean.
"""
from __future__ import annotations

import csv
import statistics
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "manual_rating.csv"


def read_ratings(path: Path) -> tuple[list[int], list[str]]:
    """Return (ratings, ids of unrated cases). Raises ValueError on a rating outside 1-5."""
    ratings, unrated = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            value = (row.get("rating") or "").strip()
            if not value:
                unrated.append(row["case_id"])
                continue
            if value not in {"1", "2", "3", "4", "5"}:
                raise ValueError(f"case {row['case_id']}: rating must be an integer 1-5, got {value!r}")
            ratings.append(int(value))
    return ratings, unrated


def summary(ratings: list[int], unrated: list[str]) -> str:
    if not ratings:
        return "No ratings filled in."
    text = f"Average step quality: {statistics.mean(ratings):.2f} (n={len(ratings)})"
    if unrated:
        text += f"; unrated cases: {', '.join(unrated)}"
    return text


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    try:
        ratings, unrated = read_ratings(path)
    except ValueError as e:
        sys.exit(str(e))
    print(summary(ratings, unrated))


if __name__ == "__main__":
    main()
