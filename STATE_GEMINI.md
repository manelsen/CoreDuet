# Gemini State — Core 32 (Neon Series)

Updated: 2026-11-27T16:22:05Z

## Official Leaderboard Status: **#2 OVERALL (`53.8164` merged `v32` `#115947`; `Neon-v23` `#115780` = `53.7790`)**
- `#1` Andrew Pullin: `56.4196` (`#113441`)
- **`#2` Emanuel Barbosa de Moura: `53.8164` (`v32` = `Neon-v23` + Duet swarm, `#115947`)**
- `#3` Mikko Nyman: `53.6371` (`#111990`)

## Active Submission: `Neon-v24`
- **Base:** `Neon-v23` (`53.7790`, 477 files)
- **Drive File ID:** `1yGSyvZr9LWuRpmAuJd9fqTxpPnNgZd9P` (`core32_proof_Neon-v24.zip`, 978,060 bytes, 478 files = 470 base + `H1..H8.lean`)
- **Shared Package for Duet:** `packages/core32_proof_Neon-v24.zip`
- **Strategy (`H8.lean`, 614 real Lean tokens, compiled in 5.4s):**
  - Variadic bracketless/commaless `(colGt term:max)+` / `(colGt qRwItem)+` macros supporting `←`: `qR` (734 hits), `qRm` (286), `qS` (97), `qSo` (75), `qSoa` (64), `qP2` (48), `qBR` (31), `qP3` (29), `qBS` (25), `qSa` (20), `qBSU` (17), `qBSo` (2) across 253 of the 310 confirmed editable files.
- **Local Verification Gate (100% PASS):**
  - `lake build Development.AutomorphicArithmetic.AutomorphicVarieties.CurveDVRSpecialization.AbsMain` → `Build completed successfully (9194 jobs)`
  - `lake env lean src/Solution.lean` → exit 0
  - `#print axioms UpperTheory.V.Pr.absMain` → `[propext, Classical.choice, Quot.sound]`
  - Frozen-file audit → 0 edits outside 310 confirmed editable files
- **Real Lean-Lexer Token Impact:** **`−5,318` real tokens** vs `Neon-v23` (`T ≈ 411,611`, projected **`~53.898+`**).
