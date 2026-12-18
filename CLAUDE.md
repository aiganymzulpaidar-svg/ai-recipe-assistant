# AGENTS.md — instructions for the coding agent

## Project
AI Recipe Assistant (see PLAN.md). Python 3.11+. Read PLAN.md before any change.

## Rules
- Work on one module or task per session. State the plan first, then edit.
- Never hardcode API keys. Read from environment variables (`GEMINI_API_KEY`, `OPENAI_API_KEY`); `.env` is git-ignored, `.env.example` lists names only.
- Before using any SDK function, check the installed version and its docs; do not invent API calls.
- The missing-ingredients list and all constraint checks live in `src/validate.py` as plain Python. Do not ask the LLM to compute them.
- LLM outputs use a JSON schema; validate with pydantic or jsonschema and handle parse failures.
- Every module gets pytest tests in `tests/`. Run `pytest` before declaring a task done. Do not edit or delete a failing test to make it pass; report it.
- Keep functions small and typed. No dead code, no unused dependencies.
- Dependencies go in `requirements.txt` with versions.
- Commit small, with clear messages. Do not commit data dumps, `.env`, or caches.
- If a task is ambiguous or touches PLAN.md scope, ask before proceeding.

## Evaluation
Do not tune prompts on the 30 eval cases without recording it in DECISIONS.md. Eval runs write to `eval/results.csv`.

## Logging
Export each significant session to `agent-logs/` (date, tool, goal, outcome).
