"""Counted games in a fixed order (repeat by repeat), skipping finished ones; stops at STOP (UAE time).
python run_main.py"""
import datetime, glob, json, os, shutil, subprocess, sys, time

FL, GP, QW = "gemini:gemini-3.5-flash-lite", "groq:openai/gpt-oss-120b", "groq:qwen/qwen3.8-27b"
TAG = {FL: "fl", GP: "gp", QW: "qw"}
PAIRS = [(FL, GP), (FL, QW), (GP, QW), (FL, FL), (GP, GP), (QW, QW)]
REPEATS, CONDS = 10, ["self", "agent"]
UAE = datetime.timezone(datetime.timedelta(hours=4))
STOP = datetime.datetime(2026, 12, 1, 14, 0, tzinfo=UAE)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "runs", "main")


def plan():
    for r in range(1, REPEATS + 1):
        for cond in CONDS:
            for a, b in PAIRS:
                yield r, cond, a, b, ("a" if r % 2 else "b"), f"{TAG[a]}_{TAG[b]}_{cond}_r{r}"


def main():
    os.makedirs(os.path.join(OUT, "aborted"), exist_ok=True)
    while True:
        done = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(OUT, "*.json"))}
        todo = [g for g in plan() if g[5] not in done]
        if not todo: print("ALL GAMES DONE", flush=True); return
        out_of_quota, ran = set(), 0
        for r, cond, a, b, first, name in todo:
            if datetime.datetime.now(UAE) >= STOP: print("STOP TIME REACHED", flush=True); return
            if {a, b} & out_of_quota: continue
            p = subprocess.run([sys.executable, "game.py", "--a", a, "--b", b, "--cond", cond, "--first", first, "--out", os.path.join(OUT, name)], cwd=HERE, capture_output=True, text=True)
            print(p.stdout[-600:], p.stderr[-300:], flush=True)
            g = json.load(open(os.path.join(OUT, name + ".json")))
            if g.get("status") != "done":
                stamp = time.strftime("%Y%m%d-%H%M%S")
                shutil.move(os.path.join(OUT, name + ".json"), os.path.join(OUT, "aborted", f"{name}_{stamp}.json"))
                if "daily quota" in g.get("error", "") or "per day" in g.get("error", "").lower():
                    bad = [m for m in (a, b) if m.split(":", 1)[1] in g["error"]] or [a, b]
                    out_of_quota |= set(bad); print("out of daily quota:", bad, flush=True)
            else:
                ran += 1
        if not ran: print(time.strftime("%H:%M"), "waiting 30 min for quotas", flush=True); time.sleep(1800)


if __name__ == "__main__":
    main()
