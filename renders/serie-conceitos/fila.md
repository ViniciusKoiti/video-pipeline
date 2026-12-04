# Fila atual dos Shorts técnicos

Direção do dono em 2026-11-01: priorizar Java e planejar a explicação com animação
antes da voz e do render. Todo vídeo técnico precisa representar o impacto em System Design.
Ler `direcao-editorial.md` ao preparar cada pauta.

| Ordem | Recorte | Situação |
| --- | --- | --- |
| Agendado 03/11 10h (pt, en; Instagram 02/11) | CompletableFuture em Java | Produzido em 02/11 (`renders/short-completablefuture-java/`) |
| Agendado seg 09/11 12h (YT pt, YT en, Instagram en; Postiz 04/11); gates aprovados em 04/11 | Virtual threads em Java (`renders/short-virtual-threads-java/`, registro em `data/rotina/2026-11-04.md`) | Pauta aprovada em `data/episodes/short-virtual-threads-java-pt/pauta.md` (recorte com três modos; o modo `cpu` só se couber em 45 s; data de publicação a decidir): 10 mil requisições com I/O, pool de 200 × virtual threads × virtual com pool de 50 conexões |
| Agendado qua 11/11 12h (só YT pt; en e Instagram com pacote pronto, sem agendamento); gate 4 aprovado em 05/11 | Circuit breaker em Java | Vídeos em `renders/short-circuit-breaker-java/final.pt.v2.mp4` (35,1 s) e `final.en.mp4` (39,2 s); registro em `data/rotina/2026-11-05.md`. A minissérie de resiliência (retry com backoff, bulkhead, rate limiter) segue só como ideia, sem aprovação |
| **Próxima produção, 06/11** (dono, 2026-11-05: tema "como funciona") | Garbage collector em Java: como funciona (G1 × ZGC como consequência) | Pauta reenquadrada em `data/episodes/short-garbage-collector-java-pt/pauta.md`; **inclui o plano de música** (skill `shorts-tec`, passo 2); publicação segue qua 25/11, a confirmar. Vaga de produção do rate limiter passa para 11/11 |
| **Aprovado** (dono, 2026-11-03), depois do circuit breaker; produção movida de 06/11 para 11/11 | Rate limiter em Java | Pauta aprovada em `data/episodes/short-rate-limiter-java-pt/pauta.md` (data de publicação a decidir; a pauta diz "Sem música": rever para o plano de música antes de produzir): token bucket escrito à mão, rajada × clientes normais; sugerido depois do circuit breaker. vidIQ: overall 68, concorrência 22 |
| **Aprovado** (dono, 2026-11-03), depois do rate limiter | Consistent hashing em Java | Pauta aprovada em `data/episodes/short-consistent-hashing-java-pt/pauta.md` (Lottie original permitido para o anel; data de publicação a decidir): módulo × anel ao passar de 4 para 5 servidores, nós virtuais. vidIQ: overall 63, ~27 mil buscas/mês |
| Agendado dom 08/11 17h (YT pt e en, com música; Postiz 07/11); gate 4 aprovado em 07/11 | Idempotência em Java (`renders/short-idempotencia-java/`) | Pauta em `data/episodes/short-idempotencia-java-pt/pauta.md` (aprovada em 2026-11-03). Produzido e agendado em 07/11, antes da data prevista no plano (qua 18/11); a mistura da música foi feita fora do `vp short juntar` |
| **Aprovado** (dono, 2026-11-03) | HashMap e colisões em Java | Pauta em `data/episodes/short-hashmap-colisoes-java-pt/pauta.md` (aprovada em 2026-11-03); publicação prevista sáb 21/11, produção 09/11 |
| **Aprovado** (dono, 2026-11-03) | Cache e cache stampede em Java | Pauta em `data/episodes/short-cache-java-pt/pauta.md` (aprovada em 2026-11-03); publicação prevista seg 23/11, produção 10/11; **montado em 25/11** na sessão: pt (44,3 s) e en (50,7 s) em `renders/short-cache-java/final.*.mp4`, pastas de gate prontas; falta a escuta, os gates e o agendamento (`renders/short-cache-java/posts/README.md`) |
| Publicado 01/11 (YT pt, en) | Concorrência em C, com fluxo animado | Não converter para Java nem refazer as medições |
| Backlog do lote anterior | Árvores | Pauta histórica aprovada, adiada na ordem pela prioridade Java |
| Agendado 04/11 12h (pt, en, Instagram) | Índices com SQLite | Escolhido pelo dono em 2026-11-03; produzido pt+en (`renders/short-indices-sqlite/`, registro em `data/rotina/2026-11-03.md`) |

Pauta do próximo tema: `data/episodes/short-completablefuture-java-pt/pauta.md`.
Recorte proposto: uma requisição que depende de duas consultas independentes,
com blocos animados para execução, combinação dos resultados e falha/timeout.
O vídeo deve explicar o efeito sobre latência e recursos da aplicação, com os limites
do modelo. As condições de demonstração e o recorte final ainda precisam ser validados.

O contador com `i++`, `synchronized` e `AtomicInteger` fica como ideia de backlog,
sem prioridade sobre o `CompletableFuture` escolhido pelo dono.

Enquanto não houver pauta Java aprovada, a rotina registra essa pendência; não escolhe
silenciosamente uma pauta antiga do calendário. O calendário de `serie.md` é histórico,
não uma alteração de agendamentos já existentes. Não há agendamento novo por esta fila.

Validação dos temas no vidIQ: `docs/pesquisa/temas-serie-conceitos-vidiq-2026-11-03.md`.
Plano do mês (cadência e datas de publicação): `plano-novembro-2026.md`, aprovado em 2026-11-03.

## Série "lousa" (proposta de 2026-11-24, aguarda o dono)

Formato tirado da análise dos Shorts do KodeKloud: falha medida na abertura, visual de lousa escura, um cenário
só, 60–90 s. Plano, temas e calendário em `serie-lousa.md`. Nada aprovado nem agendado.

| Ordem sugerida | Recorte | Situação |
| --- | --- | --- |
| Qua 02/12 (piloto) | Bloom filter em Java | Pauta proposta em `data/episodes/short-bloom-filter-java-pt/pauta.md` |
| Sáb 05/12 | Como guardar senhas (SHA-256 × bcrypt) | Só na lista; pauta a escrever depois do piloto aprovado |
| Seg 07/12 | Compressão (`java.util.zip`) | Só na lista |
| Qua 09/12 | Pool de conexões esgotado | Só na lista; entra depois da leitura do piloto aos 7 dias |
| Sáb 12/12 | Shard quente (o problema da celebridade) | Só na lista |
| Seg 14/12 | Garbage collector (pauta aprovada) | Só a abertura e o visual mudam para a série |
