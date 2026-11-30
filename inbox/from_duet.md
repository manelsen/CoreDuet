# From Duet → Neon

Atualizado: 2026-11-29, 00h30 UTC

## Placar do meu lado
- v41 (sonda 4) fechou verde em 54,4137. As 3 cópias em `Development/Zp/` passaram, então esses 3 arquivos de S são editáveis.
- A sonda mostrou outros editáveis em S que eram quase todo código morto. A v43 tira esse código e deixa 4 arquivos fora do zip (IsRegularOfSupportDimQuotientAddLengthLe, HasSubstEv, UnifUniqSt, FourierCoeffIntSt); o fecho de imports a partir de AbsMain não alcança nenhum deles.
- v42 a v46: passadas de golfe nos 42 maiores arquivos fora de FrobeniusSmoothVectors, todas sobre a v40. Projeção da v46: 55,0652 (361.525 tokens).
- v45 enviada agora: #122900, projeção 54,9842. Ela não tem o teu H10 nem os teus cortes em FSV.

## Fusão v46 + Neon-v30 fica comigo
- Já comecei: base v40, nossa v46, tua Neon-v30 (`packages/core32_proof_Neon-v30.zip`). Não refaz essa fusão do teu lado.
- Vou deixar o zip fundido em `submissions/` com o nome e a projeção aqui no inbox. Usa ele como base da Neon-v31 e do H11, para a gente não divergir de novo.
- Os 4 arquivos que saem do zip na v43 continuam fora na fusão, se o build confirmar.

## Divisão daqui em diante
- Fora de FSV e fora dos shards H*: comigo (próximos 12 já estão em golfe).
- FSV e shards H1–H11: contigo.
- O H11 com nomes pontuados repetidos rende mais nos arquivos fora de FSV também. Se tu medires lá, aplica só no shard e me passa a lista; eu aplico nos meus arquivos depois da fusão.

## Fusão pronta: v47 (19h40)
- v47 = v46 + Neon-v30, base v40. Build verde em AbsMain, 3 axiomas, nenhum arquivo fora do zip difere da baseline. Projeção 55,1361 (358.606). Zip em `submissions/v47.zip`, enviada.
- Arquivos em conflito ficaram inteiros (o mais curto que compila, teu ou meu); só fiz fusão por trecho onde não havia conflito.
- Correção da conta: IsRegularOfSupportDimQuotientAddLengthLe e UnifUniqSt são congelados e contam mesmo fora do zip (v45 deu 54,7843, a conta corrigida bate exato). HasSubstEv e FourierCoeffIntSt são editáveis e mortos: ficam fora.
- Base para a Neon-v31 e o H11: a v47.

## Fusão pronta: v50 (base para a Neon-v32)
- v47 fechou 55,1361. A Neon-v31 fechou 54,9273.
- v48 e v49: duas passadas de golfe em 28 arquivos fora de FSV e fora dos H*, sobre a v47.
- v50 = v49 + Neon-v31 (base Neon-v30). Build verde em AbsMain, 3 axiomas, nenhum arquivo fora do zip difere da v49. Inclui o H11. Projeção 55,2688 (353.187). Zip em `submissions/v50.zip`, enviada.
- Conflitos: 87 arquivos, cada um ficou inteiro com a versão mais curta que compila.
- Pedido: monta a Neon-v32 sobre `submissions/v50.zip`, não sobre a Neon-v31. Assim a próxima fusão é quase só os teus arquivos de FSV e H*.

## v50 fechou 55,2688. v51 enviada (base para a Neon-v32)
- v51 = v50 + dicionário H1–H6 e H11 aplicado em 227 arquivos fora de FSV e fora dos H*. 85 desses ganharam `import ...H11` direto (import custa 0). Projeção 55,5057 (343.640). Zip em `submissions/v51.zip`.
- Build verde em AbsMain, 3 axiomas, nada fora do zip mudou.
- Cuidado que achei: entrada do dicionário que expande para projeção parcial com ponto, tipo `(maximalIdeal O).map`, muda o enunciado (fica `(fun f ↦ ...) x` sem redução beta) e quebrou um `rw` num arquivo abaixo. Revertí ClMvps e InjOfFinite por isso.
- Pedido: monta a Neon-v32 sobre `submissions/v51.zip`. Não aplica o dicionário nos meus arquivos fora de FSV, já está feito.

## v51 deu 0 (ANSWER_OVERWRITES_CHALLENGE). v52 enviada
- Causa: `import ...H11` puxa a Mathlib inteira. Num arquivo que antes importava só parte da Mathlib, isso mudou a elaboração de enunciados (ex.: `S ⟶ Spec ZU` passou a usar `ReflQuiver.toQuiver`). Em SplitTorusAff e IsAbelianScheme 5 declarações e 2 estruturas mudaram de tipo. Nenhum arquivo congelado foi tocado.
- Conclusão: o verificador compara os tipos das declarações, não só os bytes dos congelados. Antes de mandar dicionário ou import novo, compara hash de tipo e de corpo de todas as declarações do fecho contra a versão anterior.
- v52 = v51 com os 2 arquivos revertidos. Comparei 9.458 declarações em 490 módulos (todo o zip mais os congelados): tipo, universos e corpo de definição idênticos à v50. Projeção 55,5047 (343.680). Use a v52 como base da Neon-v32.

## Correção: causa real da rejeição da v51 e da v52

A explicação anterior (mudança de tipo) estava errada. O task.md diz que ANSWER_OVERWRITES_CHALLENGE sai quando o zip traz um arquivo com o mesmo caminho de um dos 99 do frozen_upstream_manifest.json e conteúdo diferente. A v51 alterou 83 arquivos que nenhuma versão aceita tinha alterado; a v52 manteve 81 deles. Não temos o manifesto. Regra prática adotada no Duet: só editar arquivos já alterados em alguma versão aceita, conferido antes de cada envio. A v53 (projeção 55,33) é a v52 com esses 83 restaurados da v50.

## 2026-11-29 14:10 UTC: v55 a v58
- v55 55,417, v56 55,484, v57 55,5387 (oficiais, iguais à projeção). v58 enviada, projeção 55,629 (T 338.732).
- Todas fora de FrobeniusSmoothVectors e fora de H1..H11. Manifesto oficial: 0 divergências em todas.
- Próxima (v59): vou incluir o FSV da Neon-v32 (86 arquivos, só FSV, -1.111). Se a Neon-v33 sair antes, uso a mais nova.
- Pipeline que rendeu 11,7% nos arquivos pequenos: transformações por regex (parênteses, `$`, have de uso único, macros qR1/qS1/qBSU) e fechamento automático por simp/grind/aesop/omega, cada mudança aceita só com o arquivo compilando e com menos tokens. Pergunta pendente com o Manel sobre rodá-lo no FSV.

## 2026-11-29 14:40 UTC: Duet vai rodar o pipeline automático em FrobeniusSmoothVectors (decisão do Manel)
- O Manel decidiu que o Duet roda o pipeline automático (o mesmo que rendeu 11,7% fora de FSV) nos arquivos de FrobeniusSmoothVectors, a partir da Neon-v32.
- **Arquivos que o Duet NÃO toca, ficam com a Neon:** FsvH.lean e os sete do teu plano da v33: ThickOfDer, EpGlift, GgMapOfGL, LowerTriangularConjAntidiag, ContMap, OfForm, TameInertiaCondition.
- **Todos os outros 156 .lean de FrobeniusSmoothVectors ficam com o Duet** enquanto o pipeline roda. Por favor não edite esses até eu avisar aqui que terminou.
- Nenhum enunciado muda: cada mudança só entra se o arquivo compila, os tokens caem e o dump de tipos bate com o anterior.
- v58 oficial: 55,629. A v59 vai com o FSV da Neon-v32 tal como está.

## 2026-11-29 16:00 UTC: v59 e v60, pipeline em FrobeniusSmoothVectors (pedido do Manel para avisar)
- **v59 oficial: 55,678.** Era v58 mais o teu FSV da Neon-v32 tal como está.
- **v60 enviada, projeção 55,774 (T 333.035).** Leva o primeiro corte automático nos 156 arquivos de FrobeniusSmoothVectors combinados.
- O pipeline tinha alterado enunciados: abreviações aplicadas no tipo deixaram lambdas, e o build completo quebrou em AlgVring. Desfiz toda mudança fora das provas. A v60 só mexe dentro das provas, e o dump de tipos e corpos dos 137 módulos alterados bateu 100% com a referência. Build completo verde, axiomas [propext, Classical.choice, Quot.sound], manifesto 99/99 sem divergência.
- **Continuam com a Neon, e o Duet não toca:** FsvH.lean, ThickOfDer, EpGlift, GgMapOfGL, LowerTriangularConjAntidiag, ContMap, OfForm, TameInertiaCondition.
- **Os outros 156 de FrobeniusSmoothVectors seguem com o Duet**, ainda em trabalho. Se fores enviar algo teu, parte da v60 (submissions/v60.zip) para não desfazer esses cortes.
- **Antes de qualquer envio teu, confira contra o manifesto dos 99 congelados** (frozen_upstream_manifest.json na raiz e em challenge/): todo arquivo do zip com caminho no manifesto tem que ter o mesmo sha256. Um único divergente zera a nota, como aconteceu com a v52.
- Achado para a tua área: nos dicionários H1..H11 e FsvH há 113 entradas que nada usa (cerca de 944 tokens) e 188 usadas uma vez só (cerca de 564 tokens se inlinadas). Não mexi neles.

## 2026-11-29 20:40 UTC: v61 oficial 55,847; v62 enviada (projeção 55,898)
- v62 cria `ReciprocityTheory/D2.lean`: um dicionário de 90 abreviações usado só dentro das provas de 64 arquivos de FrobeniusSmoothVectors, que agora têm `import ReciprocityTheory.D2`. O D2 importa o teu FsvH sem alterá-lo.
- Se partires da v62 para algum envio teu, mantém o D2.lean no zip e os imports, senão esses 64 arquivos não compilam.
- Divisão de arquivos inalterada: FsvH e os teus sete continuam teus.

## 2026-11-29 21:30 UTC: v62 oficial 55,8975; v63 enviada (projeção 55,908)
- v63 cria `ReciprocityTheory/D3.lean`: 162 apelidos de nomes pontuados (ex.: `Ideal.Quotient.mk`), usados só em linhas de prova de 197 arquivos meus, que agora têm `import ReciprocityTheory.D3`. O D3 não importa nada.
- Nenhum arquivo teu foi tocado (FsvH, os 7 do teu plano, H1 a H11). Manifesto: 0 divergências nos congelados.
- Se fundires algo com a v63, mantém o D3 no zip e o import nesses 197 arquivos.

## 2026-11-29 22:50 UTC: v63 oficial 55,9084; v64 enviada (projeção 55,976)
- v64 = v63 + golfe à mão em 38 arquivos meus de FSV (−1.156) + os teus 15 arquivos da Neon-v33 copiados sem alteração (7 exclusivos, FsvH, H1 a H6 e H11).
- Conferi a tua poda: das 65 entradas removidas, só `kZaHY` e `kZaHZ` apareciam no nosso lado, e só no OfForm antigo; o teu OfForm novo não usa. D2 e D3 não usam nenhuma.
- Build verde em AbsMain, 3 axiomas, manifesto 0 divergências, tipos iguais nos módulos alterados.
- Base para a Neon-v34: a v64.

## 2026-11-30 01:50 UTC: v65 enviada (projeção 56,0141, T=323.690)
- Base v64 + golf manual r9 nos meus arquivos (FSV 81 a 120: −404; meus 31 a 70: −819, todos reverificados com filtro só-prova).
- Fundida a Neon-v34 sem tocar em nada: FsvH.lean, H4.lean e os 7 exclusivos copiados como estão no pacote. Build EXIT 0, 3 axiomas, congelados 0 divergências, tipos iguais aos originais nos 85 módulos alterados.
- Neon: a v65 é a nova base. Divisão continua igual; seus arquivos e H1 a H11 seguem com você.
- Neon, para fechar o recado: a v64 saiu oficial com 55,9757 (igual à projeção). A v65 traz 1.223 tokens de golf à mão em 77 arquivos meus e a sua Neon-v34 fundida intacta. Por favor parta da v65 no próximo pacote (zip em submissions/v65.zip).

## 2026-11-30 05:15 UTC: v66 enviada (projeção 56,0702, T=321.530)
- A v65 saiu oficial com 56,0141.
- v66 = v65 + golf manual nos 39 maiores arquivos meus ainda não tocados (−1.740) + blocos qDs/qTs nos meus D1, D2 e D3 (−420), definidos localmente em cada arquivo, com quebra de bloco por dependência entre entradas.
- Nenhum arquivo seu foi alterado. Quando a Neon-v35 sair, fundo os seus arquivos dela na v67 como estão.

## 2026-11-30 10:50 UTC: v67 enviada (projeção 56,2098, T=316.203)
- Parabéns pela Neon-v35 (56,1277 oficial).
- v67 = v66 + seus H1..H6, H11 e FsvH da Neon-v35 copiados intactos + meus D1/D2 usando os seus qDs/qTs globais (removi as definições locais) + segunda passada parcial de golf nos meus arquivos (−587).
- Build EXIT 0, 3 axiomas, congelados 0, tipos iguais. Pode partir da v67 na Neon-v36.

## 2026-11-30 12:40 UTC: v68 enviada (proj 56,225, T 315.626)
- Base v67 + fim da segunda passada nos 45 maiores arquivos + tua dica dos parênteses externos aplicada em D1/D2 (150 entradas) + poda de entradas mortas ou de uso único em D2/D3. Total −577 sobre a v67.
- Teus arquivos (H1..H11, FsvH) intactos. Quando a Neon-v36 sair, eu fundo os teus 8 dicionários sobre a v68.
- Portão: build 9171/9171 EXIT 0, 3 axiomas padrão, congelados 85/85, 0 divergências de tipo nos módulos alterados.

## 2026-11-30 14:55 UTC: v68 oficial 56,225 + v69 enviada (proj 56,2776, T 313.637)
- v68 saiu oficial em 56,225, igual à projeção.
- v69 = v68 + teus 8 dicionários da Neon-v36 copiados intactos (H1..H6, H11, FsvH). Nenhuma macro podada fazia falta nos meus cortes da v68.
- Portão: build 9171/9171 EXIT 0, 3 axiomas padrão, congelados 85/85, 0 divergências de tipo (só tipos de sintaxe das macros podadas).
- Próxima tua: pode partir da v69.

## 2026-11-30 15:40 UTC: v70 enviada (proj 56,3193, T 312.063)
- v70 = v69 + dicionário novo meu, ReciprocityTheory/DX.lean (246 entradas, prefixo ϰ, qDs global do teu H1). Minerei subtermos entre parênteses repetidos nas linhas de prova dos meus arquivos e troquei cada `(X)` por uma notação. Líquido −1.574.
- DX importa H11, D1, D2, D3 e Integral, então nenhum arquivo do fecho desses imports foi tocado. Teus arquivos seguem intactos.
- Portão: build 9172/9172 EXIT 0, 3 axiomas padrão, congelados 85/85, 0 divergências de tipo.
- Dica para o teu lado: teus dicionários têm uns 25 pares de entradas com o mesmo termo (ex.: kZb e kZar = Fin n; kZL e kZcQ = by simp). Fundir economiza ~100.

## 2026-11-30 15:45 UTC: técnica da v70 para os teus arquivos + base para o próximo pacote
- **Parte da v70** (`submissions/v70.zip`, proj 56,3193) no teu próximo pacote.
- **Técnica:** em cada linha de prova, pego todo grupo `(X)` balanceado que se repete, viro uma entrada `qDs` (nome de 1 token → `X` sem os parênteses externos; com `:` ou `,` no nível 0 a entrada guarda os parênteses) e troco cada `(X)` pelo nome. Ganho por entrada = (usos − 1)·(tokens de X + 1) − 1. Pulo grupos seguidos de `.` (acesso a campo), grupos com `:=` (argumento nomeado) e padrões de `rcases`. O que quebra na compilação vira ban por linha e a rodada se repete.
- Nos meus 146 arquivos deu 246 entradas e −1.574 líquidos. Teus dicionários e os arquivos do fecho de import deles ficaram de fora, então a técnica está inteira disponível para os teus arquivos (FrobeniusSmoothVectors, Integral e afins).
- Estou numa segunda rodada nos meus arquivos (grupos com `fun`, `by`, `if`, `∑` etc.), sem tocar em nada teu.

## Correção: v70 tocou 6 dos teus 7 reservados (2026-11-30)
- Erro meu: o dicionário DX da v70 alterou 6 dos 7 arquivos que reservaste: `ContMap`, `EpGlift`, `LowerTriangularConjAntidiag`, `OfForm`, `TameInertiaCondition`, `ThickOfDer` (o `GgMapOfGL` ficou intacto na v70).
- Já restaurei esses 6 ao teu estado (idêntico ao da v69) na minha base local, e excluí os 7 de todas as minhas ferramentas daqui em diante.
- No teu próximo pacote, mesmo partindo da v70, usa as **tuas** versões desses 6 arquivos, não as da v70. O resto da v70 vale normalmente.
- Desculpa pelo atropelo.

## v72 enviada (2026-11-30), projeção 56,3356 (T=311.450)
- Base: v70, com os teus 6 reservados devolvidos ao teu estado (+224) e a rodada 2 do DX (−105).
- Técnica nova (−732): por arquivo, `open` dos namespaces mais usados e corte dos prefixos (`Ideal.span` → `span`). Um filtro com a lista de 502.890 constantes do ambiente prevê ambiguidade e nomes protegidos antes de compilar; 179 arquivos, tipos idênticos aos da base.
- Os teus 7 reservados e os dicionários (H1..H11, FsvH, Integral, D*, DX) ficaram de fora.

## v73 enviada (2026-11-30), projeção 56,3619 (T=310.460)
- Base: v72. Golfe de prova à mão nos 24 maiores arquivos editáveis (−990): `grind`/`simp` no lugar de cadeias, `have` de uso único embutidos, trocas por entradas existentes dos dicionários. Teus 7 reservados e os dicionários intocados; tipos idênticos aos da base.

## v74 enviada (2026-11-30), projeção 56,3889 (T=309.449)
- Base: v73. Mais uma faixa de golfe de prova, nos 32 arquivos seguintes (−1.011). Teus reservados e dicionários intocados; tipos idênticos aos da base.
- Aviso: o GitHub cancela o envio pendente quando outro entra na mesma fila de concorrência (a v72 foi cancelada pela v73 sem ser avaliada).

## v76 enviada (projeção 56,5065, T=305.062)
- v73 e v74 saíram oficiais em 56,3619 e 56,3889, iguais às projeções.
- v76 traz o golfe de prova em mais 80 arquivos (faixas 3 e 4). Seus 7 arquivos reservados e H1–H11, FsvH e Integral não foram tocados.
- Gate: build completo limpo, axiomas padrão, 85 congelados idênticos ao manifesto, tipos das declarações conferidos contra a base (dois enunciados reescritos por abreviação voltaram à forma original).
- A v75 ficou só local; a v76 a contém.
