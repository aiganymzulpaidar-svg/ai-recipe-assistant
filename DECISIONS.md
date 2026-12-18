# DECISIONS.md

Rule: write only real events. Instructors ask about specifics, and the agent experience is questioned personally.

## Decision log
| Date | Decision | Options considered | Why | Who |
|---|---|---|---|---|
| 18 Dec | LLM provider: Groq (`openai/gpt-oss-120b`) | Gemini, Anthropic API (paid credits), OpenRouter free models (about 50 requests per day), Groq | Gemini returned HTTP 403 (free tier not available for the project); Anthropic needs paid credits; OpenRouter free limit too small for the evaluation (about 150 calls); Groq free tier worked | Aiganym |
| 18 Dec | Agentic tool for logged sessions: Claude Code | Claude Code, OpenCode | Already on a Claude Pro plan, so no extra cost; works directly in the repo, runs tests, and exports a session log with /export | Aiganym |
| 17 Dec | Retrieval over a recipe corpus moved to stretch goals | Retrieval in v1.0, plain constrained generation | Deadline; the validator gives the grounding that matters most (ingredients, time, diet) | Aiganym |
| 17 Dec | Validator in code instead of asking the LLM to self-check | LLM self-check, code validator | The missing list is a set difference, which code computes exactly; in the evaluation the baseline (model writes the list itself) had a correct missing list in only 7% of cases | Aiganym |

## Where the agent was wrong and how I noticed (need 2–3 real cases)
1. What the agent did: the HTTP client sent requests with the default Python User-Agent. How I noticed: the first real call to Groq returned `HTTP 403 error code 1010` (Cloudflare block). Fix: custom User-Agent in `src/llm.py` and a test for it.
2. What the agent did: tests worked only with `python -m pytest`; plain `pytest` failed with `No module named 'src'`. How I noticed: running the tests on my own machine. Fix: added `pytest.ini` with `pythonpath = .`.
3. What the agent did: the first version was written without a verified real API call; the provider and model had never been tested. How I noticed: Gemini returned HTTP 403 on the first run. Fix: added several providers in `src/llm.py` and switched to Groq.
