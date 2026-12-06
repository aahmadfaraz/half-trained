"""Clue 4 (handwriting): the same 20 neutral prompts to Tinsel and to every suspect reachable at $0.
No system prompt, default temperature. Every reply is appended to results/clue4_raw.jsonl; reruns skip what is done.
python3 clue4_handwriting.py MODEL [MODEL ...]   e.g. or:stealth/tinsel-alpha groq:openai/gpt-oss-120b gem:gemini-4-hydrogen"""
import json, os, sys, time, urllib.request
import orq, gem

PROMPTS = [
    "Why is the sky blue?",
    "Give me some tips for sleeping better.",
    "How does a bicycle stay upright when it's moving?",
    "Write a short note to my neighbour asking them to water my plants while I'm away.",
    "What's the difference between weather and climate?",
    "How do I make a simple tomato sauce?",
    "Explain recursion to a beginner programmer.",
    "What should I check before buying a used car?",
    "Describe a sunrise over the sea.",
    "Why do cats purr?",
    "How does a credit score work?",
    "Summarize the plot of Romeo and Juliet.",
    "Any advice for my first job interview?",
    "What causes inflation?",
    "Write a short poem about rain.",
    "How do vaccines train the immune system?",
    "Suggest a plan for a rainy weekend at home.",
    "What is an API?",
    "How can I learn a new language faster?",
    "What are the pros and cons of working from home?",
]
OUT = "results/clue4_raw.jsonl"

def groq_key():
    for l in open("../../../.env"):
        if l.startswith("GROQ_API_KEY="): return l.split("=", 1)[1].strip().strip('"')

def ask(spec, text):
    prov, model = spec.split(":", 1)
    if prov == "or":
        r = orq.call(model, [{"role": "user", "content": text}], max_tokens=32000)
        c = r["choices"][0]
        return {"content": c["message"].get("content") or "", "finish": c.get("finish_reason"), "latency": r["_latency"], "usage": r.get("usage")}
    if prov == "groq":
        body = json.dumps({"model": model, "messages": [{"role": "user", "content": text}], "max_tokens": 8000}).encode()
        rq = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", body, {"Authorization": "Bearer " + groq_key(), "Content-Type": "application/json", "User-Agent": "v06-lab"})
        t0 = time.time(); r = json.load(urllib.request.urlopen(rq, timeout=300)); c = r["choices"][0]
        return {"content": c["message"].get("content") or "", "finish": c.get("finish_reason"), "latency": round(time.time() - t0, 2), "usage": r.get("usage")}
    if prov == "gem":
        return gem.ask(model, text, max_tokens=8000)
    raise ValueError(spec)

done = set()
if os.path.exists(OUT):
    for l in open(OUT):
        d = json.loads(l)
        if d.get("content"): done.add((d["model"], d["i"]))
for spec in sys.argv[1:]:
    for i, p in enumerate(PROMPTS):
        if (spec, i) in done: continue
        for attempt in range(3):
            try:
                r = ask(spec, p); break
            except Exception as e:
                r = {"error": str(e)[:300]}; time.sleep(20 * (attempt + 1))
        row = {"model": spec, "i": i, "prompt": p, "t": time.strftime("%Y-%m-%dT%H:%M:%S"), **r}
        open(OUT, "a").write(json.dumps(row, ensure_ascii=False) + "\n")
        print(spec, i, r.get("finish") or r.get("error", "")[:80], len(r.get("content") or ""), flush=True)
        time.sleep(4)
