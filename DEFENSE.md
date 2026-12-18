# Defense script (15 minutes)

## 0:00–5:00 Live demo (backup video 2–3 min ready on the laptop)
1. 20 s: problem in one sentence, who the user is.
2. 2 min: input "eggs, rice, onion, soy sauce, 20 minutes" -> recipe, steps, missing list.
3. 1 min: constraint case (vegetarian, 15 minutes) showing the validator catching or rejecting a bad draft.
4. 1 min: architecture slide: normalization, retrieval, generation, validator.
5. 40 s: evaluation table, baseline vs ours, one honest limitation.

## 5:00–8:30 Work with the agent (from REFLECTION.md)
Tool and plan (paid or free, why), what was delegated, two concrete agent failures and how they were caught, what we would change, verdict on the tools.

## 8:30–15:00 Questions: prepare answers
Every member:
- Open your file and explain it line by line without notes.
- Why this design decision, and what was the alternative?
- Which agent output did you reject or fix? Show the commit.

Group:
- How do you prevent invented ingredients? (validator, set difference computed in code)
- What does the evaluation show and where is it weak? (n = 30, raters are us, one model version)
- Why retrieval at all? (grounding in real recipes, fewer hallucinated steps; show metric difference)
- What happens with non-food input or an empty pantry?
- Why paid or free tools, and what did the limits cost you?
- What is in the repository that nobody on the team can explain? (answer: nothing; know every file)
