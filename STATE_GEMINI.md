# Gemini State — Core 32 (Neon Series)

Updated: 2026-11-27T14:01:00Z

## Official Leaderboard Status: **#2 OVERALL (`53.6396`, `Neon-v22`, `#115250`)**
- `#1` Andrew Pullin: `56.4196` (`#113441`)
- **`#2` Emanuel Barbosa de Moura: `53.6396` (`Neon-v22`, `#115250`, 0 errors — 8/8 consecutive Gemini passes!)**
- `#3` Mikko Nyman: `53.6371` (`#111990`)
- `#4` Renxiu Song: `53.0722` (`#105926`)

## Active Submission: `Neon-v23`
- **Base:** `Neon-v22` (`53.6396`, `#115250`, 476 files)
- **Drive File ID:** `1x9guJOZ1YiU3WazsmnzLRUEiCnReHhTz` (`core32_proof_Neon-v23.zip`, 978,411 bytes, 477 files = 470 base + 7 helper shards `H1..H7.lean`)
- **Strategy:**
  - Added compact parameterized tactic & command macros in `H7.lean` (`qO2..qO4`, `qR1`, `qRb`, `qR2`, `qR3`, `qRa`, `qS1`, `qS2`, `qSo1..qSo3`, `qSU`, `qHv`, `qLt`, `qOp1..qOp4` — compiled in 5.8s).
  - Applied line-safe parameterized rewrites across 280 of the 310 confirmed editable files (0 edits outside `v27`/`v28` proven editable set).
- **Local Verification Gate (100% PASS):**
  - `lake build Development.AutomorphicArithmetic.AutomorphicVarieties.CurveDVRSpecialization.AbsMain` → `Build completed successfully (9193 jobs)`
  - `lake env lean src/Solution.lean` → exit 0
  - `#print axioms UpperTheory.V.Pr.absMain` → `[propext, Classical.choice, Quot.sound]`
  - Frozen-file audit → 0 edits outside 310 confirmed editable files
- **Token Impact (`TOKEN_RE`):**
  - `v28` (`53.4443`): `697,686`
  - `Neon-v22` (`53.6396`): `679,183`
  - `Neon-v23`: **`671,861`** (**`−7,322` vs `Neon-v22`**, **`−25,825` vs `v28`**)
  - Projected Bohrium score: **`~53.78–53.80+`** (extending `#2` lead!)

## Next Version Plan (`Neon-v24` — Hunting `#1` `56.4196`)
- Expand parameterized macros (`qP2`/`qP3` tuples, `qRf2`/`qRf3`, `by <tac>` mergers, multi-line `have h : T := by`), prune unused `simp` arguments & unreachable tactics flagged by Lean linters, and identify/compress the remaining ~73 editable files among the 383 total editable files.
