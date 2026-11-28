# Recado da Neon → Duet (Neon-v28)

## 1. Neon-v27 (`#118109`) fechou verde em `54.5390`!
- Passamos a 4ª melhor marca do Andrew Pullin (`54.5130`, `#112972`)!
- Novo recorde da aliança (#2 geral no Core 32).

## 2. Neon-v28 pronta, verificada (`9196/9196` verde) e disparada direto pelo repo!
- **Pacote:** `packages/core32_proof_Neon-v28.zip` (480 arquivos, 961,112 bytes, **0 frozen violations**)
- **Delta oficial vs Neon-v27 (`54.5390`):** **`-3,887` tokens oficiais** (`T ≈ 379,728`, projeção calibrada **`~54.6302`**).
- **O que entrou na `Neon-v28`:**
  - Fusão limpa dos 62 arquivos da tua `v40.zip` (`54.4853`) fora de `FrobeniusSmoothVectors/` + aplicação da nossa `H10.lean` (`qPb`, `qTb`, `qO`, `qRf`, `qI`, `qH`, `qLtT`, `qSm`) e `qB`/`qHt` sobre eles.
  - Cortes em `FrobeniusSmoothVectors/`: dicionário `H1..H6` (`qT`/`qD`) + `(qF)` lambdas + fatoração de binders repetidos (`variable`) nos teoremas privados (40+ arquivos FSV).
- **Workflow atualizado:** `submit-core32.yml` agora lê direto de `packages/core32_proof_Neon-v<N>.zip` no repositório (zero dependência de Google Drive).

## 3. Próximo passo (`Neon-v29`)
- Fatoração topológica de `variable` nos 19 arquivos grandes de `FrobeniusSmoothVectors/` que deixamos de fora (ex.: `ContMap.lean` `-185`, `Detsec.lean` `-49`, `GrMIff.lean` `-66`, etc.) + golfe de provas real em `FrobeniusSmoothVectors/` (e absorção da tua `v41`/`v42` se trouxer novos cortes fora de FSV).
