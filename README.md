# AI Recipe Assistant — What Can I Cook?

Suggests recipes from the ingredients you have, your time limit and diet. Returns step-by-step instructions and the list of missing ingredients.

## How it works
Free-text ingredients -> LLM parsing to structure -> LLM generation under constraints -> code validator (ingredients, missing list, time, diet) with one regeneration on failure. Retrieval over a recipe corpus is a stretch goal and is not in v1.0 (see PLAN.md, dated note of 17 Dec).

## Setup (clean machine)
```bash
git clone <repo-url>
cd <repo>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # Windows: copy .env.example .env
# in .env set LLM_PROVIDER, LLM_MODEL and the matching API key (never commit .env)
```

## Run
```bash
python -m src.cli "eggs, rice, onion, soy sauce" --time 20 --diet vegetarian
```

## Assumptions
Salt, pepper, black pepper, water and oil (including olive, vegetable and sunflower oil) are assumed to be in every kitchen and never count as missing. Plant-based products whose names contain a dairy word (peanut butter, almond, coconut and oat milk) are not treated as dairy. Diet checks use keyword lists in `src/validate.py`.

## Tests and evaluation
```bash
python -m pytest
python eval/run_eval.py     # writes eval/results.csv and eval/summary.md
```
Results of the run on 30 cases (29 normal cases plus 1 empty-input case, which both systems refused correctly). Provider: Groq, model `openai/gpt-oss-120b`. Metrics are computed automatically against the ground-truth ingredient list:

| System | n | Valid JSON | Ingredient adherence | Missing list correct | Time ok | Diet ok |
|---|---|---|---|---|---|---|
| baseline (single prompt) | 29 | 100% | 94% | 7% | 100% | 97% |
| pipeline (validator + one retry) | 29 | 100% | 100% | 100% | 100% | 100% |

How to read it: the missing list is computed in code in the pipeline and by the model in the baseline, so the 7% vs 100% gap shows what moving that step into code gives, not that the model got smarter. The other metrics are checked by the same validator that the pipeline uses internally, so the pipeline is expected to score high on them.

## Data and third-party components
No recipe dataset is used in v1.0 (retrieval is a stretch goal). LLM provider: Groq API (model `openai/gpt-oss-120b`), called through the standard library; other providers are supported in `src/llm.py`. Libraries: pytest, pydantic, python-dotenv.

## Demo
The demo is shown live during the defense. A short silent screen recording of the same demo (about 2.5 min) is a backup: https://drive.google.com/drive/folders/1V_c5wYw-fkBL5PTA5FOgWV7fbZCKH30-?usp=drive_link
Commands:
```bash
python -m src.cli "eggs, rice, onion, soy sauce" --time 20 --diet vegetarian
python -m src.cli "eggs, rice" --time 15
python -m pytest
```

## Team and contributions
Group project (2 members). Approximate share of the work, agreed by the team: Aiganym Zulpaidar about 70%, Meruert Ziiadilda about 30%. Agent sessions are logged in `agent-logs/`.
- Aiganym Zulpaidar: parsing, generation, pipeline, LLM client, CLI, evaluation set and scoring, manual rating, README and documentation; agent sessions 1–4.
- Meruert Ziiadilda: worked together with Aiganym at the start of the project, on Aiganym's laptop (so those commits are under Aiganym's name); edge-case tests for the validator (diets, staples, plurals). Three of these tests failed and showed real validator bugs: "peanut butter" and "almond milk" were treated as dairy, and "black pepper" and "olive oil" were not counted as staples. Fixed in agent session 5 (`agent-logs/session-5-validator-fixes.md`).

## Limitations
- The evaluation measures ingredient use, missing list, time and diet. It does not measure taste or quantities. Realism of cooking steps was checked only by hand on 10 recipes (see the manual check below).
- The validator that enforces the constraints is the same one used to score them, so the pipeline's 100% is partly by construction.
- Diet checks use keyword lists and can miss unusual ingredient names. Plant-based look-alikes are matched by exact name only, so "unsweetened almond milk" is still flagged as dairy.
- 30 hand-written cases, one model version, one run.
- Retrieval over real recipes is not implemented. 
- Manual check: 10 generated recipes were rated by hand (one rater) from 1 to 5 for logical order, clarity and feasibility. Average: 4.10 (n=10). The two weakest recipes (3 out of 5) were the chicken with potatoes, where the total time looks longer than stated and the pan is not specified as oven-safe, and the fried potatoes, where the 12-minute cooking time is optimistic even for small cubes and the onion added first may burn. Recipes usually give no exact quantities.
