"""Single entry point for LLM calls. Providers: gemini (default), openai, anthropic, openrouter, groq.

Environment variables:
    LLM_PROVIDER   gemini | openai | anthropic | openrouter | groq
    LLM_MODEL      model name (required, take a current one from the provider docs)
    GEMINI_API_KEY / OPENAI_API_KEY / ANTHROPIC_API_KEY / OPENROUTER_API_KEY / GROQ_API_KEY
Responses are cached on disk (.cache/llm) so the evaluation can be re-run without spending requests.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

try:  # optional
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

CACHE_DIR = Path(".cache/llm")


class LLMError(RuntimeError):
    pass


def _post(url: str, headers: dict, body: dict, retries: int = 3) -> dict:
    data = json.dumps(body).encode("utf-8")
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json", "User-Agent": "recipe-assistant/1.0", **headers},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:300]}"
            if e.code not in (429, 500, 502, 503, 504):
                break
        except urllib.error.URLError as e:
            last = str(e)
        time.sleep(2 * (attempt + 1))
    raise LLMError(last or "request failed")


def _gemini(prompt: str, system: str, model: str) -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise LLMError("GEMINI_API_KEY is not set")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4},
    }
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    data = _post(url, {"x-goog-api-key": key}, body)
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError) as e:
        raise LLMError(f"unexpected Gemini response: {str(data)[:300]}") from e


def _openai(prompt: str, system: str, model: str, *, key_env: str = "OPENAI_API_KEY",
            url: str = "https://api.openai.com/v1/chat/completions", json_mode: bool = True) -> str:
    key = os.environ.get(key_env)
    if not key:
        raise LLMError(f"{key_env} is not set")
    sys_text = system if json_mode else (system + " Reply with a single JSON object and nothing else.").strip()
    messages = ([{"role": "system", "content": sys_text}] if sys_text else []) + [
        {"role": "user", "content": prompt}
    ]
    body = {"model": model, "messages": messages, "temperature": 0.4}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    data = _post(url, {"Authorization": f"Bearer {key}"}, body)
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        raise LLMError(f"unexpected OpenAI response: {str(data)[:300]}") from e


def _anthropic(prompt: str, system: str, model: str) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise LLMError("ANTHROPIC_API_KEY is not set")
    body = {
        "model": model,
        "max_tokens": 2000,
        "temperature": 0.4,
        "system": (system + " Reply with a single JSON object and nothing else.").strip(),
        "messages": [{"role": "user", "content": prompt}],
    }
    data = _post(
        "https://api.anthropic.com/v1/messages",
        {"x-api-key": key, "anthropic-version": "2023-06-01"},
        body,
    )
    try:
        return "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
    except (KeyError, TypeError) as e:
        raise LLMError(f"unexpected Anthropic response: {str(data)[:300]}") from e


def _parse_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        value = json.loads(text)
    except json.JSONDecodeError as e:
        raise LLMError(f"model did not return valid JSON: {text[:200]}") from e
    if not isinstance(value, dict):
        raise LLMError("model JSON is not an object")
    return value


def complete_json(prompt: str, system: str = "", use_cache: bool = True) -> dict:
    """Send a prompt, return the parsed JSON object."""
    provider = os.environ.get("LLM_PROVIDER", "gemini").lower()
    model = os.environ.get("LLM_MODEL")
    if not model:
        raise LLMError("LLM_MODEL is not set")
    key = hashlib.sha256(json.dumps([provider, model, system, prompt]).encode()).hexdigest()
    path = CACHE_DIR / f"{key}.json"
    if use_cache and path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    if provider == "gemini":
        raw = _gemini(prompt, system, model)
    elif provider == "openai":
        raw = _openai(prompt, system, model)
    elif provider == "openrouter":
        # Free models often reject response_format, so JSON is requested in the prompt only.
        raw = _openai(prompt, system, model, key_env="OPENROUTER_API_KEY",
                      url="https://openrouter.ai/api/v1/chat/completions", json_mode=False)
    elif provider == "groq":
        raw = _openai(prompt, system, model, key_env="GROQ_API_KEY",
                      url="https://api.groq.com/openai/v1/chat/completions", json_mode=True)
    elif provider == "anthropic":
        raw = _anthropic(prompt, system, model)
    else:
        raise LLMError(f"unknown provider: {provider}")
    value = _parse_json(raw)
    if use_cache:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    return value
