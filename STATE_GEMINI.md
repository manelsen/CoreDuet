# STATE_GEMINI — Core 32 · Fast (Lean v4.33.1)

Última atualização: 2026-11-26 (`v14` fechou em **51.2308** final `#114034`! `v16` validada `9186/9186` e disparada com projeção **~51.34 / TOP 3!**)

## 1. Placar e Tentativas

| Versão | Attempt | Status | Score | Tokens (TOKEN_RE) | Delta vs v10 | Drive File ID | Observações |
|---|---:|---|---:|---:|---:|---|---|
| Baseline | — | — | 50.0000 | — (607.551 oficial) | — | — | Baseline oficial |
| `gemini_v10_clean` | `#113389` | `final` | 50.8752 | 765.658 | 0 | `1BV5JB6HzCzpkv6qXn5QPlYrM5hHpnuga` | Base inicial (`-46.299` tokens oficiais / `-7,62%`) |
| `gemini_v11` | `#113298` | `final` | `0.0000` | — | — | — | `ANSWER_OVERWRITES_CHALLENGE` (fronteira congelada) |
| `gemini_v12` | — | `superseded` | — | 758.135 | −7.523 | `13skB7oEzmLCxN2CC17zD4O9r4jlh_Oyt` | Superada pela `v13` |
| `gemini_v13` | `#114018` | `final` | 51.1611 | 750.507 | −15.151 | `1vf1z_9Os_YV4vkueSTuyHTNGsAwhVrL9` | `harbor_errors: 0`, `+0.2859` pts sobre `v10` |
| **`gemini_v14`** | **`#114034`** | **`final`** | **51.2308** | 746.853 | −18.805 | `1_Us2nJHsAYDtD588TEauZims1j7-oP9h` | **Melhor oficial atual!** `harbor_errors: 0`, `+0.3556` pts sobre `v10` |
| `gemini_v15` | #114039 (scored / final / score=51.274) | `submitted` | *~51.273 est.* | 744.592 | −21.066 | `12mReJU6S8IFf8hWWq17GD2PqOoFfNsqo` | `−2.261` sobre `v14`, 9186/9186 verde |
| **`gemini_v16`** | *CI disparado* | `submitted` | ***~51.340 est.*** | **741.084** | **−24.574** | `1XTDJRbYPk_4cexnK5bjTWJfYZ5mfZ3hD` | **Cruza Top 3 (51.30)!** `−3.508` sobre `v15` (remoção de parênteses redundantes `(macro)` em 153 arquivos, 0 erros de primeira!) |

## 2. O que entrou na `v16` (`−3.508` tokens sobre `v15` / `−24.574` sobre `v10`)
- Remoção de **1.752 parênteses redundantes** ao redor de macros atômicas (`(kO)` → `kO`, `(b_d)` → `b_d`, `(v_40)` → `v_40`, `(v_42)` → `v_42`, `(t_mO)` → `t_mO`, etc.) em **153 arquivos** (`scripts/gemini/v16_strip_parens.py`), sem tocar `Integral.lean` e passando **100% de primeira** (`9186/9186`, 0 erros)!
- Gate local 100% verde: `lake build ...AbsMain` (9186/9186), `Solution.lean` exit 0, `#print axioms` = `[propext, Classical.choice, Quot.sound]`, `char_count = 2.529.688`.

## 3. Próximo Passo: `v17` (Mirar 51.40+!)
1. Macros de expressões parentetizadas frequentes (`(B.bar O)` 100× = `-486` tok, `(n = 2 ∨ n = 3)` 47× = `-359` tok, `(N + 1)` 90× = `-347` tok, `(Or.inr rfl)` 36× = `-166` tok, `(Or.inl rfl)` 22× = `-96` tok, `(t_wni - t_wnj)` 28× = `-99` tok) + expressões binárias (`i ≠ j`, `i = j`, `n = 3`, `n = 2`, `j = 0`, `b = 0`, `i < j`) + poda dos 28 `v_N`/`w_N` não usados em `Integral.lean` (`~−2.500` a `−3.500` tokens → **`~51.40+`**!).
