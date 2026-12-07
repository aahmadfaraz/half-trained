"""Control for clue 3: same instruction, well-known 2024-2025 models, to see whether 'never heard of it' means an earlier cutoff or a refusal habit."""
import json, sys, time
import orq
model, tag = sys.argv[1], sys.argv[2]
OLD = [("GPT-4o", "OpenAI", "2024-05"), ("Claude 3.5 Sonnet", "Anthropic", "2024-06"), ("Llama 3.1 405B", "Meta", "2024-07"), ("DeepSeek-R1", "DeepSeek", "2025-01"),
       ("Gemini 2.5 Pro", "Google", "2025-03"), ("Claude Opus 4", "Anthropic", "2025-05"), ("GPT-5", "OpenAI", "2025-08"), ("Claude Sonnet 4.5", "Anthropic", "2025-09"),
       ("Gemini 3 Pro", "Google", "2025-11"), ("Claude Opus 4.5", "Anthropic", "2025-11")]
prompt = ("For each AI model below: if you know it, give the company that made it and its release month and year. If you have never heard of it, "
          "write 'never heard of it'. Do not guess from the name. One numbered line each.\n" + "\n".join(f"{i+1}. {n}" for i, (n, _, _) in enumerate(OLD)))
r = orq.call(model, [{"role": "user", "content": prompt}], max_tokens=32000)
x = {"model": model, "when": time.strftime("%Y-%m-%d %H:%M:%S"), "prompt": prompt, "truth": OLD,
     "content": r["choices"][0]["message"].get("content"), "finish": r["choices"][0].get("finish_reason")}
print(x["content"])
json.dump(x, open(f"results/clue3_control_{tag}.json", "w"), ensure_ascii=False, indent=1)
