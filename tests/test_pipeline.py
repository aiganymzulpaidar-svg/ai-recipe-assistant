from src import llm, pipeline

GOOD = {
    "title": "Egg rice",
    "time_minutes": 15,
    "ingredients": ["egg", "rice", "onion"],
    "missing_ingredients": ["onion"],
    "steps": ["Boil rice", "Fry egg", "Mix"],
}
BAD = {**GOOD, "missing_ingredients": []}  # onion not declared


def fake_llm(responses):
    """Return a replacement for llm.complete_json that serves queued responses."""
    queue = list(responses)
    calls = []

    def fake(prompt, system="", use_cache=True):
        calls.append(prompt)
        return queue.pop(0)

    fake.calls = calls
    return fake


def test_pipeline_success_first_try(monkeypatch):
    f = fake_llm([{"ingredients": ["eggs", "rice"]}, GOOD])
    monkeypatch.setattr(llm, "complete_json", f)
    res = pipeline.run("eggs, rice", 20)
    assert res.ok and res.attempts == 1 and res.available == ["egg", "rice"]


def test_pipeline_regenerates_once_with_feedback(monkeypatch):
    f = fake_llm([{"ingredients": ["eggs", "rice"]}, BAD, GOOD])
    monkeypatch.setattr(llm, "complete_json", f)
    res = pipeline.run("eggs, rice", 20)
    assert res.ok and res.attempts == 2
    assert "previous answer broke these rules" in f.calls[-1]


def test_pipeline_reports_violations_after_retry(monkeypatch):
    f = fake_llm([{"ingredients": ["eggs", "rice"]}, BAD, BAD])
    monkeypatch.setattr(llm, "complete_json", f)
    res = pipeline.run("eggs, rice", 20)
    assert not res.ok and res.attempts == 2 and res.violations


def test_pipeline_no_ingredients(monkeypatch):
    monkeypatch.setattr(llm, "complete_json", fake_llm([{"ingredients": []}]))
    res = pipeline.run("laundry detergent", 20)
    assert res.recipe is None and res.violations


def test_pipeline_empty_text_makes_no_llm_call(monkeypatch):
    f = fake_llm([])
    monkeypatch.setattr(llm, "complete_json", f)
    assert pipeline.run("  ", 20).recipe is None and f.calls == []


def test_llm_error_becomes_violation(monkeypatch):
    def boom(prompt, system="", use_cache=True):
        if "User message" in prompt:
            return {"ingredients": ["egg"]}
        raise llm.LLMError("rate limit")

    monkeypatch.setattr(llm, "complete_json", boom)
    res = pipeline.run("egg", 20)
    assert res.recipe is None and any("LLM error" in v for v in res.violations)
