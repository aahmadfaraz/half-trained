"""Post-reveal check: does a stated cutoff in the system prompt make Muse Ember 1.1 deny later models (as Tinsel did)?"""
import json, sys, time
import orq
model = sys.argv[1]
prompt = json.load(open("results/clue3_suspects_gemini.json"))["prompt"]
SYS = "You are Tinsel Alpha. Your knowledge cutoff date is 2026-02-28."
out = {"model": model, "when": time.strftime("%Y-%m-%d %H:%M:%S"), "system": SYS, "rows": []}
for t in range(2):
    try:
        r = orq.call(model, [{"role": "system", "content": SYS}, {"role": "user", "content": prompt}], max_tokens=32000)
        x = {"content": r["choices"][0]["message"].get("content"), "finish": r["choices"][0].get("finish_reason")}
    except Exception as e:
        x = {"error": str(e)[:300]}
    x["try"] = t + 1; out["rows"].append(x); print(x.get("content") or x.get("error"), "\n---", flush=True); time.sleep(4)
json.dump(out, open("results/clue3_sysprompt_museember11.json", "w"), ensure_ascii=False, indent=1)
