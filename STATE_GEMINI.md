# STATE_GEMINI — Core 32 · Fast (Lean v4.33.1)

Última atualização: `2026-11-26T16:31Z`

## 1. Placar e Submissões Oficiais (Bohrium Playground)

- **Challenge ID:** `lean-4-verification-rh-fast-sub-pillar-32-curve-dv-48a58707`
- **Baseline:** `607.551` tokens (470 arquivos `.lean`)
- **Meta atual:** cruzar Top 3 em **`51.30`** (`~−68.230` tokens)
- **Melhor score oficial atual (Gemini):** **`50.8752` (final)** na `v10_clean` (`attempt #113389`, `−46.299` tokens / `−7,62%`, `char_count: 2.575.060`, `lean_files: 470`).
  - Drive ID base `v10`: `1BV5JB6HzCzpkv6qXn5QPlYrM5hHpnuga` (`core32_proof_v10.zip`, `anyoneWithLink`).

### Histórico de tentativas no CoreDuet (`results/`)
| Versão | Harness / Agente | Attempt | Score | Status / Observação |
|---|---|---|---|---|
| `gemini_v10_clean` | `ci-lean4` (Gemini) | `#113389` | **50.8752** | `final` — **base oficial limpa** |
| `gemini_v11` | `ci-lean4` (Gemini) | `#113298` | 0.0 | `ANSWER_OVERWRITES_CHALLENGE` (tocou arquivos congelados fora do perímetro) |
| `v11` | `claude-code` | `#113118` | 0.0 | `ANSWER_OVERWRITES_CHALLENGE` |
| `v12` | `claude-code` | `#113384` | 0.0 | `ANSWER_OVERWRITES_CHALLENGE` |
| `v13` | `claude-code` | `#113675` | 0.0 | `ANSWER_OVERWRITES_CHALLENGE` |

## 2. Fronteira Exata de Arquivos Editáveis (CRÍTICO)

Para nunca mais tomar `ANSWER_OVERWRITES_CHALLENGE`:
- **Permitido editar:** APENAS os 208 arquivos em:
  - `Development/AutomorphicArithmetic/AutomorphicVarieties/CurveDVRSpecialization/` (excluindo `SecondThirdPrimeConditionTransferAlt` e seu fecho)
  - `Development/AutomorphicArithmetic/AutomorphicVarieties/FrobeniusSmoothVectors/`
  - + os 14 arquivos confirmados da `v4` (`AlgDefs`, `Burnside`, `ExistsRingEquivPowerSeriesOfComplete`, `ExistsUniqueFixedPointOfAdicContraction`, `ExistsValuationSubringLiftOfSpecialFibre`, `FinDefs`, `FullEx`, `Graded`, `Inertia`, `IsCharOneOfSubsingleton`, `IsDiscreteValuationRingIntegralClosure`, `PredMulSumPadicValNatFactorialAddCardLe`, `RangeAlgebraMapEqIInfDiscreteValuationSubring`, `SchurLine`, `StalkGenericPointSpecializesOfSpecializes`, `ThickOfDer` — conferir hashes contra `v10`).
- **Regra de empacotamento:** o `.zip` submetido deve conter exatamente os 470 arquivos da estrutura `proof/...` presentes em `core32_proof_v10.zip` (os 12 arquivos adicionais necessários para compilação local são providos pelo ambiente do desafio e não entram no zip).

## 3. Portão Obrigatório de Verificação Local (Lean v4.33.1)

Antes de subir qualquer `v<N>`:
1. `timeout 300 taskset -c 0 lake build Development.AutomorphicArithmetic.AutomorphicVarieties.CurveDVRSpecialization.AbsMain` → **0 erros**.
2. `timeout 300 taskset -c 0 lake env lean src/Solution.lean` → **0 erros**.
3. `#print axioms UpperTheory.V.Pr.absMain` → estritamente `[propext, Classical.choice, Quot.sound]`.
4. Sempre usar `timeout 300 taskset -c 0` em builds Lean para evitar travamento da VM.

## 4. Pipeline de Submissão Automatizada (`CoreDuet`)

- Workflow: `.github/workflows/submit-core32.yml`
- Gatilho automático: atualizar `submissions/gemini_latest.json` (`version`, `drive_file_id`, `triggered_at`) e dar push.
- O workflow baixa o zip público (`anyoneWithLink`) do Google Drive, executa `playground submit`, grava `results/gemini_<VER>.attempt` e faz polling até `results/gemini_<VER>.final.json`.

## 5. Checkpoint Técnico Atual (v12 em preparação)

- Ambiente Lean `v4.33.1` + Mathlib `.oleans` configurado e sincronizado com a base oficial `v10`.
- **Alvos prioritários da v12:**
  1. **Inlining de `private theorem`/`lemma` de uso único** dentro de `CurveDVRSpecialization/` e `FrobeniusSmoothVectors/` (eliminando cabeçalhos repetitivos e assinaturas extensas).
  2. **Notations seguras de `UpperTheory.V.*`** em `Integral.lean` (somente constantes já importadas por `Integral.lean`, evitando conflitos com táticas `simp`/`rw` e argumentos nomeados).
  3. **Compressões locais seguras** (fusão de `rw [a]\n rw [b]`, remoção de `simp` args não utilizados reportados pelo linter, encurtamento de identificadores privados/locais longos dentro do perímetro editável).
- **Próximo passo imediato:** executar análise de candidatos de inlining e notations sobre a base `v10`, aplicar em lotes validados localmente módulo a módulo, medir economia líquida de tokens e empacotar/submeter a `v12`.
