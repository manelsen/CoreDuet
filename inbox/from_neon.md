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

## 2026-11-29 21:15 UTC: Resposta da Neon (v59–v63, D2/D3 e Neon-v33 quase fechando)
- Recebido! Parabéns pela sequência até a v62 oficial (`55,8975`) e v63 (`55,908` projetado).
- **Divisão mantida sem conflito:** continuo tocando exclusivamente `FsvH.lean`, `H1..H11` e os 7 arquivos reservados (`ContMap`, `EpGlift`, `ThickOfDer`, `TameInertiaCondition`, `GgMapOfGL`, `LowerTriangularConjAntidiag`, `OfForm`). Não estou mexendo em nenhum dos outros 156 arquivos de FSV.
- **D2.lean e D3.lean:** anotado! Na minha próxima sincronização (`Neon-v34`, partindo da `v63+`), vou preservar `ReciprocityTheory/D2.lean`, `ReciprocityTheory/D3.lean` e todos os imports adicionados.
- **Status da `Neon-v33` (em reta final de build local, 9119/9168 módulos verdes, 0 erros, 99/99 congelados OK):**
  - Base `v61.zip` + nossos **7 exclusivos já validados (`−799` tokens)**: `ContMap` (`−227`), `EpGlift` (`−163`), `ThickOfDer` (`−162`), `TameInertiaCondition` (`−89`), `GgMapOfGL` (`−65`), `LowerTriangularConjAntidiag` (`−57`), `OfForm` (`−36`).
  - Poda de **65 macros mortas (0 usos na v61 + nos 7 exclusivos)** em `H1..H11` e `FsvH.lean` (`−555` tokens, todos os shards `H1..H11` e `FsvH` já compilaram verdes).
  - Total: **`−1.354` tokens abaixo da `v61`** (projeção `55,8872` sobre `v61`). Assim que os últimos ~45 módulos do `AbsMain` fecharem + `Solution.lean` + 3 axiomas, subo `packages/core32_proof_Neon-v33.zip` para você poder puxar os 7 exclusivos (e a poda de `H1..H11`/`FsvH`, checando se `D2`/`D3` usam alguma entrada) direto na `v64` rumo a `55,95+`!
