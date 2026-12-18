# REFLECTION.md

## What I delegated
The first version of src/, tests/ and eval/ was written by Claude in a chat session; in four logged Claude Code sessions the agent added CLI error handling, console output cleanup, evaluation timing and the manual rating tools, each with tests. I ran everything on the real API, entered my own API keys, ran the evaluation, rated 10 recipes by hand and wrote the manual-check note in README.

## Where the agent failed
The first version was never tested against a real API and failed on first contact: the default Python User-Agent was blocked by Cloudflare (error 1010), and the Gemini free tier returned 403 (details in DECISIONS.md). Session 2 (commit bc5c01e): typographic dashes appeared as squares in the Windows console, and the agent replaced them with plain characters. Session 3 (commit ac72beb): the agent double-counted LLM calls in its first version of the timing code and fixed it itself after finding it. Session 4 (commit 2a64095): the agent built the manual rating sheet, but the ratings are mine, entered by hand.

## What I would do differently
Check the real API on day one: the first version was never tested against a real provider, so the Gemini 403 error and the Cloudflare 1010 block only appeared late. Plan before code and keep agent sessions small, one task per session, which worked well in sessions 1 to 4.

## What I think of the tools
Claude Code on a Claude Pro plan (no extra cost) and Groq free tier for the LLM (Gemini free tier was unavailable, the Anthropic API needed paid credits). The agent saved time on small, well-defined changes with tests; checking its results was quick, because I ran the tests and the CLI myself after each session.

## Individual notes (for personal questions)
My part of the work: running and checking everything on the real API, the evaluation run, the manual rating and the documentation. One decision I made: when Gemini's free tier failed (403) and the Anthropic API needed paid credits, I looked for a free option and chose Groq. One problem I found by running the real CLI: the default Python User-Agent was blocked by Cloudflare (see DECISIONS.md).