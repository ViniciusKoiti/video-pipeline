# Série "lousa": System Design desenhado, com a falha na abertura

**Estado:** proposta de 2026-11-24, a pedido do dono ("coloque essa série nas pautas e planeje os próximos
vídeos"). Nenhuma pauta desta série foi aprovada ainda e nada foi agendado. Nome provisório; o dono pode trocar.
Canais: YouTube en (@baixo.nivel.dev.s) como canal principal da série, YouTube pt (@viniciusnakahara) com a
mesma peça, Instagram koiti.dev (en) sem música da Audio Library.

## De onde vem

Análise dos 782 Shorts do KodeKloud (`docs/pesquisa/kodekloud-shorts-2026-11-24/analise.md`). Vídeo de outro canal
é pista de forma, nunca fonte (CLAUDE.md §2.2): daqui saem formato e temas, e os exemplos, números e fontes são
nossos.

- A mediana dos 100 Shorts mais recentes deles é ~60 mil views; a dos 100 mais antigos (certificação, Kubernetes),
  ~2 mil. A mudança veio do tema: conceito de engenharia em forma de entrevista ou system design.
- Temas mais fortes nos últimos 200: mensageria, banco de dados, segurança, "Interview", MCP e agentes,
  linguagens e SO. Os mais fracos: Kubernetes e certificação.
- Visual (quadros de "How Database Indexing Works" e "How to Build an API Rate Limiter"): fundo preto, letra de mão,
  duas ou três cores de destaque, tabela, caixa, seta, bonequinho de palito, contador, barra. Um cenário só, que
  muda uma coisa por vez. Sem foto, sem personagem elaborado. Duração ~3 min.
- **Ponto fraco deles, que é a nossa chance:** a abertura. "Let's design an API rate limiter…" e "How does database
  indexing actually works?" são ditos sem tensão; o conflito (o contador falha, a tabela tem 10 milhões de linhas)
  só chega aos 13–16 s.

## O nosso estado (views públicas em 2026-11-24, yt-dlp)

- en (@baixo.nivel.dev.s): o melhor é o CompletableFuture (192), seguido do contador em C (161). Rate limiter: 54.
  Kafka: 6 a 39.
- pt (@viniciusnakahara): "Pedido embaralhado? A chave do Kafka resolve" (241) e a linha de SQL (125). Rate
  limiter: 66.
- Ninguém passou de 300. Amostra pequena: o que segue é hipótese a testar, não lição aprendida.

## O formato

| Item | Regra da série |
| --- | --- |
| Abertura (0–3 s) | **A falha primeiro.** O primeiro quadro já é o momento em que a solução ingênua quebra (o pico, a fila parada, o número ruim), com a frase que a nomeia. A explicação vem depois, como a volta para entender. Segue a decisão de 2026-11-15 (imagem concreta, sem cartão de pergunta) |
| Prova | Linha "eu medi" sempre que o tema permitir: o número da abertura sai de medição própria no `baixo-nivel-demos` (JDK 25), com o comando e as condições registrados. Sem medição possível, o número é marcado como exemplo didático |
| Cenário | Um só do começo ao fim: o mesmo exemplo pequeno (uma tabela, um contador, um vetor de bits) evolui. Muda uma coisa por cena |
| Visual | Lousa escura: fundo quase preto, traço fino, letra de mão de fonte com licença aberta (OFL), duas cores de destaque. Quadradinhos em Lottie original sincronizados às palavras (ADR 062, Whisper), como no HashMap. Nada desenhado à mão por mim (`feedback-sem-desenho-a-mao`): só formas geométricas e ícones do kit |
| System Design | Mantém a direção de 2026-11-01: a cena de impacto mostra onde o mecanismo entra na aplicação e o limite dele |
| Título | CAIXA ALTA, força nas duas primeiras palavras. Duas formas em teste: `INTERVIEW: …` (o rótulo mais forte deles, mediana de 135 mil × 41 mil) e o número medido logo no começo |
| Duração | 60–90 s (os nossos têm 35–50 s, os deles ~3 min). É uma variável nova: ler a retenção do piloto antes de fixar |
| Fecho | Um pedido só (ADR 028): o próximo tema da série ou "comenta qual você responderia na entrevista" |

## Os próximos vídeos

Escolhidos entre os temas fortes do KodeKloud que ainda não fizemos e que cabem em Java com medição. Ficaram de
fora, por enquanto: índices (feito em 04/11), Kafka e filas (série recém-publicada), rate limiter, consistent
hashing e concorrência (feitos), TCP/TLS e DNS (medir a rede depende da conexão do dia; candidatos para depois).

Os números entre colchetes são **a medir**: nenhum deles está no roteiro antes da medição.

| # | Tema | Referência KodeKloud (views) | Abertura (a falha) | Medição em Java | Impacto em System Design |
| --- | --- | --- | --- | --- | --- |
| 1 | **Bloom filter** (piloto) | "Interview: What Is a Bloom Filter?" 266 mil | "Is this username taken? I checked [10 million] names without touching the database" | Bloom filter com `BitSet` × `HashSet`: memória e taxa de falso positivo medidas para [N] nomes | Filtro antes do banco: quantas consultas deixam de ir ao banco, e o custo (falso positivo, não apaga) |
| 2 | **Como guardar senhas** | "Interview: How Do Websites Store Passwords?" 98 mil | "My laptop tries [N] million SHA-256 passwords a second. With bcrypt: [N]" | Hashes por segundo com SHA-256 × bcrypt (custo 10 e 12) no mesmo processador | Hash lento de propósito: o custo por login no servidor × o custo para quem vazou o banco |
| 3 | **Compressão** | "Interview: How Does File Compression Work?" 706 mil | "This [10 MB] log shrank to [N] KB. This other file didn't shrink at all" | `java.util.zip` num log repetitivo × bytes aleatórios × uma imagem JPEG | Comprimir na resposta da API: banda economizada × CPU gasta; por que comprimir o que já está comprimido não adianta |
| 4 | **Pool de conexões esgotado** | "Postgres Hit the Connection Limit. Now What?" 224 mil | "Request [N] waited [N] seconds, and the database was idle" | Pool de [10] conexões com [200] threads, espera medida por requisição | Tamanho do pool × limite do banco; a fila que se forma antes do banco |
| 5 | **Shard quente (o problema da celebridade)** | "The Celebrity Problem in Database Sharding" 125 mil | "One post sent [N]% of the traffic to one shard, while [9] sat idle" | Simulação da distribuição de leituras por shard com uma chave quente × chave com sufixo | Escolha da chave de partição; replicar a chave quente; ligação com a série Kafka (partição) |
| 6 | **Garbage collector, como funciona** (pauta já aprovada) | "Stack vs Heap Memory" 96 mil (vizinho) | A pausa primeiro: a requisição parada enquanto o coletor marca | G1 × ZGC, como já está na pauta | Já descrito em `data/episodes/short-garbage-collector-java-pt/pauta.md`; só a abertura e o visual mudam |

### Calendário proposto (seg, qua e sáb 12h, o ritmo aprovado em 03/11)

Antes da série, saem os dois que já estão prontos ou em produção, sem refazer: HashMap (pronto, gates pendentes) e
cache (em produção). Nenhuma data abaixo é agendamento.

| Data | Vídeo |
| --- | --- |
| Sáb 28/11 | HashMap e colisões (pronto; formato antigo) |
| Seg 30/11 | Cache e cache stampede (em produção; formato antigo) |
| Qua 02/12 | 1. Bloom filter (piloto da série) |
| Sáb 05/12 | 2. Senhas |
| Seg 07/12 | 3. Compressão |
| Qua 09/12 | **Leitura do piloto aos 7 dias** → decidir duração, título e visual dos próximos |
| Qua 09/12 | 4. Pool de conexões |
| Sáb 12/12 | 5. Shard quente |
| Seg 14/12 | 6. Garbage collector |

A produção tem que andar uns 5 dias à frente da publicação (medição, fontes, plano de animação, voz, gates).

## O que testar e como ler

- **Hipótese do piloto** (vai para `metrics.json.hypothesis`): abrir com a falha medida e o visual de lousa sobe a
  retenção dos 3 primeiros segundos em relação à média dos nossos Shorts técnicos anteriores.
- Muda mais de uma coisa ao mesmo tempo (abertura, visual, duração, rótulo do título). Com três vídeos dá para ver
  se a série está acima ou abaixo da nossa média, mas não qual das mudanças explica o resultado. Se a série for
  bem, o bloco seguinte isola uma variável por vez (primeiro a duração).
- Leituras aos 7 e 28 dias com `vp metricas`; retenção no Studio.

## Pendências antes do piloto

1. **Kit:** conferir no MCP `motion-kit` se dá para trocar a fonte por uma OFL de letra de mão e afinar o traço; se
   não der, o pedido vai para o projeto do kit.
2. **Medição:** demo do Bloom filter no `baixo-nivel-demos` (push é do dono), com a sonda de CPU antes.
3. **Fontes:** duas independentes para o mecanismo (a pauta lista as perguntas).
4. **vidIQ** para os títulos, só na sessão com o dono.

## O que o dono decide

1. O nome da série e se o canal en é mesmo o principal.
2. Aprovar a lista e a ordem (ou trocar temas).
3. Aprovar a pauta do piloto (`data/episodes/short-bloom-filter-java-pt/pauta.md`).
4. Duração do piloto: 60–90 s, ou manter 35–50 s e mudar só abertura e visual.
