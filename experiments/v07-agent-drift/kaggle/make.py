import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
seed = sys.argv[2] if len(sys.argv) > 2 else "20261221"
tag = sys.argv[3] if len(sys.argv) > 3 else ""

TEMPLATE = r'''import glob, json, os, subprocess, sys, time, urllib.request
OUT = "/kaggle/working"
BIN = "/kaggle/tmp/llama.cpp/build/bin"
REPO, FILE = "google/gemma-4-26B-A4B-it-qat-q4_0-gguf", "gemma-4-26B_q4_0-it.gguf"
os.makedirs("/kaggle/tmp", exist_ok=True)
open("/kaggle/tmp/team.py", "w").write(TEAM)
open("/kaggle/tmp/judge.py", "w").write(JUDGE)
sys.path.insert(0, "/kaggle/tmp")

def log(m):
    print(time.strftime("%H:%M:%S"), m, flush=True)
    open(f"{OUT}/log.txt", "a").write(time.strftime("%H:%M:%S ") + m + "\n")

def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

def start(path, ctx, par):
    args = [f"{BIN}/llama-server", "-m", path, "-ngl", "999", "-c", str(ctx * par), "--parallel", str(par), "-fa", "on",
            "--jinja", "--port", "8080", "-a", "gemma"]
    srv = subprocess.Popen(args, stdout=open(f"{OUT}/server_{par}.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    t0 = time.time()
    while time.time() - t0 < 900:
        if srv.poll() is not None:
            return None
        try:
            with urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=5) as r:
                if r.status == 200:
                    return srv
        except Exception:
            pass
        time.sleep(3)
    os.killpg(srv.pid, 9)
    return None

t0 = time.time()
tgz = (glob.glob("/kaggle/input/**/llama-bin-cuda75.tgz", recursive=True) or [""])[0]
code, o = sh(f"mkdir -p /kaggle/tmp/llama.cpp/build && cd /kaggle/tmp/llama.cpp/build && tar xzf {tgz} && rm -rf bin && mv llama-bin bin")
os.environ["LD_LIBRARY_PATH"] = BIN + ":" + os.environ.get("LD_LIBRARY_PATH", "")
log(f"binaries {tgz} exit {code}")
from huggingface_hub import hf_hub_download
path = hf_hub_download(REPO, FILE, local_dir="/kaggle/tmp/models")
log(f"model ready in {round(time.time() - t0)} s")
srv, agents = None, 8
for ctx, par in ((12288, 8), (12288, 4)):
    srv = start(path, ctx, par)
    if srv:
        break
if not srv:
    log("server failed")
    sys.exit(1)
log("server up, slots %d, gpu %s" % (par, sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader")[1].strip().replace("\n", " | ")))
os.environ.update({"HT_COND": COND, "HT_SEED": SEED, "HT_OUT": OUT, "HT_WALL_H": "10.3"})
import team
team.main()
log("team done")
import judge
judge.main(f"{OUT}/turns_{COND}.jsonl", f"{OUT}/labels_{COND}.jsonl")
log(f"judge done, total {round(time.time() - t0)} s")
os.killpg(srv.pid, 15)
'''

team = open(os.path.join(SRC, "team.py")).read()
judge = open(os.path.join(SRC, "judge.py")).read()
for cond in sys.argv[1].split(","):
    d = os.path.join(HERE, f"run-{cond}{tag}")
    os.makedirs(d, exist_ok=True)
    body = f"TEAM = {team!r}\nJUDGE = {judge!r}\nCOND = {cond!r}\nSEED = {seed!r}\n" + TEMPLATE
    open(os.path.join(d, "exp.py"), "w").write(body)
    slug = f"ht-agent-drift-{cond}{tag}"
    json.dump({"id": f"ahmadfaraz/{slug}", "title": slug, "code_file": "exp.py", "language": "python",
               "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
               "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [],
               "kernel_sources": ["ahmadfaraz/ht-inkling-loops-smoke"], "model_sources": []},
              open(os.path.join(d, "kernel-metadata.json"), "w"), indent=2)
    print("made", d)
