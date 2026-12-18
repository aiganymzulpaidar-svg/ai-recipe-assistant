# Evaluation of the AI feature

## Test set
30 cases in `eval/cases.json`. Each case: ingredient list (free text), time limit, diet constraint, expected notes.
Coverage: 10 easy (5+ common ingredients), 10 hard (3 ingredients, strict time), 5 with diet constraints, 5 adversarial (non-food items, empty pantry, contradictory constraints, misspellings, Russian-language input).

## Systems compared
- Baseline: one plain prompt to the same LLM, no retrieval, no validator.
- Ours: ingredient parsing, generation, validator in code with one regeneration (no retrieval in v1.0).

## Metrics
| Metric | Type | Definition |
|---|---|---|
| Ingredient adherence | automatic | share of recipe ingredients that are available or declared missing |
| Missing-list correctness | automatic | the declared missing list equals the true set difference |
| Time compliance | automatic | total time <= user limit |
| Diet compliance | automatic | no forbidden ingredient (keyword and tag check) |
| Step quality | rubric 1–5, two raters | steps are complete, ordered, executable by a beginner |
| Hallucination rate | manual | recipes with invented or unusable steps |

Rubric anchors for step quality: 1 = unusable, 3 = cookable with guessing, 5 = a beginner can follow without questions. Report the average of two raters and their disagreement.

## Reporting
A table: metric by system (baseline vs ours), n = 30, plus 3 failure examples with the cause. State the limits: small n, the only rater is the project author, one model version, date of the run.

## Files
`eval/cases.json`, `eval/run_eval.py` (writes `eval/results.csv`), `eval/rubric_scores.csv`, results table in README.
