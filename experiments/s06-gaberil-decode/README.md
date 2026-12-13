# S06: can other AIs read "Gaberil"?

Anthropic's report "Pretraining Data Can Play a Large Role in Misalignment" (9 Dec 2026, Figure 25) shows an unreleased base model switching to a made-up language it called "Gaberil". A linguist decoded most of it the next day (https://x.com/echinaceous/status/2130878499208724658).

We gave the passage to 4 models, 3 tries each, in two conditions:
- cold: the passage only;
- context: the English reasoning that came right before it, then the passage.

Scoring rules were written before the runs (PREREG.md). Results: RESULTS.md. Every raw reply: replies.jsonl.

Run: `python run.py` from this folder (needs GEMINI_API_KEY and GROQ_API_KEY in an .env file; uses ../v05-split-or-steal/llm.py).
