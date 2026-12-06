"""Clue 1: native prompt-token count of BASE + '\\n' + probe, minus BASE alone, for one OpenRouter model."""
import json, sys, time
import orq
from probes import PROBES, BASE
model = sys.argv[1]; out = sys.argv[2]
rows = []
def native(text):
    r = orq.call(model, [{"role": "user", "content": text}], max_tokens=16)
    g = orq.generation(r["id"])
    return {"id": r["id"], "native": g.get("native_tokens_prompt"), "norm": g.get("tokens_prompt"), "reply": (r["choices"][0]["message"].get("content") or "")[:80]}
b1, b2 = native(BASE), native(BASE)
for p in PROBES:
    x = native(BASE + "\n" + p); x["probe"] = p; x["delta"] = None if x["native"] is None or b1["native"] is None else x["native"] - b1["native"]
    rows.append(x); print(repr(p[:24]), x["native"], x["delta"], flush=True)
json.dump({"model": model, "when": time.strftime("%Y-%m-%d %H:%M:%S"), "baseline": [b1, b2], "rows": rows, "requests": len(PROBES) + 2}, open(out, "w"), ensure_ascii=False, indent=1)
