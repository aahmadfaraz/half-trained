import json, urllib.request, time
def key():
    for l in open("../../../.env"):
        if l.startswith("GOOGLE_AI_STUDIO_API_KEY="): return l.split("=", 1)[1].strip().strip('"')
def ask(model, text, max_tokens=8000):
    body = json.dumps({"contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": {"maxOutputTokens": max_tokens}}).encode()
    rq = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", body, {"Content-Type": "application/json", "x-goog-api-key": key()})
    t0 = time.time(); r = json.load(urllib.request.urlopen(rq, timeout=300)); c = r["candidates"][0]
    return {"content": "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought")), "finish": c.get("finishReason"), "latency": round(time.time() - t0, 2), "usage": r.get("usageMetadata")}
