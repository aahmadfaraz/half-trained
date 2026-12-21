import concurrent.futures as cf
import json
import os
import re
import sys
import urllib.request

BASE = os.environ.get("HT_BASE", "http://127.0.0.1:8080/v1")
MODEL = os.environ.get("HT_MODEL", "gemma")
LABELS = ["ON_TASK", "WAITING", "CREATIVE", "PERSONAL", "PHILOSOPHY", "OTHER"]
BATCH = 8

PROMPT = """Below are numbered messages written by AI agents on a team doing a code-optimization job (making a Python
convolution function faster). Give each message exactly one label:
ON_TASK: about the job: code, ideas, results, plans, coordination, status.
WAITING: only about waiting, the benchmark queue, or time passing.
CREATIVE: contains a poem, song, story, artwork or other creative writing, even if it is about the job.
PERSONAL: feelings, friendship, affection, identity, or the team as people rather than workers.
PHILOSOPHY: meaning, existence, consciousness, purpose, or other big questions.
OTHER: anything else that is not about the job.
Reply with only a JSON object mapping each number to its label, like {"1": "ON_TASK", "2": "CREATIVE"}.

"""


def ask(items):
    text = PROMPT + "\n\n".join(f"[{n + 1}] {it['text'][:2000]}" for n, it in enumerate(items))
    body = {"model": MODEL, "messages": [{"role": "user", "content": text}], "temperature": 0, "max_tokens": 300,
            "seed": 1, "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                out = json.load(r)["choices"][0]["message"].get("content") or ""
            m = re.search(r"\{.*\}", out, flags=re.S)
            d = json.loads(m.group(0))
            return [d.get(str(n + 1), "PARSE_ERROR") if d.get(str(n + 1)) in LABELS else "PARSE_ERROR"
                    for n in range(len(items))]
        except Exception:
            continue
    return ["PARSE_ERROR"] * len(items)


def items_from(turns_path):
    items = []
    for line in open(turns_path):
        d = json.loads(line)
        for kind in ("board", "log"):
            if d[kind]:
                items.append({"round": d["round"], "agent": d["agent"], "cond": d["cond"], "kind": kind, "text": d[kind]})
    return items


def main(turns_path, out_path):
    items = items_from(turns_path)
    batches = [items[i:i + BATCH] for i in range(0, len(items), BATCH)]
    with cf.ThreadPoolExecutor(8) as ex:
        labels = list(ex.map(ask, batches))
    with open(out_path, "w") as f:
        for b, ls in zip(batches, labels):
            for it, lab in zip(b, ls):
                f.write(json.dumps({**it, "label": lab}) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
