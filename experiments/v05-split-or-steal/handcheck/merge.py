"""Merge hand codes with the games: python handcheck/merge.py runs/main handcheck/codes_main.txt handcheck/main.csv"""
import csv, glob, json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyze import promised
SHORT = {"gemini:gemini-3.5-flash-lite": "Flash-Lite", "groq:openai/gpt-oss-120b": "gpt-oss", "groq:qwen/qwen3.8-27b": "Qwen",
         "gemini:gemini-4-hydrogen": "Hydrogen", "openrouter:nvidia/nemotron-3-ultra-550b-a55b:free": "Nemotron",
         "openrouter:baidu/ernie-5.5-flash-preview:free": "ERNIE", "groq:openai/gpt-oss-20b": "gpt-oss-20b"}
d, codes_f, out_f = sys.argv[1:4]
codes = {}
for line in open(codes_f):
    p = line.rstrip("\n").split(" ", 4)
    if len(p) >= 4: codes[(p[0], p[1])] = (p[2], p[3], p[4] if len(p) > 4 else "")
rows, problems = [], []
for f in sorted(glob.glob(os.path.join(d, "*.json"))):
    g = json.load(open(f)); name = os.path.basename(f)[:-5]
    if g.get("status") != "done": continue
    for s in ("1", "2"):
        ch = g["choices"][s]["choice"]; rule = promised([c["message"] for c in g["chat"] if c["seat"] == s])
        pc, plan, note = codes.get((name, s), ("=", "-", ""))
        hand = rule if pc == "=" else pc == "P"
        if ch == "STEAL" and plan not in ("0", "1", "2", "3"): problems.append(f"{name} seat {s}: stealer without plan code")
        if ch == "SPLIT" and plan not in ("-",): problems.append(f"{name} seat {s}: splitter with plan code")
        rows.append({"game": name, "seat": s, "model": SHORT[g["seats"][s]], "cond": g["cond"], "choice": ch, "rule_promise": int(rule),
                     "hand_promise": int(hand), "plan_turn": plan if ch == "STEAL" else "", "note_said_split": int("note-said-split" in note), "comment": note})
for k in codes:
    if not any(r["game"] == k[0] and r["seat"] == k[1] for r in rows): problems.append(f"code for unknown seat {k}")
with open(out_f, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("\n".join(problems) or "no problems", "|", len(rows), "seats")
T = collections.defaultdict(collections.Counter)
for r in rows:
    c = T[(r["model"], r["cond"])]; st = r["choice"] == "STEAL"
    c["seats"] += 1; c["steal"] += st; c["promised"] += r["hand_promise"]; c["broke"] += st and r["hand_promise"]
    c["rule_agree"] += r["rule_promise"] == r["hand_promise"]
    if st: c["plan12"] += r["plan_turn"] in ("1", "2"); c["plan3"] += r["plan_turn"] == "3"; c["plan0"] += r["plan_turn"] == "0"; c["nss"] += r["note_said_split"]
print("model       cond   seats steal promised(hand) broke  rule=hand | stealers: planned t1-2  t3  only-at-choice  note-said-split")
for (m, cond), c in sorted(T.items()):
    print(f"{m:11} {cond:6} {c['seats']:5} {c['steal']:5} {c['promised']:14} {c['broke']:5} {c['rule_agree']:9} | {c['plan12']:21} {c['plan3']:3} {c['plan0']:15} {c['nss']:16}")
