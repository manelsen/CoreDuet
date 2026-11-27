# STATE_GEMINI — Core 32 · Fast (Lean v4.33.1)

Última atualização: 2026-11-27 (`v16` OFICIALMENTE NO TOP 3 em **51.3413** final `#114051`! `v17` validada `9186/9186` e disparada com projeção **~51.368**!)

## 1. Placar e Tentativas

| Versão | Attempt | Status | Score oficial | Tokens (`TOKEN_RE`) | Delta vs `v10` | Drive File ID | Observações |
|---|---:|---|---:|---:|---:|---|---|
| Baseline | — | — | 50.0000 | — (607.551 oficial) | — | — | Baseline oficial |
| `gemini_v10_clean` | `#113389` | `final` | 50.8752 | 765.658 | 0 | `1BV5JB6HzCzpkv6qXn5QPlYrM5hHpnuga` | Base inicial (`-46.299` tokens oficiais / `-7,62%`) |
| `gemini_v11` | `#113298` | `final` | `0.0000` | — | — | — | `ANSWER_OVERWRITES_CHALLENGE` (fronteira congelada) |
| `gemini_v13` | `#114018` | `final` | 51.1611 | 750.507 | −15.151 | `1vf1z_9Os_YV4vkueSTuyHTNGsAwhVrL9` | `harbor_errors: 0` |
| `gemini_v14` | `#114034` | `final` | 51.2308 | 746.853 | −18.805 | `1_Us2nJHsAYDtD588TEauZims1j7-oP9h` | `harbor_errors: 0` |
| `gemini_v15` | `#114039` | `final` | 51.2740 | 744.592 | −21.066 | `12mReJU6S8IFf8hWWq17GD2PqOoFfNsqo` | `harbor_errors: 0` |
| **`gemini_v16`** | **`#114051`** | **`final`** | **51.3413** | 741.084 | −24.574 | `1XTDJRbYPk_4cexnK5bjTWJfYZ5mfZ3hD` | **TOP 3 OFICIAL!** `+0.4661` pts sobre `v10`, `harbor_errors: 0` |
| **`gemini_v17`** | *CI disparado* | `submitted` | ***~51.368 est.*** | **739.679** | **−25.979** | `1Pd8Ks2VNJfP-kmtna_vXQ3yQRri_FGI5` | `−1.405` sobre `v16` (0 erros de primeira em `9186/9186`!) |

## 2. O que entrou na `v17` (`−1.405` tokens sobre `v16` / `−25.979` sobre `v10`)
- Poda de 28 macros `v_N`/`w_N` não utilizados em `Integral.lean`.
- Macros de expressões parentetizadas e binárias (`e_Np1p`, `e_n23p`, `e_inrr`, `e_inlr`, `e_f3z2`, `e_wnijp`, `e_Srpsi`, `e_Srr`, `e_ieqj`, `e_inej`, `e_iltj`, `e_jlti`, `e_gp1`, `e_st`, `e_gh`, etc.) com fronteiras estritas de baixa precedência — compilou **100% de primeira** (`9186/9186`, 0 erros).
- Gate local 100% verde: `lake build ...AbsMain` (`9186/9186`), `Solution.lean` exit 0, `#print axioms` = `[propext, Classical.choice, Quot.sound]`, `char_count = 2.529.653`.

## 3. Próxima Onda (`v18+` — Rumo ao Top 1!)
- Limpeza automática de `unusedSimpArgs` / `unreachableTactic` nos arquivos editáveis + remoção de novos parênteses redundantes `(e_*)` + inlining em escala dos ~300 teoremas privados de uso único restantes (~28k tokens de cabeçalho ainda disponíveis!) + hoisting de `variable` / macros de comando para blocos `variable` repetidos.
