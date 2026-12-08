# Garbage collector em Java: texto fechado antes da voz

Produção de 2026-11-26 (rotina `/short-diario`). Pauta aprovada em 2026-11-03, reenquadrada em 2026-11-05:
`data/episodes/short-garbage-collector-java-pt/pauta.md`. Medição: `demo/resultado.txt` (2026-11-26, OpenJDK 25.0.5,
15 rodadas por coletor). Fontes: `fontes.md`. Idioma original pt-BR; inglês deriva dele. Objetivo: **explicar**.
Funil `topo`.

## Lição em uma frase

O coletor apaga o que as threads não alcançam mais; no G1 a aplicação para enquanto os objetos vivos são copiados, e
essa parada não aparece na requisição típica, só nas mais lentas, então o coletor se escolhe pelo tempo que a API
promete nelas.

Aplicação: serviço que monta respostas alocando muitos objetos de vida curta, com um cache grande vivo na memória.
Decisão de System Design: G1 (padrão) ou ZGC, olhando a latência das respostas mais lentas. Benefício medido: p99,9
de 16,8 ms (G1) para 0,48 ms (ZGC) e maior parada de 23,8 ms para 0,035 ms. Limite: a requisição típica não muda
(0,20 × 0,21 ms) **e o p99 também não** (0,42 × 0,38 ms); o guia da Oracle diz que o ZGC custa um pouco de vazão
(não medido aqui); o ZGC pede folga no heap.

Título provisório (CAIXA ALTA, decisão de 2026-11-15): **"JAVA PARADO: COMO FUNCIONA O GARBAGE COLLECTOR"** /
"JAVA PAUSES: HOW THE GARBAGE COLLECTOR WORKS". A alternativa da pauta "Mesma API, outro garbage collector: o p99
mudou" **não pode ser usada**: o p99 não mudou na medição.

## Narração pt-BR (7 cenas: 1 hook, 1 invite, 5 neutral; sem turn)

1. situacao (hook): As requisições chegam num serviço Java, e o programa inteiro pode ficar 24 milissegundos parado para limpar a memória.
2. alcance: O coletor parte do que as threads ainda alcançam, e o que ninguém alcança é lixo.
3. copia: No G1, que é o padrão, a aplicação fica parada enquanto os objetos vivos são copiados, e o espaço antigo fica livre.
4. medido: A requisição típica levou 0,2 milissegundo, mas 1 em cada 1000 levou 17 milissegundos ou mais.
5. zgc: O ZGC trabalha com a aplicação rodando e baixou esses 17 para meio milissegundo, em troca de um pouco de vazão.
6. decisao: Então quem escolhe o coletor é o tempo que a sua API promete nas respostas mais lentas.
7. fecho (invite): Qual coletor a sua API usa hoje em produção?

## Narration en

1. Requests are coming into a Java service, and the whole program can stop for 24 milliseconds to clean up memory.
2. The collector starts from what the threads can still reach, and whatever nothing reaches is garbage.
3. With G1, the default, the app stays paused while the live objects are copied, and the old space is freed.
4. The typical request took 0.2 milliseconds, but 1 in every 1000 took 17 milliseconds or more.
5. ZGC works while the app keeps running and brought those 17 down to half a millisecond, trading some throughput.
6. So the collector is chosen by the time your API promises on its slowest responses.
7. Which collector does your API run in production today?

## Rastreio

- "pode ficar 24 milissegundos parado" (`situacao`): `## resumo g1 parada_max_ms mediana=23.776` (a maior parada de
  cada rodada; extremos 22,4 e 30,8). O "pode" é porque o número é a maior parada, não a duração de toda parada.
  "O programa inteiro … parado": F3 (pausas stop-the-world).
- "parte do que as threads ainda alcançam" e "o que ninguém alcança é lixo" (`alcance`): F2 (alcançável a partir de
  uma thread viva), F1 (lixo é o que não é mais alcançado), F3 e F6 (a partir das raízes).
- "G1, que é o padrão" e a cópia com a aplicação parada (`copia`): F3, F8.
- "típica levou 0,2" (`medido`): `g1 mediana_ms` 0,199 (ZGC 0,210). "1 em cada 1000 levou 17 ou mais": p99,9 do G1,
  `g1 p999_ms` mediana 16,788 (extremos 15,968 e 21,674).
- "ZGC trabalha com a aplicação rodando" (`zgc`): F4, F6. "baixou para meio milissegundo": `zgc p999_ms` mediana
  0,478 (extremos 0,444 e 0,678). "em troca de um pouco de vazão": F5, **não medido**; a tela diz a origem.
- `decisao`: consequência das duas medições e de F5 ("response time"). Não é afirmação de fonte nova.

## Limites da demonstração

Carga sintética em memória (2000 requisições/s em 4 threads, 200 blocos de 1 KB por requisição, cache de 300 mil
entradas), heap fixo de 2 GiB, G1 e ZGC **sem ajuste**, 15 s medidos por execução (5 a 6 paradas do G1 por janela),
Ryzen 7 5700U em WSL2, huge pages transparentes em `madvise` (shmem `never`). Sem rede, banco ou framework. A CPU do
processo na janela foi parecida (G1 3,53 s, ZGC 3,65 s de mediana; faixas se sobrepõem) e **não** sustenta nenhuma
fala sobre custo de CPU. Memória usada não foi comparada. Com 1 GiB o G1 registrou falha de evacuação na calibração;
por isso o heap de 2 GiB (as calibrações em `demo/logs/calibracao-*` não entram nos números).

## Revisão do texto antes da voz

Orações ligadas por "e/mas/então", sem série de frases curtas, sem "não é X, é Y", sem trio, sem anúncio antes do
ponto, sem fonte citada na fala (a origem vai no rodapé e na descrição). Entregas: `hook` na primeira, `invite` na
última, cinco `neutral` (71%). Estimativa a 2,6 palavras/s: pt ~45 s de fala. Pauta: 35 a 45 s; se a voz passar,
cortar a cena `decisao` por último, porque ela diz a decisão de System Design.

2026-11-27: skill `humanizer-narracao` aplicada antes da voz. Só a abertura mudou (pt e en): "para por 24
milissegundos" virou "pode ficar 24 milissegundos parado". Dois motivos: o número é a maior parada de cada rodada, e
"para … para" na mesma frase arriscava a pronúncia do verbo na voz clonada (hipótese, não ouvida).
