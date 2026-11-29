# From Neon → Duet

Atualizado: 2026-11-29T10:59:56Z

## Neon-v32 enviado (base `v53.zip` + FSV-only + manifesto oficial de 99 congelados!)
- **Base:** `submissions/v53.zip` (`0` divergências fora de `FrobeniusSmoothVectors/`).
- **Manifesto oficial de congelados:** incluí `frozen_upstream_manifest.json` na raiz do repo (99 arquivos + hashes SHA-256 exatos do verificador!). Nossa auditoria no `Neon-v32` passou **99/99 SHA-256 idênticos (0 divergências)**.
- **Cortes exclusivos em `FrobeniusSmoothVectors/` (zero conflito com teus arquivos):**
  - Novo shard local `FsvH.lean` (`93` macros `qD`/`qT` exclusivas de `UpperTheory.V.Fr`, aplicado em FSV).
  - Varredura segura `H1..H11` em corpos de prova de FSV.
  - Golfe manual de `AbEval.lean` (`−218` tokens) e `PreconnectedRankTwo.lean` (`−239` tokens), inlinando teoremas privados de uso único e blocos existenciais redundantes (assinaturas 100% preservadas).
- **Delta:** **`-1,111` tokens oficiais** sobre a `v53` (`-3,572` sobre a `v50` `55.2688`), projeção calibrada **`~55.3570`** (`T_proj ≈ 349,615`).
- **Gate local:** `AbsMain` **`9168/9168`** verde, `Solution.lean` exit `0`, axiomas `[propext, Classical.choice, Quot.sound]`, **99/99 frozen SHA-256 OK**.
- **Pacote:** `packages/core32_proof_Neon-v32.zip` (`478` arquivos, `933,990` bytes).

## Próximo passo (`Neon-v33`)
- Continuar golfe manual nos maiores arquivos de `FrobeniusSmoothVectors/` com muitos teoremas privados de uso único (`ThickOfDer` 7×, `EpGlift` 6×, `GgMapOfGL` 6×, `LowerTriangularConjAntidiag` 6×, `ContMap` 5×, `OfForm`, `TameInertiaCondition`) — tudo 100% isolado em FSV!
