"""Clue 4 scoring: style similarity to Tinsel = cosine of character 3-5-gram TF-IDF vectors (numpy only).
Two views: same-prompt pairs (topic held fixed, mean over prompts both answered) and whole profiles (all replies joined).
Plus formatting habits per model. Writes results/clue4_scores.json."""
import json, re, math, collections
import numpy as np

T = "or:stealth/tinsel-alpha"
rows = {}
for l in open("results/clue4_raw.jsonl"):
    d = json.loads(l)
    if d.get("content"): rows[(d["model"], d["i"])] = d["content"]
models = sorted({m for m, _ in rows}, key=lambda m: (m != T, m))

def grams(s):
    s = re.sub(r"\s+", " ", s.lower())
    return collections.Counter(s[i:i + n] for n in (3, 4, 5) for i in range(len(s) - n + 1))

docs = {k: grams(v) for k, v in rows.items()}
df = collections.Counter(g for c in docs.values() for g in c)
N = len(docs)
def vec(c):
    v = {g: (1 + math.log(n)) * math.log((1 + N) / (1 + df[g])) for g, n in c.items()}
    nrm = math.sqrt(sum(x * x for x in v.values())) or 1
    return {g: x / nrm for g, x in v.items()}
def cos(a, b):
    if len(a) > len(b): a, b = b, a
    return sum(x * b.get(g, 0) for g, x in a.items())

V = {k: vec(c) for k, c in docs.items()}
prof = {m: vec(sum((docs[k] for k in docs if k[0] == m), collections.Counter())) for m in models}

def habits(m):
    t = [rows[k] for k in rows if k[0] == m]; J = "\n".join(t); n = max(1, len(J)) / 1000
    return {"replies": len(t), "mean_chars": round(np.mean([len(x) for x in t])),
            "headers_per_reply": round(sum(len(re.findall(r"(?m)^#{1,6} ", x)) for x in t) / len(t), 2),
            "bullets_per_reply": round(sum(len(re.findall(r"(?m)^\s*(?:[-*•]|\d+\.) ", x)) for x in t) / len(t), 2),
            "bold_per_reply": round(sum(len(re.findall(r"\*\*[^*]+\*\*", x)) for x in t) / len(t), 2),
            "em_dash_per_1k": round(J.count("—") / n, 2), "emoji_per_1k": round(len(re.findall(r"[\U0001F300-\U0001FAFF☀-➿]", J)) / n, 2),
            "tables": sum(1 for x in t if re.search(r"(?m)^\|.*\|\s*$", x)), "ends_with_question": sum(1 for x in t if x.strip().endswith("?"))}

out = {"tinsel": T, "pairs": {}, "profile": {}, "habits": {m: habits(m) for m in models}}
for m in models:
    if m == T: continue
    both = [i for i in range(20) if (T, i) in V and (m, i) in V]
    out["pairs"][m] = {"n": len(both), "mean": round(float(np.mean([cos(V[(T, i)], V[(m, i)]) for i in both])), 4) if both else None}
    out["profile"][m] = round(cos(prof[T], prof[m]), 4)
full = [m for m in models if sum(1 for k in V if k[0] == m) >= 15]
out["calibration_same_prompt"] = {}
for a in range(len(full)):
    for b in range(a + 1, len(full)):
        x, y = full[a], full[b]; both = [i for i in range(20) if (x, i) in V and (y, i) in V]
        out["calibration_same_prompt"][f"{x} ~ {y}"] = round(float(np.mean([cos(V[(x, i)], V[(y, i)]) for i in both])), 4)
json.dump(out, open("results/clue4_scores.json", "w"), indent=1)
print("same-prompt mean cosine to Tinsel:")
for m, r in sorted(out["pairs"].items(), key=lambda x: -(x[1]["mean"] or 0)): print(f"  {r['mean']}  (n={r['n']})  {m}   profile {out['profile'][m]}")
print("all pairs (models with 15+ replies):")
for k, v in sorted(out["calibration_same_prompt"].items(), key=lambda x: -x[1]): print(f"  {v}  {k}")
print("habits:")
for m, h in out["habits"].items(): print(" ", m, h)
