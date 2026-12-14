import os, subprocess, time, json
W = "/kaggle/working"; LOG = open(f"{W}/log.txt", "a", buffering=1); T0 = time.time(); RES = {}
HOME = os.path.expanduser("~"); os.environ["PATH"] = f"{HOME}/.elan/bin:" + os.environ["PATH"]
os.environ["GLIBC_TUNABLES"] = "glibc.malloc.mmap_max=0:glibc.malloc.arena_max=1"

def sh(name, cmd, cwd=None, timeout=None):
    t = time.time(); LOG.write(f"\n=== {name} ({t - T0:.0f}s)\n$ {cmd}\n")
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    out = (p.stdout + p.stderr)[-20000:]; LOG.write(out + f"\n--- exit {p.returncode}, {time.time() - t:.0f}s\n")
    RES[name] = {"exit": p.returncode, "seconds": round(time.time() - t), "tail": out[-3000:]}
    json.dump(RES, open(f"{W}/results.json", "w"), indent=1)
    return p.returncode, out

sh("machine", "nproc; free -g; df -h /kaggle/working /tmp; uname -a")
sh("elan", "curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none")
R = "/tmp/math"
sh("clone", f"git clone --filter=blob:none --sparse https://github.com/openai/math {R} && cd {R} && git sparse-checkout set lean && git log -1 --format='%H %cI'")
L = f"{R}/lean"
sh("toolchain", "cat lean-toolchain && lean --version && lake --version", cwd=L)
sh("cache", "lake exe cache get", cwd=L, timeout=3 * 3600)
sol = "OAI.NumberTheory.ExtendedRiemannHypothesis.FormalConjectures"
sh("build_challenge", "lake build ComparatorChallenges.ExtendedRiemannHypothesis", cwd=L, timeout=2 * 3600)
sh("build_solution", f"lake build {sol}", cwd=L, timeout=8 * 3600)
open(f"{L}/HTCheck.lean", "w").write(f"""import {sol}
open OAI.NumberTheory
#print RiemannHypothesis
#check (ExtendedRiemannHypothesis.riemannHypothesis : RiemannHypothesis)
#print axioms ExtendedRiemannHypothesis.riemannHypothesis
#print axioms GRH.generalized_riemann_hypothesis
#print axioms ERH.extended_riemann_hypothesis
""")
sh("check", "lake env lean HTCheck.lean", cwd=L, timeout=3600)
open(f"{L}/HTJunk.lean", "w").write("""import Mathlib
#eval (1 : ℚ) / 0
example : (1 : ℝ) / 0 = 0 := div_zero 1
#check (div_zero : ∀ a : ℝ, a / 0 = 0)
""")
sh("junk", "lake env lean HTJunk.lean", cwd=L, timeout=3600)
sh("done", "echo total; du -sh /tmp/math/lean/.lake 2>/dev/null")
