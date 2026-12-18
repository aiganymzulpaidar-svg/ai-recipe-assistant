from src import cli, pipeline
from src.llm import LLMError


def test_cli_llm_error_prints_message_and_returns_1(monkeypatch, capsys):
    def boom(*args, **kwargs):
        raise LLMError("GEMINI_API_KEY is not set")

    monkeypatch.setattr(pipeline, "run", boom)
    code = cli.main(["eggs, rice"])
    err = capsys.readouterr().err
    assert code == 1
    assert "Error: LLM request failed: GEMINI_API_KEY is not set" in err
    assert "Traceback" not in err


def test_cli_replaces_unicode_dashes_for_windows_console(monkeypatch, capsys):
    recipe = {
        "title": "Fried\u2011rice",
        "time_minutes": 15,
        "ingredients": ["pre\u2011cooked rice", "eggs"],
        "missing_ingredients": [],
        "steps": ["Fry for 2\u20133\u202fminutes \u2014 stir.", "Жарить 2\u20113 минуты."],
    }
    result = pipeline.Result(["rice", "eggs"], recipe, [], 1)
    monkeypatch.setattr(pipeline, "run", lambda *a, **k: result)
    code = cli.main(["rice, eggs"])
    out = capsys.readouterr().out
    assert code == 0
    assert "Fried-rice" in out
    assert "pre-cooked rice" in out
    assert "1. Fry for 2-3 minutes - stir." in out
    assert "2. Жарить 2-3 минуты." in out
    assert not any(ch in out for ch in "\u2010\u2011\u2012\u2013\u2014\u2212\u00a0\u202f\u00ad")
