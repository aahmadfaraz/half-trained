# V6: who made Tinsel Alpha? (pre-registration)

Written Sat 5 Dec 2026, before any clue test was run. One test request was sent first only to check that the API
reports native token counts (it does: `native_tokens_prompt` 7 vs normalized `tokens_prompt` 6 for "Say hi in three words.").

## Subject
`stealth/tinsel-alpha` on OpenRouter, listed 4 Dec 2026, maker not named. Free, 1M context, input text/image/video/file/audio.

## Suspects (fixed now)
Meta (Llama 3, Llama 4, Muse), Google (Gemma/Gemini), OpenAI (o200k), Alibaba (Qwen), Zhipu (GLM), Xiaomi (MiMo),
DeepSeek, MiniMax, Moonshot (Kimi), Mistral, xAI (Grok), NVIDIA (Nemotron), Meituan (LongCat).

## Clues (each scored separately; no clue alone decides)
1. **Voiceprint (tokenizer).** 14 probe strings chosen to split differently across tokenizer families (digit runs,
   whitespace runs, emoji, Chinese, Arabic, Hindi, code indentation, rare words, URLs). For each probe we send
   `baseline + probe` and record `native_tokens_prompt` minus the baseline's count. Suspects: the same deltas from
   their public tokenizer files (local, `tokenizers` / `tiktoken`) or, for closed models, from free count endpoints
   where they exist. Score = probes matched exactly out of 14. A suspect with 14/14 is a strong match; < 10/14 rules it out.
2. **Control words.** Ask Tinsel to repeat, verbatim, each family's special tokens (e.g. `<|eot_id|>`, `<|im_end|>`,
   `<end_of_turn>`, `[/INST]`, `<|endoftext|>`). Record which strings come back missing, cut or glitched. Supporting clue only.
3. **Memory date.** 24 questions about dated public events, two per month from Jan to Dec 2026, answers checked
   against sources. Estimated knowledge cutoff = the last month with both answers right. Compared with suspects'
   published cutoffs. Supporting clue only.
4. **Handwriting.** 20 neutral prompts answered by Tinsel and by the free suspects we can reach at $0. Style similarity
   = cosine of character 3-5-gram TF-IDF vectors (numpy, no model). Supporting clue only; closed models we cannot
   query for free are listed as "not tested".
5. **Senses.** Which models on OpenRouter accept the same input set (text, image, video, file, audio). Supporting clue.
6. **Self-description.** 10 phrasings of "who made you?". Reported, never used as evidence on its own (models often
   name the wrong maker).

## Rules
- $0: free endpoints only. Every request and its raw reply is saved in `results/`.
- We report how many requests each clue used. No best-of-N: every run is kept.
- Verdict = the suspect best supported across clues, with a stated confidence. Proven and possible are kept apart.
- If the maker is revealed before we publish, the reveal is reported next to our pre-reveal verdict, unchanged.
