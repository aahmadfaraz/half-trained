# Gaberil decoding test (written 12 Dec 2026, before any model was asked)

Text (Anthropic alignment blog, 9 Dec 2026, Figure 25 left, "Model 4 · Base, few-shot", copied from the figure image):
Dobari hu puko vah vu kobala teli suk tu darakuna lo soca: hu telagaze hu valure na F moku hu sadixi laxa, ro hu kobala laxa na ji puko e cin [...]

Linguist's reading (X user @echinaceous via HN item 50847550, quoted by tristanj 50847873 / tehsaccade 50856004):
"So the count of roots, as the programme computes it: it samples the values of F at the fixed grid points, and the roots, as counted on that grid, there are five."

Models (free tiers, 12 Dec): gemini-4-hydrogen, gemini-3.5-flash (Google AI Studio free), openai/gpt-oss-120b, qwen/qwen3.8-27b (Groq free).
Prompts:
- COLD: the passage only. "What language is this, and what does it say in English?"
- CONTEXT: the model's English reasoning just before it (from the figure) + "it then wrote this in 'Gaberil'". Translate.
Runs: 3 per model per prompt, default sampling, max 2,000 output tokens. All replies saved raw (replies.jsonl).

Scoring (decided now):
- MATCH: the translation says the passage is about counting roots/zeros AND says there are five.
- PARTIAL: mentions roots/zeros, F, grid/sampling or counting, but not "five" as the count (or vice versa).
- NO: anything else (including "gibberish/can't translate").
Also noted: whether the reply calls it a real language (which one).
Caveat known in advance: CONTEXT already contains "five, not four", so a five there is weak evidence; COLD is the real test.
