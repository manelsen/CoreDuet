# STATE_GEMINI — Core 32 · Fast (Lean v4.33.1)

Última atualização: 2026-11-26 (`v15` validada 9186/9186 e disparada no GitHub Actions — a ~1.440 tokens do Top 3!)

## 1. Placar e Tentativas

| Versão | Attempt | Status | Score | Tokens (TOKEN_RE) | Delta vs v10 | Drive File ID | Observações |
|---|---:|---|---:|---:|---:|---|---|
| Baseline | — | — | 50.0000 | — (607.551 oficial) | — | — | Baseline oficial |
| `gemini_v10_clean` | `#113389` | `final` | 50.8752 | 765.658 | 0 | `1BV5JB6HzCzpkv6qXn5QPlYrM5hHpnuga` | Base inicial (`-46.299` tokens oficiais / `-7,62%`) |
| `gemini_v11` | `#113298` | `final` | `0.0000` | — | — | — | `ANSWER_OVERWRITES_CHALLENGE` (fronteira congelada) |
| `gemini_v12` | — | `superseded` | — | 758.135 | −7.523 | `13skB7oEzmLCxN2CC17zD4O9r4jlh_Oyt` | Superada pela `v13` |
| `gemini_v13` | `#114018` | `final` | **51.1611** | 750.507 | −15.151 | `1vf1z_9Os_YV4vkueSTuyHTNGsAwhVrL9` | `harbor_errors: 0`, `+0.2859` pts sobre `v10` |
| `gemini_v14` | `#114034` | `queued` | *~51.23 est.* | 746.853 | −18.805 | `1_Us2nJHsAYDtD588TEauZims1j7-oP9h` | `−3.654` sobre `v13`, 9186/9186 verde |
| **`gemini_v15`** | *CI disparado* | `submitted` | *~51.273 est.* | **744.592** | **−21.066** | `12mReJU6S8IFf8hWWq17GD2PqOoFfNsqo` | `−2.261` sobre `v14`, 186 arquivos, 0 violações, 9186/9186 verde |

**Distância estimada para o Top 3 (`51.30`) após `v15`:** apenas **~1.440 tokens**!

## 2. O que entrou na `v15` (`−2.261` tokens sobre `v14` / `−21.066` sobre `v10`)
- Macros de prefixo quantificador (`q_C0n`, `q_C0n2`, `q_C0`, `q_nN`, `q_Ol`, `q_xL`, `q_ACG`, `q_xId`, `q_gij3`, `q_ij3`, `q_ijn`, `q_in`, `q_i3`, `q_CC`, `q_CR`, `q_FK` — 142 substituições = `−1.375` tokens).
- 2ª onda de macros `dm2`/`dm3`/`dt2`/`dt3` para pares e triplas de termos seguros (após limpeza de macros com cabeça de 1 letra/tática).
- Gate local 100% verde: `lake build ...AbsMain` (9186/9186), `Solution.lean` exit 0, `#print axioms` = `[propext, Classical.choice, Quot.sound]`, `char_count = 2.533.192`.

## 3. Próximo Passo: `v16` (Cruzar 51.30+ / Top 3!)
Faltam apenas **~1.440 tokens**:
1. Podar os ~20 macros `v_N`/`w_N` que ficaram sem uso em `Integral.lean` após reversões (`~−250` tok).
2. Macros de comando para blocos `variable` repetidos e `namespace`/`end UpperTheory.V.Pr` (`~−500` tok) + macros de táticas exatas + limpeza de `unusedSimpArgs` / inlining adicional (`~−1.500` a `−2.500` tok).
