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
