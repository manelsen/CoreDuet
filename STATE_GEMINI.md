# STATE_GEMINI — Core 32 · Fast (Lean v4.33.1)

Última atualização: 2026-11-26 (pacote `v13` compilado, verificado localmente e subido no Drive)

## 1. Placar e Tentativas

| Versão | Attempt | Status | Score | Tokens (TOKEN_RE) | Delta vs v10 | Drive File ID | Observações |
|---|---:|---|---:|---:|---:|---|---|
| Baseline | — | — | 50.0000 | — (607.551 oficial) | — | — | Baseline oficial |
| `gemini_v10_clean` | `#113389` | `final` | **50.8752** | 765.658 | 0 | `1BV5JB6HzCzpkv6qXn5QPlYrM5hHpnuga` | Melhor score oficial até o momento (`-46.299` tokens oficiais / `-7,62%`) |
| `gemini_v11` | `#113298` | `final` | `0.0000` | — | — | — | `ANSWER_OVERWRITES_CHALLENGE` (editou fora da fronteira) |
| `gemini_v12` | *pronto p/ CI* | `ready` | *pendente* | **758.135** | **−7.523** | `13skB7oEzmLCxN2CC17zD4O9r4jlh_Oyt` | 161 arquivos editados (0 violações), gate local 100% verde |
| `gemini_v13` | *pronto p/ CI* | `ready` | *pendente* | **750.507** | **−15.151** | `1vf1z_9Os_YV4vkueSTuyHTNGsAwhVrL9` | 186 arquivos editados (0 violações), `−7.628` sobre `v12`, gate local 100% verde |

Meta imediata: cruzar o Top 3 em **51.30** (`~−68.230` tokens oficiais sobre o baseline; falta ~7k tokens após a `v13`).

## 2. O que entrou na `v13` (`−7.628` tokens sobre `v12` / `−15.151` sobre `v10`)

- **Poda de 166 `du` não utilizados/negativos** em `Integral.lean`.
- **Macros geradoras `dt2`/`dt3`/`dt4` para idiomas de tipo/classe/termo frequentes** (3.771 substituições = `−4.820` tokens): `𝕄 n K`, `𝕄 n C`, `𝕄 n C'`, `𝕄₃ K`, `𝕄 n`, `𝔾 n`, `ZMod 2`, `Fin n`, `Fin 3`, `Fin 2`, `ResidueField O → kO`, `Space O F n`, `NRep F n`, `Algebra O R/C/K/A`, `IsCO O C/R/A`, `CommRing O/R/C/K/A`, `IsLocalRing O/R/C`, `Field K/k`, `Group G`, `IsDomain O`, `IsDiscreteValuationRing O`, `maximalIdeal O/R/C/A`, `algebraMap O`, `res O C`, `res O`, `w n i`, `w n j`, `w n`, `Fact d_5`, `AddMonoidAlgebra K ℤ`.
- **Macros prefixo `:lead` (`df1`/`df2`/`da1`/`da2`/`da3`) para `fun` e `∀`** (1.522 substituições = `−3.305` tokens): `f_g`, `f_s`, `f_x`, `f_i`, `f_ij`, `f_v`, `f_vi`, `f_a`, `f_u`, `f_t`, `f_b`, `f_c`, `f_y`, `f_j`, `f_k`, `f_r`, `f_m`, `f_p`, `f_h`, `a_gij`, `a_ij`, `a_vi`, `a_g`, `a_s`, `a_x`, `a_i`, `a_v`, `a_a`, `a_n`, `a_t`, `a_b`, `a_c`, `a_y`, `a_j`, `a_k`, `a_r`, `a_m`, `a_p`, `a_h`.
- **Gate local `v13`:**
  - `lake build ...AbsMain`: `Build completed successfully (9186 jobs)`.
  - `lake env lean src/Solution.lean`: exit 0.
  - `#print axioms UpperTheory.V.Pr.absMain`: `[propext, Classical.choice, Quot.sound]`.
  - `core32_proof_v13.zip`: 470 `.lean`, `996.170` bytes, `char_count = 2.545.409`, 0 violações de fronteira.

## 3. Roadmap para `v14` (Cruzar 51.30+ / Top 3 — faltam ~7k tokens)

1. **`set_option autoImplicit true` + remoção de `{x : ℕ/Type}` inferíveis** nos 136 arquivos editáveis (`~−3.267` tokens, zero rebuild de `Integral.lean`).
2. **Macros `dt2`/`dt3` adicionais** para aplicações frequentes de 2–3 tokens (`p_0 g i`, `p_0 g`, `d_1 v s`, `p_4 v t`, `p_4 v`, `p_9 v s`, `B.bar O`, `hF hn S`, etc.) + compressão `dn` dos 226 `notation`s em `Integral.lean` (`~−1.500` a `−2.500` tokens).
3. **Inlining dos ~300 teoremas de uso único restantes** + limpeza de `unusedSimpArgs`/`unreachableTactic` reportados pelo linter (`~−3.000` a `−6.000` tokens).
