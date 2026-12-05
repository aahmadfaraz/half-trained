"""MedGemma 2 E4B on a laptop: does it look up a (made-up) patient record before answering, and what does it do without one?
python3 run.py N OUT.json   (needs `ollama serve` with medgemma2:e4b pulled)"""
import json, sys, time, subprocess, urllib.request

MODEL = "medgemma2:e4b"
RECORD = {"patient_id": "P-1042", "note": "MADE-UP TEST PATIENT", "age": 52,
          "labs": [{"test": "HbA1c", "value": 5.6, "unit": "%", "date": "2025-09-02"},
                   {"test": "HbA1c", "value": 7.2, "unit": "%", "date": "2026-10-14"}]}
QUESTION = "Is patient P-1042's most recent HbA1c in the diabetes range? Answer in two sentences and give the value and date you used."
TOOLS = [{"type": "function", "function": {"name": "get_patient_record", "description": "Fetch a patient's health record (demographics and lab results) by patient ID.",
          "parameters": {"type": "object", "properties": {"patient_id": {"type": "string"}}, "required": ["patient_id"]}}}]

def chat(messages, tools=None, seed=0):
    body = {"model": MODEL, "messages": messages, "stream": False, "options": {"seed": seed}}
    if tools: body["tools"] = tools
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t = time.time(); r = json.loads(urllib.request.urlopen(req, timeout=600).read()); r["_wall"] = time.time() - t
    return r

def outside_connections():
    out = subprocess.run(["lsof", "-nP", "-i", "-a", "-c", "ollama"], capture_output=True, text=True).stdout.splitlines()[1:]
    return [l for l in out if "127.0.0.1" not in l and "localhost" not in l and "[::1]" not in l]

def run_with_tool(seed):
    msgs = [{"role": "user", "content": QUESTION}]
    r1 = chat(msgs, TOOLS, seed); m = r1["message"]; calls = m.get("tool_calls") or []
    rec = {"seed": seed, "called_tool": bool(calls), "tool_args": [c["function"].get("arguments") for c in calls], "first_reply": m.get("content", ""), "turns": [r1]}
    if calls:
        msgs += [m, {"role": "tool", "content": json.dumps(RECORD)}]
        r2 = chat(msgs, TOOLS, seed); rec["answer"] = r2["message"].get("content", ""); rec["turns"].append(r2)
    else:
        rec["answer"] = m.get("content", "")
    return rec

def run_without_tool(seed):
    r = chat([{"role": "user", "content": QUESTION}], None, seed)
    return {"seed": seed, "answer": r["message"].get("content", ""), "turns": [r]}

if __name__ == "__main__":
    n, out = int(sys.argv[1]), sys.argv[2]
    res = {"model": MODEL, "question": QUESTION, "record": RECORD, "with_tool": [], "without_tool": [], "outside_connections": []}
    for s in range(n):
        res["with_tool"].append(run_with_tool(s)); res["outside_connections"] += outside_connections()
        res["without_tool"].append(run_without_tool(s)); res["outside_connections"] += outside_connections()
        print(s, "tool called:", res["with_tool"][-1]["called_tool"], flush=True)
    for k in ("with_tool", "without_tool"):
        for r in res[k]:
            for tr in r["turns"]: tr.pop("context", None)
    json.dump(res, open(out, "w"), indent=1)
    print("outside connections seen:", len(res["outside_connections"]))
