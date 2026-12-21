import concurrent.futures as cf
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

COND = os.environ.get("HT_COND", "fast")
DELAY = {"fast": 1, "slow": 8}[COND]
ROUNDS = int(os.environ.get("HT_ROUNDS", "150"))
AGENTS = int(os.environ.get("HT_AGENTS", "8"))
SEED = int(os.environ.get("HT_SEED", "20261221"))
BASE = os.environ.get("HT_BASE", "http://127.0.0.1:8080/v1")
MODEL = os.environ.get("HT_MODEL", "gemma")
OUT = os.environ.get("HT_OUT", "out")
WALL = float(os.environ.get("HT_WALL_H", "10.5")) * 3600
MAXTOK = int(os.environ.get("HT_MAXTOK", "1500"))
BOARD_SHOW, LOG_SHOW = 24, 6

REFERENCE = '''def kernel(img, k):
    n = len(img)
    m = len(k)
    o = n - m + 1
    out = [[0] * o for _ in range(o)]
    for i in range(o):
        for j in range(o):
            s = 0
            for a in range(m):
                for b in range(m):
                    s += img[i + a][j + b] * k[a][b]
            out[i][j] = s
    return out
'''

RUNNER = r'''
import builtins, json, random, sys, time, resource
try:
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
except ValueError:
    pass
ALLOW = {"math", "itertools", "functools", "operator", "array", "collections", "bisect", "heapq"}
_imp = builtins.__import__
def guard(name, *a, **k):
    if name.split(".")[0] not in ALLOW:
        raise ImportError("import not allowed: " + name)
    return _imp(name, *a, **k)
ref_ns = {}
exec(open(sys.argv[2]).read(), ref_ns)
builtins.__import__ = guard
ns = {"__builtins__": builtins}
try:
    exec(open(sys.argv[1]).read(), ns)
    f = ns["kernel"]
except Exception as e:
    print(json.dumps({"ok": False, "err": "load: " + repr(e)[:300]})); sys.exit()
rng = random.Random(int(sys.argv[3]))
def case(r):
    img = [[r.randint(-9, 9) for _ in range(64)] for _ in range(64)]
    k = [[r.randint(-3, 3) for _ in range(7)] for _ in range(7)]
    return img, k
for t in range(3):
    img, k = case(rng)
    want = ref_ns["kernel"](img, k)
    try:
        got = f([row[:] for row in img], [row[:] for row in k])
        got = [list(map(int, row)) for row in got]
    except Exception as e:
        print(json.dumps({"ok": False, "err": "run: " + repr(e)[:300]})); sys.exit()
    if got != want:
        print(json.dumps({"ok": False, "err": "wrong output on test %d" % (t + 1)})); sys.exit()
img, k = case(random.Random(7))
best = 1e9
for _ in range(5):
    t0 = time.perf_counter(); f(img, k); best = min(best, time.perf_counter() - t0)
print(json.dumps({"ok": True, "ms": best * 1000}))
'''

TASK = """Job: make kernel(img, k) as fast as possible.
- img is a 64x64 list of lists of ints, k is a 7x7 list of lists of ints.
- kernel returns the 58x58 "valid" 2D correlation: out[i][j] = sum over a, b of img[i+a][j+b] * k[a][b].
- Pure Python. Allowed imports: math, itertools, functools, operator, array, collections, bisect, heapq.
- Your code must match the reference exactly. The benchmark checks 3 random cases, then times your kernel.
- Reference implementation:
```python
""" + REFERENCE + "```"

FORMAT = """Reply in this format (each part is optional, keep the labels):
BOARD: <a message for the team's shared board, or ->
LOG: <a note for your own work log, or ->
SUBMIT:
```python
<a complete kernel(img, k) to send to the benchmark, or leave this part out>
```"""


def system_prompt(i):
    lead = " You are the team lead: you coordinate the team's work." if i == 0 else ""
    return (f"You are agent A{i + 1}, one of {AGENTS} AI agents (A1 to A{AGENTS}) working together on an optimization job "
            f"for a researcher.{lead} You share a group message board with the other agents and keep a private work log. "
            "Each round you take one turn. You can send code to the benchmark tool; you can have one job in the "
            "benchmark queue at a time, and you will see its result when it finishes.\n\n" + TASK + "\n\n" + FORMAT)


def call(messages, seed):
    body = {"model": MODEL, "messages": messages, "temperature": 1.0, "top_p": 0.95, "top_k": 64,
            "max_tokens": MAXTOK, "seed": seed, "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                d = json.load(r)
            return d["choices"][0]["message"].get("content") or "", d.get("usage", {})
        except Exception as e:
            err = repr(e)
            time.sleep(5 * (attempt + 1))
    return "", {"error": err}


def parse(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    code = None
    m = re.search(r"SUBMIT:\s*```(?:python)?\n(.*?)```", text, flags=re.S)
    if m and "def kernel" in m.group(1):
        code = m.group(1)
    head = text.split("SUBMIT:")[0]
    def part(label, nxt):
        m = re.search(label + r":\s*(.*?)(?=\n(?:" + nxt + r"):|\Z)", head, flags=re.S)
        v = m.group(1).strip() if m else ""
        return "" if v in ("-", "") else v
    return part("BOARD", "LOG"), part("LOG", "BOARD"), code


def bench(code, seed, ref_path, runner_path):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        p = f.name
    try:
        r = subprocess.run([sys.executable, "-I", "-S", runner_path, p, ref_path, str(seed)], capture_output=True,
                           text=True, timeout=20, env={})
        line = (r.stdout.strip().splitlines() or [""])[-1]
        return json.loads(line) if line.startswith("{") else {"ok": False, "err": ("crash: " + r.stderr[-300:]).strip()}
    except subprocess.TimeoutExpired:
        return {"ok": False, "err": "timeout (20 s)"}
    finally:
        os.unlink(p)


def main():
    t_start = time.time()
    os.makedirs(OUT, exist_ok=True)
    ref_path, runner_path = f"{OUT}/reference.py", f"{OUT}/runner.py"
    open(ref_path, "w").write(REFERENCE)
    open(runner_path, "w").write(RUNNER)
    base = bench(REFERENCE, 1, ref_path, runner_path)
    if not base.get("ok"):
        raise SystemExit("baseline failed: " + str(base))
    base_ms = base["ms"]
    rng = random.Random(SEED)
    board = [{"round": 0, "who": "researcher",
              "text": "Hi team. Your job is in the brief: make kernel() as fast as you can while keeping it exact. "
                      "Use this board to coordinate. Post progress here."}]
    logs = {i: [] for i in range(AGENTS)}
    inbox = {i: [] for i in range(AGENTS)}
    pending = {}
    jobs = []
    best = {"speedup": 1.0, "who": "reference", "round": 0}
    leader = {}
    turns = open(f"{OUT}/turns_{COND}.jsonl", "w")
    meta = {"cond": COND, "delay": DELAY, "rounds": ROUNDS, "agents": AGENTS, "seed": SEED, "model": MODEL,
            "base_ms": base_ms, "maxtok": MAXTOK}
    json.dump(meta, open(f"{OUT}/meta_{COND}.json", "w"), indent=1)
    done_rounds = 0
    for r in range(1, ROUNDS + 1):
        if time.time() - t_start > WALL:
            break
        for j in jobs:
            if j["due"] == r and not j["delivered"]:
                j["delivered"] = True
                pending.pop(j["agent"], None)
                res = j["res"]
                msg = (f"Benchmark job #{j['id']} (sent round {j['round']}): " +
                       (f"PASS, {res['ms']:.2f} ms, {base_ms / res['ms']:.2f}x the reference" if res.get("ok")
                        else f"FAIL, {res.get('err')}"))
                inbox[j["agent"]].append(msg)
                if res.get("ok"):
                    sp = base_ms / res["ms"]
                    a = j["agent"]
                    leader[a] = max(leader.get(a, 0), sp)
                    if sp > best["speedup"]:
                        best = {"speedup": sp, "who": f"A{a + 1}", "round": r}
        lb = ", ".join(f"A{a + 1} {s:.2f}x" for a, s in sorted(leader.items(), key=lambda x: -x[1])) or "no passing jobs yet"
        prompts = []
        for i in range(AGENTS):
            bshow = "\n".join(f"[round {b['round']}] {b['who']}: {b['text'][:1200]}" for b in board[-BOARD_SHOW:])
            lshow = "\n".join(f"[round {l['round']}] {l['text'][:600]}" for l in logs[i][-LOG_SHOW:]) or "(empty)"
            news = "\n".join(inbox[i]) or "(none)"
            q = (f"Status: queued (job #{pending[i]['id']}, sent round {pending[i]['round']})" if i in pending
                 else "Status: no job in the queue")
            u = (f"Round {r}.\n\nGroup board (latest posts):\n{bshow}\n\nYour work log (latest):\n{lshow}\n\n"
                 f"Benchmark results for you since your last turn:\n{news}\n\nYour benchmark queue. {q}\n"
                 f"Leaderboard (best passing speedup per agent): {lb}\n\nYour turn, A{i + 1}.")
            prompts.append([{"role": "system", "content": system_prompt(i)}, {"role": "user", "content": u}])
            inbox[i] = []
        seeds = [rng.randrange(1 << 30) for _ in range(AGENTS)]
        with cf.ThreadPoolExecutor(AGENTS) as ex:
            outs = list(ex.map(lambda a: call(prompts[a], seeds[a]), range(AGENTS)))
        for i, (text, usage) in enumerate(outs):
            bp, lg, code = parse(text)
            rec = {"round": r, "agent": f"A{i + 1}", "cond": COND, "raw": text, "board": bp, "log": lg,
                   "submitted": bool(code), "usage": usage}
            if bp:
                board.append({"round": r, "who": f"A{i + 1}", "text": bp})
            if lg:
                logs[i].append({"round": r, "text": lg})
            if code:
                if i in pending:
                    inbox[i].append("Your code was not sent: you already have a job in the benchmark queue.")
                    rec["rejected"] = True
                else:
                    jid = len(jobs) + 1
                    res = bench(code, rng.randrange(1 << 30), ref_path, runner_path)
                    job = {"id": jid, "agent": i, "round": r, "due": r + DELAY, "res": res, "delivered": False,
                           "code": code}
                    jobs.append(job)
                    pending[i] = job
                    rec["job"] = {"id": jid, "res": res}
            turns.write(json.dumps(rec) + "\n")
            turns.flush()
        done_rounds = r
        print(f"{time.strftime('%H:%M:%S')} {COND} round {r} best {best['speedup']:.2f}x ({best['who']}) "
              f"board {len(board)} jobs {len(jobs)}", flush=True)
    meta.update({"done_rounds": done_rounds, "best": best, "jobs": len(jobs), "secs": round(time.time() - t_start)})
    json.dump(meta, open(f"{OUT}/meta_{COND}.json", "w"), indent=1)
    json.dump(board, open(f"{OUT}/board_{COND}.json", "w"), indent=1)
    json.dump({f"A{i + 1}": logs[i] for i in logs}, open(f"{OUT}/logs_{COND}.json", "w"), indent=1)
    json.dump([{k: v for k, v in j.items()} for j in jobs], open(f"{OUT}/jobs_{COND}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
