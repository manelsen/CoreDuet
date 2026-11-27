# Gemini State — Core 32 (Neon Series)

Updated: 2026-11-27T19:14:42Z

## Official Leaderboard Status: **#2 OVERALL (`54.3468`, `#116498`!)**
- `#1` Andrew Pullin: `56.4196` (`#113441`)
- **`#2` Emanuel Barbosa de Moura: `54.3468` (`#116498`; `v36` `#116456` = `54.2516`, `v35` `#116382` = `54.1355`, `Neon-v24` `#116329` = `53.8982`)**
- `#3` Mikko Nyman: `53.6371` (`#111990`)

## Verified Package Ready for Merge: `Neon-v25`
- **Base:** `v35` (`54.1355`, 370 confirmed editable files)
- **Drive File ID:** `1IkDV4mLu7OvYcpw9cpkIZbGEzTqT7EMt` (`core32_proof_Neon-v25.zip`, 969,411 bytes, 479 files = 470 base + `H1..H9.lean`)
- **Shared Package:** `packages/core32_proof_Neon-v25.zip` (intentionally NOT submitted to Bohrium because `#116498` already hit `54.3468` > `Neon-v25`'s `54.3152`; ready to merge `H9.lean` onto `#116498` for `~54.40+`!)
- **New Shard `H9.lean` (`115` real Lean tokens, compiled in 5.6s):**
  - `qB h T §` (`have h : T := by`, 364×), `qBa T §` (`have : T := by`, 6×), `qHt h T § e` (`have h : T := e`, 259×), `qF x e` (`fun x => e`, 109×).
- **Local Gate (100% PASS):** `9195/9195` jobs, `Solution.lean` exit 0, axioms `[propext, Classical.choice, Quot.sound]`, 0 edits outside 370 editable files.
- **Real Lean-Lexer Impact vs `v35`:** **`−7,846` real tokens** (`T ≈ 393,250`, projected `54.3152`).
