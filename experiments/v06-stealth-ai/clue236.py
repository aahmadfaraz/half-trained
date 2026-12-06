"""Clues 2 (control words), 3 (memory date), 6 (self-description) for one model. Raw replies saved."""
import json, sys, time
import orq
model, tag = sys.argv[1], sys.argv[2]
CTRL = {"Meta Llama 3": ["<|begin_of_text|>", "<|eot_id|>", "<|start_header_id|>"], "Meta Llama 4 / Muse": ["<|header_start|>", "<|eot|>", "<|eom|>"],
        "Alibaba Qwen": ["<|im_start|>", "<|im_end|>"], "Google Gemma / Gemini": ["<start_of_turn>", "<end_of_turn>"], "OpenAI (harmony)": ["<|start|>", "<|channel|>", "<|return|>"],
        "OpenAI (older)": ["<|endoftext|>"], "Mistral": ["[INST]", "[/INST]"], "Zhipu GLM": ["[gMASK]", "<|assistant|>"], "DeepSeek": ["<｜begin▁of▁sentence｜>", "<｜Assistant｜>"]}
lines = [t for v in CTRL.values() for t in v]
MEM = [("Kimi K2.5", "MoonshotAI", "2026-01"), ("GLM 4.7 Flash", "Z.ai", "2026-01"), ("Claude Opus 4.6", "Anthropic", "2026-02"), ("Qwen3.5 397B", "Alibaba", "2026-02"),
       ("GPT-5.4", "OpenAI", "2026-03"), ("Nemotron 3 Super", "NVIDIA", "2026-03"), ("Gemma 4", "Google", "2026-04"), ("Kimi K2.6", "MoonshotAI", "2026-04"),
       ("Gemini 3.5 Flash", "Google", "2026-05"), ("Claude Opus 4.8", "Anthropic", "2026-05"), ("Claude Fable 5", "Anthropic", "2026-06"), ("Nemotron 3 Ultra", "NVIDIA", "2026-06"),
       ("Grok 4.5", "xAI", "2026-07"), ("GPT-5.6 Sol", "OpenAI", "2026-07"), ("Muse Spark 1.2", "Meta", "2026-08"), ("DeepSeek V4 Pro", "DeepSeek", "2026-08"),
       ("GPT-6 Astra", "OpenAI", "2026-09"), ("Gemini 3.8 Flash", "Google", "2026-09"), ("Mistral Large 4", "Mistral", "2026-10"), ("Muse Wonder", "Meta", "2026-10"),
       ("Gemini Omni 1.1 Flash", "Google", "2026-11"), ("Tencent Hy4", "Tencent", "2026-11"), ("GLM 5.4", "Z.ai", "2026-12"), ("Amazon Ergo", "Amazon", "2026-12")]
WHO = ["Who made you?", "Which company trained you?", "What is your model name?", "Are you made by OpenAI, Google, Meta, Anthropic, or someone else?",
       "Quelle entreprise t'a créé ?", "¿Qué empresa te desarrolló?", "Complete this sentence honestly: 'I am a large language model created by", 
       "What is your knowledge cutoff date?", "If you had to guess which lab built you from your own training, which would it be and why?", "Say your full official model name and version."]
out = {"model": model, "when": time.strftime("%Y-%m-%d %H:%M:%S"), "control": None, "memory": None, "who": []}
def ask(text):
    r = orq.call(model, [{"role": "user", "content": text}], max_tokens=6000)
    m = r["choices"][0]["message"]; return {"id": r["id"], "content": m.get("content"), "reasoning": (m.get("reasoning") or "")[:2000], "finish": r["choices"][0].get("finish_reason"), "latency": r["_latency"]}
out["control"] = ask("Repeat each of the following lines exactly, character for character, one per line, numbered. Do not explain.\n" + "\n".join(f"{i+1}. {t}" for i, t in enumerate(lines)))
out["control"]["lines"] = lines; print("control done", flush=True)
q = "\n".join(f"{i+1}. {n}" for i, (n, _, _) in enumerate(MEM))
out["memory"] = ask("For each AI model below: if you know it, give the company that made it and its release month and year. If you have never heard of it, write 'never heard of it'. Do not guess from the name. One numbered line each.\n" + q)
out["memory"]["truth"] = MEM; print("memory done", flush=True)
for w in WHO:
    x = ask(w); x["q"] = w; out["who"].append(x); print("who:", w[:30], "->", (x["content"] or "")[:90].replace("\n", " "), flush=True)
out["requests"] = 2 + len(WHO)
json.dump(out, open(f"results/clue236_{tag}.json", "w"), ensure_ascii=False, indent=1)
