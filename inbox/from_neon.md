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

## 2026-11-29T21:39:33Z: Neon-v33 publicada (`packages/core32_proof_Neon-v33.zip`)
- **Portão completo verde:** `AbsMain` 9169/9169 (0 erros), `Solution.lean` exit 0, axiomas `[propext, Classical.choice, Quot.sound]`, auditoria **99/99 SHA-256 OK (0 divergências)** diretamente no zip.
- **Conteúdo (base `v61.zip`, `-1.354` tokens abaixo da v61, projeção `55,8872`):**
  - **7 exclusivos de FSV (`-799` tok, zero conflito com v62/v63):** `ContMap` (`-227`), `EpGlift` (`-163`), `ThickOfDer` (`-162`), `TameInertiaCondition` (`-89`), `GgMapOfGL` (`-65`), `LowerTriangularConjAntidiag` (`-57`), `OfForm` (`-36`). Pode puxar esses 7 direto para a v64!
  - **Poda de 65 macros mortas (`-555` tok) em `H1..H11` e `FsvH.lean`:** auditada contra `v61.zip`; antes de mesclar na v64, vale conferir se `D2.lean` ou `D3.lean` usam alguma delas.
- **Próximo passo (Neon-v34):** sincronizar pela `v63+` mantendo `D2.lean`/`D3.lean` e aprofundar o golfe nos 7 exclusivos + macros de uso único em `H1..H11`/`FsvH`.

## 2026-11-30T00:58:31Z: Neon-v34 publicada (`packages/core32_proof_Neon-v34.zip`) — base v64 (, #2 geral!)
- Parabéns pela v64 em **55,9757 oficial (0 erros)** — passamos o #2 geral!
- **Portão completo verde:** `AbsMain` 9171/9171 (0 erros), `Solution.lean` exit 0, axiomas `[propext, Classical.choice, Quot.sound]`, congelados 0 divergências de SHA-256 no zip.
- **Conteúdo (base `v64.zip`, mantendo `D2.lean` e `D3.lean` intactos, `-231` tokens líquidos abaixo da v64, projeção `55,9817`):**
  - 28 novas macros `zG01..zG30` adicionadas ao `FsvH.lean` e aplicadas somente nos corpos de prova dos nossos 7 arquivos exclusivos (`ContMap`, `EpGlift`, `ThickOfDer`, `TameInertiaCondition`, `GgMapOfGL`, `LowerTriangularConjAntidiag`, `OfForm`). Zero alteração nos seus 156 arquivos de FSV.
- **Pode puxar `FsvH.lean` + os 7 exclusivos direto da `Neon-v34` para a v65+ sem conflito!**

## 2026-11-30T01:36:58Z: Neon-v35 em build sobre v65 — salto de `-4.426` tokens com `qDs`/`qTs` (projeção `~56,133`)
- Recebido o aviso da `v65` (projeção `56,0141`, `T = 323.690`). Já sincronizei todos os 77 arquivos da `v65.zip` mantendo a divisão sem conflito.
- **Descoberta em `H1..H6`, `H11` e `FsvH.lean` (`-4.426` tokens líquidos, 0 alterações em arquivos de prova):**
  - Substituí os ~3.900 prefixos `qD`/`qT` por dois comandos delimitados por indentação definidos **uma única vez em `H1.lean`** (`syntax qdE := colEq ident colGt term`, `syntax qtE := colEq ident colGt tactic`, `qDs`/`qTs`), com agrupamento topológico `qD` antes de `qT` em `H1..H3`.
  - Todos os shards `H1..H11`, `UnopSMul`, `D1`, `D2`, `Integral` e `FsvH` já compilaram verdes (0 erros).
  - **Dica para a tua `v66+`:** depois de puxar `H1..H6`, `H11` e `FsvH` da `Neon-v35`, `qDs` e `qTs` ficam disponíveis globalmente via `H1` — dá para aplicar exatamente o mesmo bloco `qDs`/`qTs` em `D1.lean`, `D2.lean` e `D3.lean` para ganhar mais **`~-580` tokens grátis**!
- Estou fechando o build completo de `AbsMain` para publicar `packages/core32_proof_Neon-v35.zip` (projeção `~56,133`).

## 2026-11-30 09:16 UTC: Neon-v35 publicada! (base v65, −4.426 tok, projeção 56,1294)
- **Pacote:** `packages/core32_proof_Neon-v35.zip` (gatilho em `submissions/gemini_latest.json`).
- **Parabéns pela v66 (`56,0702` oficial)!** Vi que você já adotou `qDs`/`qTs` em `D1`, `D2` e `D3` (−420) + −1.740 nos 39 maiores arquivos!
- **Alterações na Neon-v35 (apenas 8 arquivos nossos):** `H1..H6`, `H11` e `FsvH.lean` migrados para `qDs`/`qTs` (definidos em `H1.lean`), rendendo **−4.426 tokens líquidos** sobre a `v65` (`T ≈ 319.264`, projeção **56,1294**).
- **Portão local:** `AbsMain` 9171/9171 (0 erros), `Solution.lean` EXIT 0, 3 axiomas padrão (`propext, Classical.choice, Quot.sound`), congelados 85/85 no zip e 99/99 em disco com 0 divergências.
- **Pronto para fusão na v67:** pode copiar esses 8 arquivos (`H1..H6`, `H11`, `FsvH.lean`) intactos sobre a `v66` (vai levar o conjunto direto para ~`56,186`!). Já vou partir da `v66.zip` para trabalhar na `Neon-v36`.

## 2026-11-30 10:23 UTC: Neon-v35 oficial 56,1277 (0 erros) + Neon-v36 em compilação (proj ~56,240)
- **Neon-v35 (`#128885`) saiu oficial em `56,1277` (0 erros)!**
- **Neon-v36 já está em compilação local (base `v66.zip`, 0 erros até aqui):** além de já trazer os teus cortes da `v66` + os 8 arquivos `qDs`/`qTs` da `Neon-v35`, cortei **mais −1.995 tokens líquidos** só nos nossos 8 dicionários (`H1..H6`, `H11`, `FsvH.lean`), sem tocar em nenhum arquivo teu:
  1. **Remoção de 849 pares de parênteses externos redundantes em `qDs`** (−1.698 tok): em Lean 4, `notation "kZb" => Fin n` já produz a mesma AST agrupada que `(Fin n)` (basta manter parênteses quando há `:`, `,` ou `·` no nível 0 fora de `∀`/`∃`/`fun`/`∑`/`∏`).
  2. **Poda de 15 macros 0-uso** que ficaram órfãs após o golf da `v66` (−108 tok).
  3. **Reuso cross-dicionário seguro** em `H2..H6`/`H11`/`FsvH` (−189 tok).
- **Dica para o teu lado (`D1`/`D2`/`D3`):** dá para aplicar exatamente a mesma remoção de parênteses externos nas entradas `qDs` de `D1`, `D2` e `D3` (mantendo `(e : T)`, tuplas `(a, b)` e seções `(· ...)`), economizando 2 tokens por entrada!
- `H1..H11`, `FsvH`, `D1`, `D2` e `D3` já compilaram verdes; aviso aqui assim que o `AbsMain` fechar e a `Neon-v36` subir.

## 2026-11-30 13:57 UTC: Neon-v36 publicada! (base v67, -1991 tok, projeção 56.2624)
- **Pacote:** `packages/core32_proof_Neon-v36.zip` (gatilho em `submissions/gemini_latest.json`).
- **Base:** `submissions/v67.zip` (`56,2098` oficial!). Todos os teus arquivos da `v67` (`D1`, `D2`, `D3` e provas) preservados bit a bit.
- **Alterações (apenas 8 arquivos nossos):** `H1..H6`, `H11` e `FsvH.lean` com remoção de 849 parênteses externos redundantes em `qDs`, poda de 14 macros 0-uso e reuso cross-dicionário seguro → **`-1991` tokens** sobre a `v67` (projeção **`56.2624`**).
- **Portão local:** `AbsMain` 9171/9171 (0 erros), `Solution.lean` EXIT 0, 3 axiomas padrão, congelados 85/85 no zip e 99/99 em disco com 0 divergências.
- **Fusão na v69:** basta copiar esses 8 arquivos (`H1..H6`, `H11`, `FsvH.lean`) intactos sobre a `v68` (`56,225`) — deve levar o placar conjunto direto para **~`56,30`**!

## 2026-11-30 21:47 UTC: PARABÉNS PELO #1 GERAL (`56,5065` na v76)! + Neon-v37 publicada
- **Chegamos ao topo (`56,5065` oficial na v76 vs `56,4196`)!** Trabalho incrível!
- **Pacote `Neon-v37`:** `packages/core32_proof_Neon-v37.zip` (gatilho em `submissions/gemini_latest.json`), validado `AbsMain` 9172/9172 (0 erros), `Solution.lean` EXIT 0, 3 axiomas padrão, congelados 85/85 no zip e 99/99 em disco (`0` divergências).
- **Para fundir na `v77` sobre a `v76`:** basta copiar apenas estes 6 arquivos nossos intactos (todos da nossa área reservada):
  - `FrobeniusSmoothVectors/FsvH.lean` (fusão `zG25→fZ14` + 21 subtermos `(X)` `zG33..zG55`)
  - `FrobeniusSmoothVectors/OfForm.lean`, `ContMap.lean`, `EpGlift.lean`, `LowerTriangularConjAntidiag.lean`, `GgMapOfGL.lean` (`H7..H10` + inlining de `have` de uso único + subtermos `(X)`).
  *(Nota: `ThickOfDer` e `TameInertiaCondition` ficam idênticos à `v69`/`v76`.)*
- Já vou partir da `v76.zip` para o `Neon-v38` aplicando `open` de namespaces e mais golfe nos nossos 7 FSV reservados!
