import json

import pytest

from src import llm


def test_parse_json_strips_fences():
    assert llm._parse_json('```json\n{"a": 1}\n```') == {"a": 1}


def test_parse_json_rejects_non_object():
    with pytest.raises(llm.LLMError):
        llm._parse_json("[1, 2]")


def test_anthropic_request_shape(monkeypatch):
    captured = {}

    def fake_post(url, headers, body, retries=3):
        captured.update(url=url, headers=headers, body=body)
        return {"content": [{"type": "text", "text": json.dumps({"ok": True})}]}

    monkeypatch.setattr(llm, "_post", fake_post)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    assert llm.complete_json("hi", system="sys", use_cache=False) == {"ok": True}
    assert captured["url"].endswith("/v1/messages")
    assert captured["headers"]["x-api-key"] == "test-key"
    assert captured["body"]["model"] == "test-model"
    assert captured["body"]["messages"][0]["content"] == "hi"


def test_openrouter_request_shape(monkeypatch):
    captured = {}

    def fake_post(url, headers, body, retries=3):
        captured.update(url=url, headers=headers, body=body)
        return {"choices": [{"message": {"content": '{"ok": true}'}}]}

    monkeypatch.setattr(llm, "_post", fake_post)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    monkeypatch.setenv("LLM_MODEL", "vendor/model:free")
    assert llm.complete_json("hi", system="sys", use_cache=False) == {"ok": True}
    assert "openrouter.ai" in captured["url"]
    assert captured["headers"]["Authorization"] == "Bearer test-key"
    assert "response_format" not in captured["body"]
    assert "JSON" in captured["body"]["messages"][0]["content"]


def test_groq_request_shape(monkeypatch):
    captured = {}

    def fake_post(url, headers, body, retries=3):
        captured.update(url=url, headers=headers, body=body)
        return {"choices": [{"message": {"content": '{"ok": true}'}}]}

    monkeypatch.setattr(llm, "_post", fake_post)
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("LLM_MODEL", "some-model")
    assert llm.complete_json("hi", system="sys", use_cache=False) == {"ok": True}
    assert "api.groq.com" in captured["url"]
    assert captured["body"]["response_format"] == {"type": "json_object"}


def test_post_sends_custom_user_agent(monkeypatch):
    seen = {}

    class FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b"{}"

    def fake_urlopen(req, timeout=0):
        seen["ua"] = req.get_header("User-agent")
        return FakeResp()

    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)
    llm._post("https://example.com", {}, {})
    assert seen["ua"] == "recipe-assistant/1.0"
