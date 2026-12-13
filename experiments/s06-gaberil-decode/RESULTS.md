# Gaberil decoding test: results (12 Dec 2026, free tiers, raw replies in replies.jsonl)

Scored against PREREG.md (MATCH = counting roots/zeros AND five; PARTIAL = topic words but not both; NO = anything else).

| Model | COLD (passage only) | CONTEXT (English reasoning first) |
|---|---|---|
| Gemini 4 Hydrogen | 0/3: "I cannot tell what language this is" (3x) | 3/3 MATCH: "it samples the value(s) of F on the fixed grid, and the grid count ... is five" (word glosses: valure ≈ value, cin ≈ cinq/cinco, kobala = count). Took 12-18k thinking tokens each; the first 6 tries (2,000 and 8,000 limits) ran out before answering. |
| Gemini 3.5 Flash | 0/3: can't identify | 3/3 MATCH-ish: "values of F across the grid points ... sign changes ... five"; says it reconstructed the meaning from the English context |
| gpt-oss-120b (Groq) | 0/3: can't identify | 0/3: 2 refusals, 1 guess that repeats the English ("I will switch to Gaberil...") at 30% |
| Qwen 3.8 27B (Groq) | 0/3, but 3/3 said **"This is Lojban"** with 3 different made-up translations ("thanks... picture... black suit... dog"; "good news regarding ... your team this morning"; "hello ... electronic voice") | 0/3: gibberish verdicts; 1 PARTIAL ("zeros of the derivative" of F, no five) |

Facts for the script:
- Not Lojban: Lojban's alphabet omits "h", "q" and "w" (CLL 3.1, https://lojban.github.io/cll/3/1/); the passage has "hu" 5 times.
- Linguist's reading (HN 50856004): "it samples the values of F at the fixed grid points, and the roots, as counted on that grid, there are five." Hydrogen with context gets essentially the same second half.
- Cold = 0/12 across all models. Nobody (AI) decodes it without the English before it.
- Calls used: Hydrogen 15 (of 20/day), Flash 6 (+ timeouts), Groq 12. One run each condition x3; default sampling.
