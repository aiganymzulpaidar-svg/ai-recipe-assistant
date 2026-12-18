# AI Recipe Assistant — What Can I Cook?

Suggests recipes from the ingredients you have, your time limit and diet. Returns step-by-step instructions and the list of missing ingredients.

## How it works
Free-text ingredients -> LLM parsing to structure -> retrieval of candidate recipes -> LLM generation under constraints -> code validator (ingredients, missing list, time, diet) with one regeneration on failure. See PLAN.md.

## Setup (clean machine)
```bash
git clone <repo-url>
cd <repo>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # put your key and LLM_MODEL (a current model name from the provider docs) into .env
```

## Run
```bash
python -m src.cli "eggs, rice, onion, soy sauce" --time 20 --diet vegetarian
```

## Assumptions
Salt, pepper, water and oil are assumed to be in every kitchen and never count as missing. Diet checks use keyword lists in `src/validate.py`.

## Tests and evaluation
```bash
pytest
python eval/run_eval.py     # writes eval/results.csv
```
Results table: [to fill after the run: baseline vs pipeline, n = 30].

## Data and third-party components
[Name the recipe dataset, its license, the LLM provider, libraries.]

## Team and contributions
Aiganym: parse, validate, tests, README. Meruert: retrieve, generate, evaluation, demo video.

## Limitations
[Fill from the real evaluation.]
