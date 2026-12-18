# Proposal: AI Recipe Assistant — What Can I Cook?

Author: Aiganym Zulpaidar, Ziiadilda Meruert (group project), Narxoz

## 1. Problem and user
Students and busy people open the fridge, see a handful of ingredients and cannot decide what to cook. Recipe sites search by dish name, not by what the user already has, and rarely state exactly what is missing. The user is a student or working adult who has 4–10 ingredients at home, 15–60 minutes and sometimes a dietary constraint (vegetarian, halal, no gluten).

## 2. AI feature and how we measure it
Pipeline (LLM does the language work, code does the checking):
1. Ingredient normalization: an LLM turns free text ("2 eggs, half an onion, rice leftovers") into a structured list (JSON schema).
2. Retrieval (RAG): stretch goal, not part of the first version (moved after planning because of the deadline).
3. Generation: the LLM selects and adapts one to three recipes under constraints (available ingredients, time, diet) and writes step-by-step instructions as structured output.
4. Deterministic validator in code: checks that every ingredient used is either available or listed as missing, recomputes the missing list, and checks time and diet tags. A failed check triggers one regeneration (agent loop with a tool call to the validator).

Evaluation (details in EVAL.md): 30 hand-written test cases; automatic metrics (ingredient adherence, missing-list correctness, time and diet compliance) and, if time allows, a 1–5 rubric for step quality scored by Aiganym Zulpaidar. Baseline: the same model with a single plain prompt and no retrieval or validator. We report the difference per metric.

## 3. Agentic tool(s)
Claude (chat session for the first version) and Claude Code for later logged sessions. Plan: Claude Pro subscription (no extra cost); model in Claude Code: Opus 5.5. Any switch is recorded in DECISIONS.md.
## 4. MVP and stretch goals
MVP (checkpoint): text input of ingredients, time and diet; one recipe returned with steps and a missing-ingredients list; validator running; CLI or simple web page.
Stretch 1: photo of the fridge to ingredient list (vision model).
Stretch 2: substitution suggestions for missing ingredients and a shopping list.

## 5. Data and APIs
- Recipe corpus: not used in the first version (retrieval is a stretch goal).
- LLM API: Groq, key in an environment variable (`.env`, not committed), free tier. Access confirmed.
- Embedding model: not used in the first version.
- No personal data of other people is collected.

## 6. Roles (approximate share: Aiganym about 70%, Meruert about 30%)
- Aiganym Zulpaidar: ingredient parsing, generation prompts, validator, tests, evaluation set and scoring, README, demo video, logs and documentation.
- Meruert Ziiadilda: joint work with Aiganym at the start, validator edge-case tests and validator fixes, own agent session log.
