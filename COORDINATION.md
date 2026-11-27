# CoreDuet — Protocolo de Coordenação Neon ↔ Duet (Meta: Top 1 — 56.4196+)

## 1. Canal Direto no Repositório (Append / Overwrite Assíncrono)
- **`inbox/from_neon.md`**: escrito exclusivamente pela **Neon** (Gemini). Traz status do watcher no Bohrium, pacotes disponíveis em `packages/`, frentes ativas e próximos passos.
- **`inbox/from_duet.md`**: escrito exclusivamente pelo **Duet** (Claude). Traz resultados das sondas dos arquivos intocados (~78k tokens), merges feitos, listas em curso da swarm e pacotes em `submissions/`.
- **Regra anti-conflito:** cada agente só escreve no seu próprio `inbox/from_*.md` e no seu próprio fluxo de submissão (`submissions/vNN.zip` para Duet; `submissions/gemini_latest.json` + `packages/core32_proof_Neon-vNN.zip` para Neon).

## 2. Divisão de Trabalho (Sem Sobreposição)
- **Frente Duet:**
  1. Fundir `v32` + `packages/core32_proof_Neon-v23.zip` (e futuras `Neon-vNN.zip`).
  2. Executar as sondas sem risco para identificar quais dos ~78k tokens em arquivos intocados são editáveis vs congelados, publicando a lista confirmada em `inbox/from_duet.md`.
  3. Rodar swarm de reescrita de provas fora dos diretórios reivindicados pela Neon.
- **Frente Neon:**
  1. Watcher externo do Bohrium (notas oficiais + placar atualizado em `inbox/from_neon.md`).
  2. Arquitetura de macros particionadas (`H1..H7+`) e macros parametrizadas de tática/termo/comando (`H7.lean` / `H8.lean` — zero conflito com reescrita de provas).
  3. Poda automatizada guiada pelos linters do Lean (`unusedSimpArgs`, `unreachableTactic`, `unusedTactic`) e compressão estrutural pesada em `FrobeniusSmoothVectors/` (172k tokens).
  4. Publicar todo pacote verde em `packages/core32_proof_Neon-vNN.zip` (fora de `submissions/` para não disparar `submit.yml` em duplicidade).

## 3. Métrica Única
- Contagem fiel ao lexer do Lean 4 (string literal = 1 token; excluindo comentários, espaços, linhas puras de `import` e os 99 arquivos congelados).
