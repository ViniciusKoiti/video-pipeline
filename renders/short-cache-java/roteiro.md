# Cache em Java: texto fechado antes da voz

Produção de 2026-11-18 (rotina `/short-diario`). Pauta aprovada em 2026-11-03:
`data/episodes/short-cache-java-pt/pauta.md`. Medição: `demo/resultado.txt` (2026-11-18, OpenJDK 25.0.5, 15 rodadas por
modo). Fontes: `fontes.md` (Javadoc de `ConcurrentHashMap` e de `CompletableFuture`; **lacuna: sem texto primário sobre
o nome "cache stampede"**). Idioma original pt-BR; inglês deriva dele. Objetivo: **explicar**. Funil `topo`.

## Lição em uma frase

O cache só poupa o banco enquanto a página vale: quando ela expira e as requisições chegam juntas, todas erram e cada
uma vai ao banco (1000 consultas), mas se só a primeira recarrega e as outras esperam o mesmo resultado, o banco
recebe 1 consulta; a decisão de System Design é o que fazer na expiração, e o preço é a espera.

Aplicação: página de produto muito acessada, com um cache em memória na frente de um banco (simulado: 50 conexões e 50 ms
por consulta). Decisão de System Design: o que fazer quando a página do cache expira com muita gente pedindo (todas
recarregam, ou uma recarrega e as outras esperam). Benefício medido: de 1000 consultas para 1, e do p99 de 987 ms para
59 ms. Limite: quem espera ainda leva 59 ms em vez de 0 ms de um acerto; a página pode ficar velha até a validade
acabar (inerente ao cache, não medido); banco simulado, sem rede, em memória, 1000 requisições da mesma página.
Título provisório: "Meu cache expirou e o banco caiu: cache stampede em Java" / "My cache expired and the database fell
over: cache stampede in Java" (o termo só no título; ver lacuna em `fontes.md`).

## Narração pt-BR (6 cenas: 1 hook, 1 invite, 4 neutral; sem turn)

1. situacao (hook): 1000 pessoas abriram a mesma página de produto quando o cache dela expirou e o banco recebeu 1000 consultas de uma vez.
2. acerto: Com o cache valendo, a página sai da memória e o banco não recebe consulta nenhuma.
3. expira: Na expiração, as 1000 erram juntas e cada uma recarrega a página, então as mais lentas esperam 987 milissegundos.
4. unica: Se só a primeira recarrega e as outras esperam, o banco recebe 1 consulta e as mais lentas esperam 59 milissegundos.
5. decisao: Então a decisão é quem recarrega na expiração, todas ou só uma enquanto as outras esperam, e essa espera é o preço de poupar o banco.
6. fecho (invite): Como o seu cache lida com a expiração quando muita gente pede a mesma página?

## Narration en

1. 1000 people opened the same product page just as its cache expired and the database got 1000 queries at once.
2. While the cache is valid, the page comes from memory and the database gets no queries at all.
3. At expiry, all 1000 requests miss together and each one reloads the page, so the slowest wait 987 milliseconds.
4. If only the first one reloads and the others wait, the database gets 1 query and the slowest wait 59 milliseconds.
5. So the decision is who reloads at expiry, everyone or just one while the others wait, and that wait is the price of sparing the database.
6. How does your cache handle expiry when a lot of people ask for the same page?

## Rastreio

- "1000 pessoas ... 1000 consultas de uma vez" (`situacao`, `expira`): D1, modo `expira-sem-protecao`,
  `consultas_banco` mediana 1000 (13 das 15 rodadas com 1000; mínimo 573 em uma rodada e 959 em outra: o primeiro lote
  que termina deixa a página fresca para quem chega depois). A demo dispara 1000 requisições simultâneas (`REQUISICOES`).
- "O banco não recebe consulta nenhuma" (`acerto`): D1, modo `com-cache`, `consultas_banco` = 0 nas 15 rodadas, p99
  0,0 ms. A página "sai da memória": é o `ConcurrentHashMap` da demo.
- "As mais lentas esperam 987 milissegundos" (`expira`): D1, `expira-sem-protecao`, `p99_ms` mediana 986,8
  (extremos 566,2 e 991,9). "As mais lentas" = p99 (na tela, "p99"); o banco simulado tem 50
  conexões e 50 ms por consulta, então 1000 consultas levam 20 levas de 50 ms (~1 s).
- "Só a primeira recarrega e as outras esperam" (`unica`): `obterComProtecao` da demo (`compute` guarda o
  `CompletableFuture` da recarga; `join` espera). Fonte do mecanismo: F1 (`compute`/`computeIfAbsent` atômico) e F2
  (`CompletableFuture.join` devolve o resultado quando completo). Medido: `expira-com-protecao`, `consultas_banco` = 1,
  `p99_ms` mediana 58,5 (fala: "59", arredondado; tolerância no `medicao.json`).
- "Essa espera é o preço de poupar o banco" (`decisao`): consequência das duas medições (p99 58,5 ms contra 0,0 do
  acerto e contra 986,8 sem a proteção). Não é afirmação de fonte.
- Cenário simulado: página de produto, banco de 50 conexões e 50 ms por consulta, `Demo.java`; sem rede, banco real,
  Redis, Caffeine nem produção. Dito no rodapé.

## Humanizer revisado antes da voz

Feito antes da primeira `vp short voz` (skill `humanizer-narracao`): fatos, números e fontes preservados; orações
ligadas por "e/mas/então/se"; sem anúncio antes do ponto, sem contraste "não é X, é Y", sem trio forçado nem fecho de
efeito; sem "eu não encontrei". Números na fala em dígitos (a voz lê pelo glossário e o `vp medicao` os lê no texto).
Glossário (`voice/glossary.json`): `cache` ("quéche"), `1000`, `987`, `59`, `1 consulta`, e no en `cache`, `1000`,
`987`, `59`. Sem "Java" na fala (aparece no rodapé). Sem sigla dita (p99 só na tela).

Entregas: `hook` na primeira cena, `invite` na última e quatro `neutral` (67%); sem `turn` (com `turn` em `unica`
seriam só 50% neutras).

Estimativa da rotina (2,7 palavras/s, ritmo do HashMap): pt 108 palavras ≈ 40 s de fala; en ≈ 45 s. Pauta: 35 a 45 s.
