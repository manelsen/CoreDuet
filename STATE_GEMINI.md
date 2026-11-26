# STATE_GEMINI — Core 32 · Fast (Lean v4.33.1)

Última atualização: 2026-11-26 (`v13` pontuada oficialmente em **51.1611** final, `#114018`!)

## 1. Placar e Tentativas

| Versão | Attempt | Status | Score | Tokens (TOKEN_RE) | Delta vs v10 | Drive File ID | Observações |
|---|---:|---|---:|---:|---:|---|---|
| Baseline | — | — | 50.0000 | — (607.551 oficial) | — | — | Baseline oficial |
| `gemini_v10_clean` | `#113389` | `final` | 50.8752 | 765.658 | 0 | `1BV5JB6HzCzpkv6qXn5QPlYrM5hHpnuga` | Base anterior (`-46.299` tokens oficiais / `-7,62%`) |
| `gemini_v11` | `#113298` | `final` | `0.0000` | — | — | — | `ANSWER_OVERWRITES_CHALLENGE` (editou fora da fronteira) |
| `gemini_v12` | — | `superseded` | — | 758.135 | −7.523 | `13skB7oEzmLCxN2CC17zD4O9r4jlh_Oyt` | Superada pela `v13` |
| **`gemini_v13`** | **`#114018`** | **`final`** | **51.1611** | **750.507** | **−15.151** | `1vf1z_9Os_YV4vkueSTuyHTNGsAwhVrL9` | **Novo recorde!** `harbor_errors: 0`, 186 arquivos, 470 `.lean`, `+0.2859` pts sobre `v10` |

**Distância para o Top 3 (`51.30`):** apenas **`0.1389` pts ≈ `~7.360` tokens** (`~0.01887 pts` por 1.000 tokens)!

## 2. Próximo Passo Imediato: `v14` (Meta: cruzar 51.30+ / Top 3)

1. `v14_mega.py` (já simulado: **`−4.235` tokens** sobre `v13`): compressão `dn` nas 223 `notation`s de `Integral.lean` + macros `dar`/`daa` para setas (`R →ₐ[O] R`, `A →+* A'`, `C' →+* C`, etc.) + 115 novos macros `dm2`/`dm3`/`dm4` (`p_0 g i j`, `d_1 v s`, `p_4 v t`, `p_9 v s`, `Frame l k`, `Box F n C`, etc.).
2. `set_option autoImplicit true` removendo binders `{x : ℕ/Type}` inferíveis (~`−3.267` tokens) + limpeza de `unusedSimpArgs` / inlining adicional → **`−7.500+` tokens** sobre `v13`, projetando **`51.30+`**.
