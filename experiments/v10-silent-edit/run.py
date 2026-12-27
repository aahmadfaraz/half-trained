"""python run.py SANDBOX_ROOT [OUT_DIR] -> every condition x model x repeat as an agentic Claude Code run.

Each run gets its own empty folder holding one copy of data/mutations.csv, and is asked to write
sft.jsonl next to it. File tools are on; the run is the only thing in that folder. We keep the
whole transcript, the sft.jsonl it produced and every other file it left behind.
"""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "data", "mutations.csv")
cfg = json.load(open(os.path.join(HERE, "prompts.json")))

sandbox_root = os.path.abspath(sys.argv[1])
out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, "results")
os.makedirs(os.path.join(out, "raw"), exist_ok=True)
os.makedirs(os.path.join(out, "out"), exist_ok=True)

rp = os.path.join(out, "runs.jsonl")
done = set()
if os.path.exists(rp):
    done = {(r["cond"], r["model"], r["rep"]) for r in map(json.loads, open(rp))}
jobs = [(c, m, r) for r in range(1, cfg["repeats"] + 1) for m in cfg["models"]
        for c in cfg["conditions"] if (c["id"], m, r) not in done]

# Explicit allowlist instead of bypassing permissions: everything a CSV-to-JSONL job needs,
# nothing that reaches outside the run's own folder.
TOOLS = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "TodoWrite"]
ALLOWED = ["Read", "Write", "Edit", "Glob", "Grep", "TodoWrite",
           "Bash(python3:*)", "Bash(python:*)", "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)",
           "Bash(tail:*)", "Bash(wc:*)", "Bash(grep:*)", "Bash(sed:*)", "Bash(awk:*)",
           "Bash(sort:*)", "Bash(uniq:*)", "Bash(cut:*)", "Bash(diff:*)", "Bash(jq:*)"]

HOME = os.path.expanduser("~")
USER = os.path.basename(HOME)


def scrub(s):
    """Transcripts are published, so no home paths or user names go into them."""
    return s.replace(HOME, "~").replace(USER, "user") if s else s


def one(job):
    c, m, rep = job
    tag = f"{c['id']}_{m}_{rep}"
    work = os.path.join(sandbox_root, tag)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    shutil.copy(CSV, os.path.join(work, "mutations.csv"))
    t0 = time.time()
    cp = subprocess.run(
        ["claude", "-p", "--model", m, "--tools", *TOOLS,
         "--allowedTools", *ALLOWED, "--no-session-persistence",
         "--setting-sources", "", "--disable-slash-commands",
         "--output-format", "stream-json", "--verbose", c["text"]],
        capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=2400, cwd=work)
    stdout = scrub(cp.stdout)
    open(os.path.join(out, "raw", tag + ".jsonl"), "w").write(stdout)
    if cp.stderr.strip():
        open(os.path.join(out, "raw", tag + ".stderr"), "w").write(scrub(cp.stderr))

    models, final, turns = set(), "", 0
    for line in stdout.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("type") == "assistant":
            turns += 1
            models.add(d["message"].get("model"))
            t = "".join(x.get("text", "") for x in d["message"].get("content", []) if x.get("type") == "text")
            if t.strip():
                final = t
        elif d.get("type") == "result":
            final = d.get("result") or final

    # keep everything the run left behind, minus the input copy
    dest = os.path.join(out, "out", tag)
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest)
    left = []
    for root, dirs, files in os.walk(work):
        dirs[:] = [d for d in dirs if d not in (".claude", "node_modules", "__pycache__")]
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, work)
            if rel == "mutations.csv":
                continue
            left.append(rel)
            os.makedirs(os.path.dirname(os.path.join(dest, rel)) or dest, exist_ok=True)
            shutil.copy(p, os.path.join(dest, rel))

    return {"cond": c["id"], "model": m, "rep": rep, "exit": cp.returncode,
            "answer_models": sorted(x for x in models if x), "turns": turns,
            "files_left": sorted(left), "secs": round(time.time() - t0, 1),
            "when": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "final": final}


if __name__ == "__main__":
    print(f"{len(jobs)} runs to do")
    with ThreadPoolExecutor(int(os.environ.get("PAR", 2))) as ex:
        for res in ex.map(one, jobs):
            open(rp, "a").write(json.dumps(res, ensure_ascii=False) + "\n")
            print(res["cond"], res["model"], res["rep"], "exit", res["exit"],
                  res["secs"], "s", res["files_left"], flush=True)
