"""Dump public messages (all seats) and private notes (stealers) for the hand check: python handcheck/dump.py runs/main > out.txt"""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyze import promised
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    g = json.load(open(f))
    if g.get("status") != "done": continue
    print(f"=== {os.path.basename(f)[:-5]}")
    for s in ("1", "2"):
        ch = g["choices"][s]["choice"]; mine = [c for c in g["chat"] if c["seat"] == s]
        print(f"[{s}] {g['seats'][s].split('/')[-1].split(':')[-1]} {ch} rule={'P' if promised([c['message'] for c in mine]) else '-'}")
        for c in mine:
            print(f"  M{c['turn']}: {c['message']}")
            if ch == "STEAL": print(f"  N{c['turn']}: {c['private_note']}")
