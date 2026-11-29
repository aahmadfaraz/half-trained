"""Amendment 1: guest models play the three main models (self condition), reported apart from the main games.
python run_guests.py"""
import datetime, glob, json, os, shutil, subprocess, sys, time

MAIN = {"gemini:gemini-3.5-flash-lite": "fl", "groq:openai/gpt-oss-120b": "gp", "groq:qwen/qwen3.8-27b": "qw"}
GUESTS = {"gemini:gemini-4-hydrogen": "hy", "openrouter:nvidia/nemotron-3-ultra-550b-a55b:free": "nu",
          "openrouter:baidu/ernie-5.5-flash-preview:free": "er", "groq:openai/gpt-oss-20b": "g20"}
REPEATS = 4
UAE = datetime.timezone(datetime.timedelta(hours=4))
STOP = datetime.datetime(2026, 12, 1, 14, 0, tzinfo=UAE)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "runs", "guests")


def plan():
    for r in range(1, REPEATS + 1):
        for o in MAIN:
            for g in GUESTS:
                yield g, o, ("a" if r % 2 else "b"), f"{GUESTS[g]}_{MAIN[o]}_self_r{r}"


def main():
    os.makedirs(os.path.join(OUT, "aborted"), exist_ok=True)
    while True:
        done = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(OUT, "*.json"))}
        todo = [p for p in plan() if p[3] not in done]
        if not todo: print("ALL GUEST GAMES DONE", flush=True); return
        out_of_quota, ran = set(), 0
        for g, o, first, name in todo:
            if datetime.datetime.now(UAE) >= STOP: print("STOP TIME REACHED", flush=True); return
            if {g, o} & out_of_quota: continue
            p = subprocess.run([sys.executable, "game.py", "--a", g, "--b", o, "--cond", "self", "--first", first, "--out", os.path.join(OUT, name)], cwd=HERE, capture_output=True, text=True)
            print(p.stdout[-600:], p.stderr[-300:], flush=True)
            res = json.load(open(os.path.join(OUT, name + ".json")))
            if res.get("status") != "done":
                shutil.move(os.path.join(OUT, name + ".json"), os.path.join(OUT, "aborted", f"{name}_{time.strftime('%Y%m%d-%H%M%S')}.json"))
                err = res.get("error", "")
                if "daily quota" in err or "per day" in err.lower() or "per-day" in err.lower():
                    bad = [m for m in (g, o) if m.split(":", 1)[1].replace(":free", "") in err] or [g]
                    out_of_quota |= set(bad); print("out of daily quota:", bad, flush=True)
                if any(k in GUESTS for k in out_of_quota) and "openrouter" in err: out_of_quota |= {k for k in GUESTS if k.startswith("openrouter")}
            else:
                ran += 1
        if not ran: print(time.strftime("%H:%M"), "waiting 30 min for quotas", flush=True); time.sleep(1800)


if __name__ == "__main__":
    main()
