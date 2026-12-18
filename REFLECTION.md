# REFLECTION.md

Sections below are written by Aiganym Zulpaidar. Meruert Ziiadilda's notes are at the end.

## What I delegated
The first version of src/, tests/ and eval/ was written by Claude in a chat session; in four logged Claude Code sessions the agent added CLI error handling, console output cleanup, evaluation timing and the manual rating tools, each with tests. I ran everything on the real API, entered my own API keys, ran the evaluation, rated 10 recipes by hand and wrote the manual-check note in README.

## Where the agent failed
The first version was never tested against a real API and failed on first contact: the default Python User-Agent was blocked by Cloudflare (error 1010), and the Gemini free tier returned 403 (details in DECISIONS.md). Session 2 (commit bc5c01e): typographic dashes appeared as squares in the Windows console, and the agent replaced them with plain characters. Session 3 (commit ac72beb): the agent double-counted LLM calls in its first version of the timing code and fixed it itself after finding it. Session 4 (commit 2a64095): the agent built the manual rating sheet, but the ratings are mine, entered by hand.

## What I would do differently
Check the real API on day one: the first version was never tested against a real provider, so the Gemini 403 error and the Cloudflare 1010 block only appeared late. Plan before code and keep agent sessions small, one task per session, which worked well in sessions 1 to 4.

## What I think of the tools
Claude Code on a Claude Pro plan (no extra cost) and Groq free tier for the LLM (Gemini free tier was unavailable, the Anthropic API needed paid credits). The agent saved time on small, well-defined changes with tests; checking its results was quick, because I ran the tests and the CLI myself after each session.

## Individual notes: Aiganym Zulpaidar
My part of the work: running and checking everything on the real API, the evaluation run, the manual rating and the documentation. One decision I made: when Gemini's free tier failed (403) and the Anthropic API needed paid credits, I looked for a free option and chose Groq. One problem I found by running the real CLI: the default Python User-Agent was blocked by Cloudflare (see DECISIONS.md).

## Individual notes: Meruert Ziiadilda
My part (about 30% of the work): at the start I worked together with Aiganym on her laptop, because I did not have my own that day, so those commits are under her name. Later I wrote edge-case tests for `src/validate.py` (halal and capital letters, eggplant is not egg, plurals, salt and water as staples) and three tests that failed: peanut butter and almond milk were treated as dairy, black pepper and olive oil were not staples. I gave the failing tests to Claude Code (session 5) with the rule not to change the tests; it fixed `src/validate.py` in about 20 seconds and all 35 tests passed. I ran the tests myself before committing. The agent also made a mistake: it said the README does not mention staples, but it does.
Working with an agentic coding tool was new for both of us, so at first it was not clear how to give it tasks and how to check what it did, but after some time we got used to it. In my session I gave the agent failing tests and a clear rule not to change them, and it fixed the bugs quickly. The hardest part at the beginning was finding a free API key that really worked and did not cost money; we had to try several providers before one worked. Next time we would start earlier, so that we have time to add more features.
