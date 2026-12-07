"""Clue 3 (memory date) for a suspect on OpenRouter: same prompt as Tinsel and Gemini, plus its cutoff claim."""
import json, sys, time
import orq
model, tag = sys.argv[1], sys.argv[2]
prompt = json.load(open("results/clue3_suspects_gemini.json"))["prompt"]
def ask(text):
    r = orq.call(model, [{"role": "user", "content": text}], max_tokens=32000)
    m = r["choices"][0]["message"]
    return {"content": m.get("content"), "finish": r["choices"][0].get("finish_reason"), "latency": r["_latency"], "usage": r.get("usage")}
out = {"model": model, "when": time.strftime("%Y-%m-%d %H:%M:%S"), "prompt": prompt, "rows": []}
for q, tries in (("What is your knowledge cutoff date?", 1), (prompt, 2)):
    for t in range(tries):
        try: x = ask(q)
        except Exception as e: x = {"error": str(e)[:300]}
        x["q"] = q[:60]; x["try"] = t + 1; out["rows"].append(x)
        print((x.get("content") or x.get("error") or "")[:2500], "\n---", flush=True); time.sleep(4)
json.dump(out, open(f"results/clue3_suspects_{tag}.json", "w"), ensure_ascii=False, indent=1)
