# Re-running OpenAI's Riemann-hypothesis Lean check on a free machine

For The Flip Side #3 (Half-Trained). On 12 Dec 2026 OpenAI published Lean code for "The extended Riemann hypothesis for Dedekind zeta functions" in github.com/openai/math. We rebuilt it ourselves on a free Kaggle CPU notebook (4 cores, 31 GB RAM) on 14 Dec 2026.

## What we ran
`kaggle/run.py` (a private Kaggle script kernel):
1. Installed Lean with elan; OpenAI's pinned toolchain is `leanprover/lean4:v4.34.1`.
2. Cloned only the `lean/` folder of openai/math at commit `0a7d702ba75db81ba09de7600adeefcd637588c1`.
3. `lake exe cache get` (prebuilt Mathlib).
4. `lake build ComparatorChallenges.ExtendedRiemannHypothesis` and `lake build OAI.NumberTheory.ExtendedRiemannHypothesis.FormalConjectures`.
5. `#print RiemannHypothesis`, a type check that OpenAI's theorem has Mathlib's `RiemannHypothesis` type, and `#print axioms` for the three theorems named in OpenAI's comparator config.
6. A two-line file: `#eval (1 : ℚ) / 0` and `div_zero` for the reals.

## Results (from `results/log.txt`)
- Solution build: `Build completed successfully (10004 jobs).` in 3,092 s (51 min 32 s). The challenge file built in 28 s.
- `ExtendedRiemannHypothesis.riemannHypothesis : RiemannHypothesis`, where Mathlib defines `RiemannHypothesis` as `∀ (s : ℂ), riemannZeta s = 0 → (¬∃ n, s = -2 * (↑n + 1)) → s ≠ 1 → s.re = 1 / 2`.
- All three theorems (`riemannHypothesis`, `GRH.generalized_riemann_hypothesis`, `ERH.extended_riemann_hypothesis`) depend only on `[propext, Classical.choice, Quot.sound]`. No `sorryAx`.
- `#eval (1 : ℚ) / 0` prints `0`.

## What this does and does not show
- It shows that Lean's kernel accepts OpenAI's proof of these exact Lean statements, using only Lean's standard axioms.
- It does not show that the statements say what the papers claim (Sutherland, MIT: "a separate question, not settled by these checks"), and it is not a reading of the mathematics.
- We did not run the full `comparator` tool (it needs `landrun` and `lean4export`); Andrew Sutherland (MIT) and Michael Rubinstein (Waterloo) published those runs.
- One run. The `has local changes` warnings in the log are OpenAI's patched dependencies (`lean/patches`).
