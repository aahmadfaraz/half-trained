import json, os, time, urllib.request
def key():
    for p in [os.environ.get("HT_ENV", "../../../.env")]:
        for l in open(p):
            if l.startswith("OPENROUTER_API_KEY="): return l.split("=", 1)[1].strip().strip('"')
def call(model, messages, **kw):
    body = json.dumps({"model": model, "messages": messages, **kw}).encode()
    rq = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", body, {"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    t0 = time.time(); r = json.load(urllib.request.urlopen(rq, timeout=300)); r["_latency"] = round(time.time() - t0, 2); return r
def generation(gid, tries=8):
    for i in range(tries):
        time.sleep(2 + i)
        try:
            rq = urllib.request.Request("https://openrouter.ai/api/v1/generation?id=" + gid, headers={"Authorization": "Bearer " + key()})
            return json.load(urllib.request.urlopen(rq, timeout=60))["data"]
        except Exception as e: err = e
    return {"error": str(err)}
