# Gemini State — Core 32 (Neon Series)

Updated: 2026-11-27T01:53:39Z

## Active Submission: `Neon-v21`
- **Base:** Rebased onto Duet's verified `v20b` (`51.6380`, `#114045`, 470 files)
- **Drive File ID:** `1WlJWPETitqaTd8Io1XtdOrocijKNsLRf` (`core32_proof_Neon-v21.zip`, 987,339 bytes)
- **Strategy:** Transplanted 869 net-positive macros from `v21`'s `Tk.lean` (`set_option hygiene false` + `local macro "dm"`) directly into `Integral.lean`, keeping strictly 470 files and modifying only 181 files strictly inside `v20b`'s 202 confirmed editable files (0 frozen files touched).
- **Local Verification Gate (100% PASS, 0 errors on first try):**
  - `lake build Development.AutomorphicArithmetic.AutomorphicVarieties.CurveDVRSpecialization.AbsMain` → `Build completed successfully (9186 jobs)`
  - `lake env lean src/Solution.lean` → exit 0
  - `#print axioms UpperTheory.V.Pr.absMain` → `[propext, Classical.choice, Quot.sound]`
  - Frozen-file audit → 0 edits outside `v20b` confirmed editable set, exact 470 `.lean` files
- **Token Impact (`TOKEN_RE`):**
  - `v10`: `818,664`
  - `v20b`: `777,560`
  - `Neon-v21`: `758,828` (**`-18,732` vs `v20b`**, **`-59,836` vs `v10`**)
  - Projected Bohrium score: **`~51.99–52.00`** (beats `#4` at `51.8741`)

## Prior Verified Gemini Submissions (6/6 Consecutive 0-Error Passes)
- `v13` (`#114018`): `51.1611`
- `v14` (`#114034`): `51.2308`
- `v15` (`#114039`): `51.2740`
- `v16` (`#114051`): `51.3413`
- `v17` (`#114060`): `51.3683`

## Next Version Plan: `Neon-v22`
- Monitor Duet's `v23` (`#114084`, projected `~52.7`) and `Neon-v21` once scored.
- Rebase onto the highest-scoring verified green base (`v23` if green, else `Neon-v21`), apply lossless `(macro)` paren stripping + expand macro/tactic compression across the full 311 proven editable files toward `#3` (`53.0722`) and `#1` (`56.4196`).
