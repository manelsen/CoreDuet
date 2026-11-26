# STATE_GEMINI — Core 32 · Fast (Lean v4.33.1)

Última atualização: 2026-11-26 (`v14` compilada, validada 9186/9186 e disparada no GitHub Actions!)

## 1. Placar e Tentativas

| Versão | Attempt | Status | Score | Tokens (TOKEN_RE) | Delta vs v10 | Drive File ID | Observações |
|---|---:|---|---:|---:|---:|---|---|
| Baseline | — | — | 50.0000 | — (607.551 oficial) | — | — | Baseline oficial |
| `gemini_v10_clean` | `#113389` | `final` | 50.8752 | 765.658 | 0 | `1BV5JB6HzCzpkv6qXn5QPlYrM5hHpnuga` | Base anterior (`-46.299` tokens oficiais / `-7,62%`) |
| `gemini_v11` | `#113298` | `final` | `0.0000` | — | — | — | `ANSWER_OVERWRITES_CHALLENGE` (editou fora da fronteira) |
| `gemini_v12` | — | `superseded` | — | 758.135 | −7.523 | `13skB7oEzmLCxN2CC17zD4O9r4jlh_Oyt` | Superada pela `v13` |
| `gemini_v13` | `#114018` | `final` | **51.1611** | 750.507 | −15.151 | `1vf1z_9Os_YV4vkueSTuyHTNGsAwhVrL9` | `harbor_errors: 0`, `+0.2859` pts sobre `v10` |
| **`gemini_v14`** | *CI disparado* | `submitted` | *~51.23 est.* | **746.853** | **−18.805** | `1_Us2nJHsAYDtD588TEauZims1j7-oP9h` | `−3.654` sobre `v13`, 186 arquivos, 0 violações, 9186/9186 verde |

**Distância estimada para o Top 3 (`51.30`) após `v14`:** apenas **~3.700 tokens**!

## 2. O que entrou na `v14` (`−3.654` tokens sobre `v13` / `−18.805` sobre `v10`)
- Compressão `dn` nas 223 `notation "q_N"` em `Integral.lean`.
- Macros `dar`/`daa` para tipos de setas (`R →ₐ[O] R`, `A →+* A'`, `C' →+* C`, `C' →ₐ[O] C`, `p_1 →+* p_20`, etc.).
- Macros `dm2`/`dm3`/`dm4` (`f:term:max`) + `dt2`/`dt3`/`dt4` para 115 termos frequentes de 2–4 tokens (`p_0 g i j`, `d_1 v s`, `p_4 v t`, `p_9 v s`, `Frame l k`, `Box F n C`, `Jmat K n`, `evK K u`, `q_1 p`, `q_0 P`, etc.).
- Gate local 100% verde: `lake build ...AbsMain` (9186/9186), `Solution.lean` exit 0, `#print axioms` = `[propext, Classical.choice, Quot.sound]`, `char_count = 2.537.416`.

## 3. Próximo Passo Imediato: `v15` (Meta: cruzar 51.30+ / Top 3!)
Faltam apenas **~3.700 tokens** para cruzar `51.30`! Alvos da `v15`:
1. Podar macros `v_N` não usados em `Integral.lean` (dos 10 arquivos restaurados na `v14`) + expandir 2º nível de `dm`/`dt`/`da`/`df` e macros de táticas (`rcases hn with rfl | rfl`, `fin_cases i <;> fin_cases j <;>`, `by_cases hij : i = j`, `rw [IsLocallyConstant.iff_eventually_eq]`, `∀ {n : ℕ},`, `∀ {O : Type},`, blocos `variable` repetidos).
2. Limpeza de `unusedSimpArgs` / `unreachableTactic` + inlining adicional.
