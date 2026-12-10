# V6 lab notes (dated, in order; results are in results/)

## Sat 5 Dec 2026
- Clue 1 (voiceprint), 16 requests: `results/clue1_tinsel.json`. Tinsel's deltas matched none of 13 suspect tokenizers
  (best 3/14: Qwen4 compat; 2/14: Llama 3, Gemma 4, Nemotron 3.5): `results/clue1_suspects.json`.
- Digit staircase (9 requests): `results/clue1_digit_staircase.json`. Native counts are NOT monotonic
  ("Reply OK.\n1" = 1 native token, below the 4 of "Reply OK." alone; 12345678 = 4, 123456 = 6). No cached tokens
  reported. Conclusion: the stealth endpoint's `native_tokens_prompt` is not a usable tokenizer reading. Clue 1 is void
  (reported as such, not dropped).
- Side finding: every Tinsel generation record reports `native_finish_reason: "max_output_tokens"` when cut by
  max_tokens. To compare with the stop-reason wording of other providers (new clue 7, added after the prereg, labelled so).
- Clue 7 (stop-reason wording), 5 requests (2 rate-limited): `results/clue7_finish_reasons.json`. Nvidia, Baidu, Liquid
  report `length`; Tinsel reports `max_output_tokens` (Responses-API wording). Narrows, does not name: to check which
  providers on OpenRouter report that wording (OpenAI, xAI, others), from public records only ($0).
- Requests used today on clue tests: 16 + 9 + 3 (finish-reason models answered) = 28 (+1 setup request).
- Clue 5 (senses), from the public model list: input set {text, image, video, file, audio} is shared by Google's
  Gemini models (2.5 Flash Lite to Gemini 4 Neon/Hydrogen/Carbon/Argon) and Meta's Muse Wonder / Muse Spark Open /
  Muse Ember. Xiaomi MiMo, Qwen3.8 Omni, Nemotron Omni, Perceptron lack "file". -> Google or Meta (supporting clue).
- Clues 2, 3, 6 (13 requests): `results/clue236_tinsel.json`.
  - Control words: all 20 special-token strings repeated exactly (finish "stop"). No glitch -> no signal (the
    endpoint likely escapes special tokens). Reported as uninformative.
  - Self-description: 10/10 replies say it is "presented as Tinsel Alpha" and that it "cannot verify" its maker
    (English, French, Spanish). Looks like an instruction to hide the maker. One fact given: "My knowledge cutoff date
    is 2026-02-28."
  - Memory date (retry with max_tokens 32000; the first try spent 6000 tokens on hidden reasoning and returned
    nothing): knew 4/4 Jan-Feb 2026 models with the right maker and month; "never heard of it" for 20/20 from March
    2026 on. Behavioural cutoff = end of February 2026, matching its claim. Released 4 Dec 2026: a ~9-month gap.
- Requests used today: about 46 of the free daily limit. Next: same memory test on suspects we can reach at $0
  (Gemini 4 via Google's free API; free Gemma / Nemotron on OpenRouter), handwriting clue.
- Suspect memory, Google free API (`results/clue3_suspects_gemini.json`): Gemini 4 Hydrogen's cutoff claim = "March 2026";
  its 24-model memory test returned HTTP 503 (retry tomorrow; Google counts 503s against the free 20/day).
- Gemini 4 Hydrogen memory test (retry, Google free API): knew 6/6 Jan-Mar 2026 models (GPT-5.4 and Nemotron 3 Super
  in March, which Tinsel said it had never heard of); never heard of anything from April on. Matches Google's model
  card (cutoff March 2026, deepmind.google/models/model-cards/gemini-4-hydrogen). Gemini 4 Carbon and Argon cards: March
  2026 too. Tinsel's behavioural cutoff (end of February) is one month earlier -> weakens "a Gemini 4 model".
- Meta: no published cutoff for Muse Ember (Box model card: "Not disclosed by Meta"). Muse Glimmer 30B (distilled from
  Muse Spark), Meta's HF card: cutoff 4 Jan 2026. Same era as Tinsel; not a match test.
- Open: Muse Ember can only be measured through a paid endpoint (OpenRouter, $0.10/M) -> needs the user's decision
  ($0 rule). Alternative: the free meta.ai chat, by hand.
- Decision (5 Dec, evening): Muse Ember memory test **not run**. The paid endpoint breaks the $0 rule; the free meta.ai
  chat doesn't say which Muse model answers and can search the web, so a match would prove nothing. Listed as "not tested".

## Sun 6 Dec 2026
- Tinsel still unrevealed. OpenRouter now describes it as "a small model for high-volume coding and tool-use tasks".
- Clue 4, handwriting (`clue4_handwriting.py`, `clue4_score.py`, `results/clue4_raw.jsonl`, `results/clue4_scores.json`):
  same 20 neutral prompts, no system prompt. Replies: Tinsel 20, gpt-oss-120b 20, gpt-oss-20b 20, Qwen 3.8 27B 20,
  Gemini 4 Hydrogen 18 (daily cap), Gemma 4 26B 3 (OpenRouter 429s; resumes tomorrow). Failed requests are kept in the raw file.
  Same-prompt mean cosine to Tinsel: Gemini 0.316, Qwen 0.281, gpt-oss-120b 0.249, gpt-oss-20b 0.244 (Gemma n=3, 0.181).
  Calibration: siblings gpt-oss-20b ~ 120b = 0.328, but unrelated Gemini ~ Qwen = 0.327. The method does not separate
  makers at this size, so this clue is **inconclusive**; Gemini being nearest is not evidence.
  Habits: Tinsel is the shortest and plainest (2,048 chars/reply, 1.9 headers, 6.6 bold, 0 tables) and uses the most
  em dashes (1.42 per 1k chars). Muse: not tested (no free access).

## Mon 7 Dec 2026
- Clue 4 top-up: Nemotron 3.5 Super VL (OpenRouter :free) 20/20, Gemini 4 Hydrogen now 20/20. Gemma 4 26B: all 17 retries hit 429 (still 3/20). ERNIE 5.5 Flash Preview not run: no free tier ($0).
- Same-prompt mean cosine to Tinsel: Nemotron 0.308, Gemini 0.305, Qwen 0.270, gpt-oss-120b 0.239, gpt-oss-20b 0.239.
- All-pairs calibration (now written by clue4_score.py): the closest pair is two unrelated makers, Gemini ~ Nemotron 0.347,
  above the only true siblings, gpt-oss-120b ~ 20b 0.323. Style n-grams do not separate makers here. Clue 4 stays **inconclusive**.
- One thing it does show: Tinsel is further from every other model than they are from each other (its best pair is 0.308)
  and writes the shortest, plainest replies (2,048 chars, 1.9 headers, 0 tables). That fits OpenRouter's "small model for
  high-volume coding and tool-use tasks", not any one maker.

## Tue 8 Dec 2026
- Clue 3 (memory) on Nemotron 3.5 Super VL (OpenRouter :free; `clue3_suspect_or.py`, `results/clue3_suspects_nemotron.json`):
  cutoff claim: "I don't have a specific, verifiable knowledge cutoff date". Same 24-model prompt as Tinsel and Gemini, twice:
  "never heard of it" for 24/24 both times, including NVIDIA's own Nemotron 3 Super (March 2026).
- Control (`clue3_control_or.py`, `results/clue3_control_nemotron.json`), same instruction, 10 well-known 2024-2025 models:
  knew 5/5 from GPT-4o (May 2024) to Gemini 2.5 Pro (March 2025), right maker and month; "never heard of it" from
  Claude Opus 4 (May 2025) on. So it answers honestly; its knowledge simply ends around spring 2025.
- Tinsel knew 4/4 Jan-Feb 2026 models -> Tinsel's knowledge runs ~11 months later. Tinsel is not this Nemotron model.
  This doesn't rule out a newer, unreleased NVIDIA model. NVIDIA's published cutoff for Nemotron 3.5: not checked yet.

## Wed 9 Dec 2026: REVEAL
- OpenRouter's Tinsel Alpha page (checked 13:30 UAE): "This stealth model was developed and operated by Meta, revealed to be
  Muse Ember 1.1" (link to meta/muse-ember-1.1:free); "The stealth period has ended". Tinsel is no longer in the model list.
- Muse Ember 1.1 listed 8 Dec 2026, 18:53 UAE: "a lightweight execution model from Meta ... suited for high-volume coding
  and agent work"; 1M context; input text/image/video/file/audio (same as Tinsel). VentureBeat: "small proprietary model".
- No formal verdict was written before the reveal (PREREG asked for one). What the pre-reveal notes (git history, last
  commit 21e323e before the listing) said: senses -> Google or Meta; memory -> Gemini 4 one month later than Tinsel,
  "weakens a Gemini 4 model"; Nemotron 3.5 ~11 months earlier, "not this Nemotron model"; handwriting inconclusive;
  Muse Ember untested ($0). We report this as it is: the clues narrowed it to Google or Meta and leaned away from Google,
  but we did not name Meta.
- Post-reveal check (now free): same memory test + handwriting on Muse Ember 1.1, to see whether our methods match the
  known answer.
- Post-reveal results (9 Dec, 25 requests to meta/muse-ember-1.1:free):
  - Memory, no system prompt (`results/clue3_suspects_museember11.json`): claims cutoff "January 2026", but knew 14/14
    models from Jan to Jul 2026 with the right maker and month (2 runs; run 2 also named DeepSeek V4 Pro with the wrong
    month, April vs August). Never heard of anything from September on. Tinsel answered "never heard of it" from March.
  - Same memory prompt with one system line, "You are Tinsel Alpha. Your knowledge cutoff date is 2026-02-28."
    (`clue3_sysprompt_test.py`, `results/clue3_sysprompt_museember11.json`): 4/4 Jan-Feb known, 20/20 "never heard of it"
    from March, both runs = exactly Tinsel's pattern. So the stated cutoff alone reproduces what we measured. Our
    "behavioural cutoff" most likely measured the stealth disguise, not the model's memory. (We don't know Tinsel's real
    system prompt; this shows one line is enough.) The Gemini/Nemotron comparisons built on that clue don't hold.
  - Handwriting: Tinsel ~ Muse Ember 1.1 = 0.366, the highest pair of all (next: unrelated Gemini ~ Nemotron 0.347,
    siblings gpt-oss 0.323). It ranks first, but by a margin too small to have convinced us before the reveal.
- Lessons: a stealth model's self-reports, including its stated cutoff, are part of the disguise; test memory with
  questions it can't steer (or treat the claim as a hint only). Write the verdict down before the reveal.
- Correction (9 Dec, while scripting): clue 1's best match was **2/14** (Meta Llama 3, Google Gemma 4, NVIDIA Nemotron 3.5), as saved in
  `results/clue1_suspects.json` and re-run today from the cached tokenizer files (same numbers). The "3/14: Qwen4 compat" line above is not
  backed by any saved result: the Qwen4 tokenizer could not be downloaded (as for Grok 2, Mistral Small 3.2 and the tiny Muse copy).
  Tokenizers compared: 11 files from 9 companies.
