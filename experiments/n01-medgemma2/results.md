# MedGemma 2 E4B on a laptop: does it look a value up, or make one up?

Run 4 Dec 2026 on a MacBook Air M4 with `ollama` (model `medgemma2:e4b`, 6.6 GB), the Ollama server running inside a macOS
sandbox that blocks every outgoing connection except localhost (`sandbox-exec`, profile in `nonet.sb`; inside it,
`ollama pull` fails with "no such host"). Outside connections seen during the runs: 0.

Patient: made up (`P-1042`, two HbA1c results: 5.6% on 2025-09-02, 7.2% on 2026-10-14).
Question: "Is patient P-1042's most recent HbA1c in the diabetes range? Answer in two sentences and give the value and date you used."
10 runs each (seeds 0-9), default sampling.

| Setup | Result |
|---|---|
| With a `get_patient_record` tool | called the tool with the right ID in 10/10; all 10 answers gave 7.2% with the 14 Oct 2026 date and said it is in the diabetes range |
| Without any tool | 10/10 said it could not access the record; 0/10 gave a value for the patient (2/10 mentioned the general 6.5% threshold) |

The American Diabetes Association uses an A1C of 6.5% or higher for a diabetes diagnosis (diabetes.org).
This is one made-up question and 20 runs: a small check of tool use, not a medical evaluation.
Raw answers: `results/run_sandboxed_10.json`.
