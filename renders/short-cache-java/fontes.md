# Fontes do Short "Cache em Java: o acerto que poupa o banco e a avalanche quando ele expira" (produção de 2026-11-18)

Conferência feita em 2026-11-18 por leitura direta das páginas (HTTP 200; texto em inglês citado literalmente; a
marcação do HTML foi removida em `fontes/chm.txt` e `fontes/cf.txt`). Nada aqui vem de memória.

## Fontes fichadas

1. **Javadoc de `java.util.concurrent.ConcurrentHashMap`, Java SE 25** (cópia em `fontes/chm.html` e `fontes/chm.txt`)
   https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html
   - `computeIfAbsent`: "If the specified key is not already associated with a value, attempts to compute its value using the given mapping function and enters it into this map unless null. The entire method invocation is performed atomically. The supplied function is invoked exactly once per invocation of this method if the key is absent, else not at all. Some attempted update operations on this map by other threads may be blocked while computation is in progress, so the computation should be short and simple."
   - `compute` (usado na demo): "The entire method invocation is performed atomically." e "Some attempted update operations on this map by other threads may be blocked while computation is in progress, so the computation should be short and simple." (mesma garantia de atomicidade por chave; a demo guarda **o `CompletableFuture` da recarga** dentro do `compute`, de modo que o mapa só decide quem cria a recarga e a espera acontece fora do mapa).
   - Uso no Short: o mapa concorrente decide, de forma atômica, **quem** inicia a recarga de uma chave; quem chega depois recebe a mesma recarga. A página **não diz** nada sobre cache de páginas, validade, expiração ou banco: isso é a demo.

2. **Javadoc de `java.util.concurrent.CompletableFuture`, Java SE 25** (cópia em `fontes/cf.html` e `fontes/cf.txt`)
   https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html
   - `join()`: "Returns the result value when complete, or throws an unchecked exception if completed exceptionally."
   - `supplyAsync`: roda a carga de forma assíncrona e devolve um `CompletableFuture` com o resultado.
   - Uso no Short: várias requisições podem esperar (`join`) o resultado da **mesma** recarga em andamento.

## Medição própria (não é fonte externa)

- `demo/Demo.java` e `demo/resultado.txt` (2026-11-18, OpenJDK 25.0.5, Ryzen 7 5700U, WSL2; 1000 requisições
  simultâneas da mesma página em virtual threads; **banco simulado**: 50 conexões (`Semaphore`) e 50 ms por consulta
  (`Thread.sleep`); validade do cache 300 ms nos modos de expiração e 60 s em `com-cache`; 15 rodadas por modo, cada
  uma num processo novo; sonda de CPU abaixo de 0,12 s antes de cada rodada, 0,075 a 0,116 na prática).
  Medianas: `sem-cache` 1000 consultas, p99 987,7 ms; `com-cache` 0 consultas, p99 0,0 ms;
  `expira-sem-protecao` 1000 consultas (13 das 15 rodadas; mínimo 573), p99 986,8 ms; `expira-com-protecao` 1
  consulta, p99 58,5 ms.
- Correção do exemplo antes de medir: a primeira versão do `Demo.java` usava validade de 300 ms também em
  `com-cache`, e a validade vencia durante o preparo das 1000 requisições (1000 consultas, o que não é acerto). O
  modo `com-cache` agora usa validade de 60 s. Os números da pasta vêm só do `resultado.txt` final.

## Lacunas

- **Sem texto primário sobre o nome "cache stampede" / "thundering herd".** A pauta pedia um (documentação de um
  sistema de cache ou artigo técnico com autor identificado). Só `docs.oracle.com` e `openjdk.org` estão liberados
  para download nesta sessão (`settings.local.json`); uma tentativa de ler o artigo de Vattani et al. (PVLDB 2015,
  `vldb.org`) foi bloqueada pelo pedido de permissão e **nada foi lido nem citado de memória**.
  Consequência: a fala **não define** "cache stampede" nem atribui o termo a alguém; ela descreve o que a medição
  mostra (mil requisições erram juntas e todas vão ao banco). O termo só aparece no título provisório da pauta.
  Para citar a definição no texto de descrição ou no título final, o dono precisa liberar um domínio (por exemplo
  `vldb.org`) ou colar o trecho.
- A fala não afirma nada sobre bancos reais, rede, Redis ou Caffeine: o banco é simulado (dito no rodapé).
