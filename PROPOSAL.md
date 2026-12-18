# Proposal: AI Recipe Assistant — What Can I Cook?

Group: [names, section]

## 1. Problem and user
Students and busy people open the fridge, see a handful of ingredients and cannot decide what to cook. Recipe sites search by dish name, not by what the user already has, and rarely state exactly what is missing. The user is a student or working adult who has 4–10 ingredients at home, 15–60 minutes and sometimes a dietary constraint (vegetarian, halal, no gluten).

## 2. AI feature and how we measure it
Pipeline (LLM does the language work, code does the checking):
1. Ingredient normalization: an LLM turns free text ("2 eggs, half an onion, rice leftovers") into a structured list (JSON schema).
2. Retrieval (RAG): embeddings search over an open recipe corpus returns candidate recipes.
3. Generation: the LLM selects and adapts one to three recipes under constraints (available ingredients, time, diet) and writes step-by-step instructions as structured output.
4. Deterministic validator in code: checks that every ingredient used is either available or listed as missing, recomputes the missing list, and checks time and diet tags. A failed check triggers one regeneration (agent loop with a tool call to the validator).

Evaluation (details in EVAL.md): 30 hand-written test cases; automatic metrics (ingredient adherence, missing-list correctness, time and diet compliance) and a 1–5 rubric for step quality scored by two group members. Baseline: the same model with a single plain prompt and no retrieval or validator. We report the difference per metric.

## 3. Agentic tool(s)
[Tool name(s)], [paid / free], [model used for planning vs routine edits]. Any switch is recorded in DECISIONS.md.

## 4. MVP and stretch goals
MVP (checkpoint): text input of ingredients, time and diet; one recipe returned with steps and a missing-ingredients list; validator running; CLI or simple web page.
Stretch 1: photo of the fridge to ingredient list (vision model).
Stretch 2: substitution suggestions for missing ingredients and a shopping list.

## 5. Data and APIs
- Recipe corpus: an open dataset (candidate: RecipeNLG; license and terms must be checked before use and named in the README).
- LLM API: [provider], key in environment variable, [free tier / paid]. Access: [confirmed / to confirm].
- Embedding model: [open-source sentence-transformers model, runs locally].
- No personal data of other people is collected.

## 6. Roles
- [Member 1]: [ingredient parsing, validator, tests]
- [Member 2]: [retrieval, generation prompts, evaluation set and scoring]
- [Member 3, if any]: [UI, README, demo video, logs and documentation]
Every member commits code.
