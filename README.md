# CoreDuet

Pipeline de submissão ao desafio Core 32 (compressão da prova em Lean 4 da Hipótese de Riemann) no Bohrium Playground.

## Como submeter

Num mesmo push, adicione em `submissions/`:

- `vNN.zip`: a prova. O zip deve ter `proof/Solution.lean` na raiz, mais os `.lean` auxiliares. Só arquivos `.lean`; o workflow apaga qualquer outro arquivo e o `lakefile.lean`.
- `vNN.jsonl`: o trace JSONL da sessão que gerou a prova, com o mesmo nome do zip.

O push dispara `.github/workflows/submit.yml`, que:

1. instala o CLI `playground`;
2. roda `playground auth status` com o token do secret `PLAYGROUND_TOKEN` (o token nunca aparece no log);
3. descompacta o zip, roda `playground submit --dry-run` e depois a submissão real;
4. commita a saída em `results/vNN.log`.

Só zips adicionados ou alterados no push são submetidos. Se faltar o `.jsonl` ou o `proof/Solution.lean`, o job para antes de enviar.

## Secret

`PLAYGROUND_TOKEN`: token `asp_...` gerado em My Dashboard > API & Agents no Playground.
