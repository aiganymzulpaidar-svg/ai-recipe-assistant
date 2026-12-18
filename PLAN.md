# PLAN.md — AI Recipe Assistant

Written before the code. Update only by adding dated notes at the bottom.

## Goal
CLI (stretch: simple web page) that takes available ingredients, time limit and diet, and returns a recipe with step-by-step instructions and a list of missing ingredients. The missing list is computed in code, not by the LLM.

## Architecture
1. `src/parse.py` — LLM turns free text into a structured ingredient list (JSON schema, Russian and English input).
2. `src/retrieve.py` — embedding search over `data/recipes.jsonl` returns top-k candidate recipes.
3. `src/generate.py` — LLM picks and adapts a recipe under constraints, structured output.
4. `src/validate.py` — deterministic checks: ingredients are available or declared missing, missing list = set difference, time and diet. Failure triggers one regeneration (tool-call loop).
5. `src/llm.py` — single provider wrapper (Gemini default, OpenAI optional), keys from environment.
6. `src/cli.py` — entry point.
7. `eval/` — 30 cases, baseline vs pipeline, metrics from EVAL.md.

## Stack
Python 3.11+, pytest, provider SDK (verify current docs), sentence-transformers or provider embeddings. Dataset: open recipe corpus, license checked and named in README.

## Roles (individual project)
- Aiganym Zulpaidar: all modules (parse, validate, generate, llm, cli), tests, evaluation set and scoring, README, documentation, demo video. Agent sessions logged in `agent-logs/`.

## Schedule (deadline: 23 Dec)
- 17 Dec: repo, PLAN/AGENTS, first commits, API access confirmed.
- 18 Dec: end-to-end MVP (parse -> generate -> validate), CLI works.
- 19 Dec: regeneration loop, unit tests (retrieval stays a stretch goal).
- 20 Dec: 30 eval cases, run baseline vs pipeline, results table.
- 21 Dec: README from a clean machine, DECISIONS.md, REFLECTION.md, backup video.
- 22 Dec: rehearsal, the author explains every module, tag v1.0.
- 23 Dec: submit.

## Risks
Free API limits run out: planning with the strongest model, routine edits with a cheaper one, short focused sessions, cache LLM responses in eval.
Dataset license: check before use.
Hallucinated ingredients: validator is mandatory, not optional.

## Out of scope
Payments, scraping of protected sites, personal data of others, production deployment.

## Dated notes
- 17 Dec: RAG moved to stretch goals because of the deadline. Main AI feature: LLM parsing, constrained generation, deterministic validator with one regeneration (agent loop).
- 17 Dec: first end-to-end version (validate, llm, parse, generate, pipeline, cli, eval, tests) produced in an agent session; real-API behaviour not yet verified.
- 18 Dec: first real runs on Groq succeeded; evaluation run on 30 cases (see README). Project is carried out by one author; roles above consolidated accordingly.
