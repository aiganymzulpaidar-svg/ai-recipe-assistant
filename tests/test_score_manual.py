import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "manual_rating_filled.csv"

_spec = importlib.util.spec_from_file_location("score_manual", ROOT / "eval" / "score_manual.py")
score_manual = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score_manual)


def test_average_of_filled_csv():
    ratings, unrated = score_manual.read_ratings(FIXTURE)
    assert ratings == [5, 3, 4] and unrated == ["27"]
    assert score_manual.summary(ratings, unrated) == "Average step quality: 4.00 (n=3); unrated cases: 27"


def test_rating_out_of_range(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("case_id,title,steps,rating\n1,X,1. a,7\n", encoding="utf-8")
    with pytest.raises(ValueError):
        score_manual.read_ratings(bad)
