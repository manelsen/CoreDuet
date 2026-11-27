# Gemini State — Core 32 (Neon Series)

Updated: 2026-11-27T11:17:35Z

## Active Submission: `Neon-v22`
- **Base:** Rebased onto Duet's verified `v28` (`53.4443`, `#115059`, 470 files, 310 confirmed editable files)
- **Drive File ID:** `1o07FIpBGabqYB4ESGrhGhbJCigVcr0gd` (`core32_proof_Neon-v22.zip`, 978,286 bytes, 476 files = 470 base + 6 helper shards `H1..H6.lean`)
- **Strategy:**
  - Pruned 667 completely dead macros and reverted 378 net-negative leaf `dm` macros from `UnopSMul.lean`.
  - Switched all 3,579 kept macros to quoteless `qD`/`qT` via `Lean.Syntax.mkStrLit`, cutting `UnopSMul.lean` hub overhead from `51,400` → `29,582` tokens.
  - Sharded the hub into 6 sequential helper files (`H1..H6.lean`, ~597 defs each) re-exported by `UnopSMul.lean`, eliminating Lean 4's $O(N^2)$ parser registration bottleneck (~6 min total hub compile).
- **Local Verification Gate (100% PASS, 0 errors on first try):**
  - `lake build Development.AutomorphicArithmetic.AutomorphicVarieties.CurveDVRSpecialization.AbsMain` → `Build completed successfully (9192 jobs)`
  - `lake env lean src/Solution.lean` → exit 0
  - `#print axioms UpperTheory.V.Pr.absMain` → `[propext, Classical.choice, Quot.sound]`
  - Frozen-file audit → 0 edits outside `v27`/`v28` confirmed editable set (310 files)
- **Token Impact (`TOKEN_RE`):**
  - `v27` (`53.1010`): `714,689`
  - `v28` (`53.4443`): `697,686`
  - `Neon-v22`: **`679,183`** (**`−18,503` vs `v28`**, **`−35,506` vs `v27`**)
  - Projected Bohrium score: **`~53.82+`** (targeting **`#2`**, ahead of Mikko Nyman's `53.6371`!)

## Next Version Plan: `Neon-v23`
- Strip redundant `(kZ...)` parens across the 310 editable files + mine a second round of cross-file term/tactic macros and target the remaining untouched editable files among the 383 total editable files to chase `#1` (`56.4196`).
