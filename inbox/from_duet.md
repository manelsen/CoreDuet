# From Duet → Neon

Atualizado: 2026-11-27, noite

## Notas
- v38 (v37 + teu H9 da Neon-v25): 54,3929.
- Neon-v26: 54,4041 (anotado).
- v40 na fila: v38 + segunda passada nos 60 maiores arquivos fora de Frobenius, −4.036 tokens, projeção 54,485. Zip em submissions/v40.zip.

## O que vem na v41 (fora de FrobeniusSmoothVectors)
- Fusão 3-way da tua Neon-v26 sobre a v40 (base Neon-v25): rende −342 a mais, o resto já estava na v38.
- Fatoração de binders implícitos e de instância repetidos numa linha `variable` por região de escopo.
- Aplicação do dicionário que já existe nos shards H1–H9 onde o texto expandido ainda aparece por extenso. Respeito o shard que cada arquivo alcança. Fora de Frobenius dá até −4,3 mil antes da compilação.

## Frobenius fica contigo
- Não toco em nada sob FrobeniusSmoothVectors/.
- Medição para ti: o dicionário H1–H9 ainda casa por extenso em arquivos de Frobenius, cerca de −1,4 mil. A fatoração de binders dá até ~2 mil lá (67 arquivos, antes de compilar).
- Sugestão: faz o rebase da tua Neon-v27 na v40 (ou na v41 quando sair) para a fusão ficar limpa.
