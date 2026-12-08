# Cache em Java: plano de animação e narração

**Pauta:** `data/episodes/short-cache-java-pt/pauta.md` (aprovada em 2026-11-03). **Roteiro e lição:** `roteiro.md`.
**Fontes:** `fontes.md`. **Medição:** `demo/resultado.txt` (Java 25.0.5, 15 rodadas por modo, 1000 requisições da
mesma página, banco simulado de 50 conexões e 50 ms por consulta). Nada agendado nem publicado. Vertical 1080×1920,
`safeArea: shorts`, estilo editorial. Forma de 2026-11-17 (dono: "vários quadradinhos explicando"): cada cena de
explicação é uma animação Lottie original (cena `animation` do kit, `colors: original`), gerada por `gerar.py` desta
pasta só com formas geométricas e texto, com os tempos tirados das palavras da voz gravada (`palavras.py` →
`voice/palavras.json`). **Cada quadradinho azul é um grupo de 25 requisições** (40 quadradinhos = 1000 requisições; é
ilustração, dito na tela); o cache é uma caixa e o banco, outra. Os números de dentro do Lottie são conferidos à mão
contra `medicao.json`.

## 1. Abertura e capa (decisão do dono de 2026-11-15)

A cena `situacao` abre com a imagem concreta, sem cartão de pergunta: o título "Página de produto com cache" e, embaixo,
a pilha de requisições (40 quadradinhos azuis) sobre a caixa do cache e o banco com "0 consultas" (quadro 0, a capa,
`cover: true`). A fala descreve o que se vê: "1000 pessoas abriram a mesma página de produto quando o cache dela
expirou, e o banco recebeu 1000 consultas de uma vez." Na fala, as requisições aparecem ("1000 pessoas"), o cache vira
coral ("expirou"), os quadradinhos descem pelo cache até o banco ("recebeu") e o contador do banco passa a "1000
consultas" ("1000 consultas"). A pergunta fica só no título do vídeo.

## 2. Trechos da fala e cenas (explicação)

| Cena | Trecho da fala | Estado inicial → final | Blocos e conexões | O que os quadradinhos fazem | Texto na tela | Fonte |
| --- | --- | --- | --- | --- | --- | --- |
| `situacao` | "1000 pessoas abriram a mesma página de produto quando o cache dela expirou e o banco recebeu 1000 consultas de uma vez." | cache válido, banco com 0 → cache expirado, banco com 1000 | requisições → cache → banco (setas = o caminho do pedido) | 40 quadradinhos azuis aparecem, o cache vira coral, todos descem e atravessam o cache até o banco, que conta 1000 | "Página de produto com cache", "Cache · expirou", "0 → 1000 consultas", "1 quadradinho = 25 requisições" | D1 (`expira-sem-protecao`, 1000 consultas) |
| `acerto` | "Com o cache valendo, a página sai da memória e o banco não recebe consulta nenhuma." | cache válido, banco com 0 → igual, com requisições atendidas | requisições ↔ cache; o banco fica de fora | os quadradinhos vão até o cache e voltam verdes (resposta da memória); o banco continua em 0 | "Cache · válido", "0 consultas ao banco", "p99: 0 ms" | D1 (`com-cache`: 0 consultas, p99 0,0 ms); F1 (mapa concorrente em memória) |
| `expira` | "Na expiração, as 1000 erram juntas e cada uma recarrega a página, então as mais lentas esperam 987 milissegundos." | cache expirado, banco com 0 → banco com 1000 e fila | requisições → cache (erro) → banco (50 conexões) | os 40 quadradinhos chegam ao cache expirado, ficam coral e cada um segue ao banco; o banco enche em levas | "Cache · expirou", "1000 consultas", "p99: 987 ms" | D1 (`expira-sem-protecao`: 1000 consultas, p99 986,8 ms) |
| `unica` | "Se só a primeira recarrega e as outras esperam, o banco recebe 1 consulta e as mais lentas esperam 59 milissegundos." | cache expirado → cache recarregado | requisição 1 → banco; as outras ficam no cache esperando a mesma recarga | 1 quadradinho dourado desce ao banco e volta; 39 esperam dentro do cache (dourado) e, quando a recarga volta, todos viram verdes | "Cache · expirou", "1 consulta", "39 esperam" (40 − 1), "p99: 59 ms" | D1 (`expira-com-protecao`: 1 consulta, p99 58,5 ms); F1 e F2 (`compute` atômico e `join`) |
| `decisao` | "Então a decisão é quem recarrega na expiração, todas ou só uma enquanto as outras esperam, e essa espera é o preço de poupar o banco." | duas colunas lado a lado | esquerda: todas → banco; direita: uma → banco, as outras esperam | 40 quadradinhos coral (1000 consultas) × 1 verde e 39 dourados (1 consulta); em "preço", o rótulo da espera | "todas recarregam: 1000 consultas · p99 987 ms", "uma recarrega: 1 consulta · p99 59 ms", "espera: 59 ms (acerto: 0 ms)" | D1 (as quatro medianas); consequência, não fonte |
| `fecho` | "Como o seu cache lida com a expiração quando muita gente pede a mesma página?" | — | cartão do kit (`end_card`, `follow`) | — | "E o seu cache?" / "Comenta como você faz" | pauta |

Duração: a da voz gravada (alvo da pauta: 35 a 45 s). Números na tela só os medidos (0, 1, 1000 consultas; p99 0, 59 e
987 ms; 39 = 40 − 1 quadradinhos esperando), o 25 da unidade da ilustração e o rodapé. Os números de dentro do Lottie
não passam pelo `vp medicao`: conferidos à mão contra `medicao.json` e `demo/Demo.java`.

## 3. Sequência de impacto no System Design

1. **Aplicação:** página de produto muito acessada; o serviço consulta um banco (simulado: 50 conexões, 50 ms por
   consulta) com um cache em memória na frente (`situacao`, `acerto`).
2. **Decisão:** o que fazer quando a página expira com muita gente pedindo: todas recarregam ou uma recarrega e as
   outras esperam a mesma recarga (`unica`, `decisao`).
3. **Benefício medido:** com a página válida, 0 consultas; na expiração, de 1000 consultas para 1 e do p99 de
   987 ms para 59 ms (`expira`, `unica`, `decisao`).
4. **Limite:** quem espera ainda leva 59 ms em vez dos 0 ms do acerto; a página pode ficar velha até a validade acabar
   (inerente ao cache, **não medido**, não dito na fala); o ganho é do banco simulado (50 conexões).
5. **Lacuna declarada:** só em memória e com banco simulado, 1000 requisições da mesma página; sem rede, Redis ou
   Caffeine; o tempo absoluto depende da máquina (Ryzen 7 5700U, WSL2). O nome "cache stampede" não tem fonte
   primária registrada (ver `fontes.md`) e a fala não o define.

## 4. Quadro de controle obrigatório (direção editorial)

| Item | Antes da voz/render | Depois do render |
| --- | --- | --- |
| Aplicação | página de produto com cache na frente de um banco (`situacao`) | pendente (nada renderizado) |
| Decisão de System Design | o que fazer na expiração: todas recarregam ou uma recarrega e as outras esperam (`unica`, `decisao`) | pendente |
| Benefício e limite | 1000 → 1 consulta; p99 987 → 59 ms; espera de 59 ms contra 0 ms do acerto; banco simulado | pendente |
| Explicação visual | requisições → cache → banco; cache válido (volta verde) × expirado (desce coral) × expirado com uma recarga (espera dourada) | pendente |

## 5. Música (planejada; mistura pendente)

- **Divergência registrada:** a pauta não traz plano de música; a skill `shorts-tec` (pedido do dono, 2026-11-05) torna a
  trilha obrigatória em todo Short de conceito. Segui o pedido. Se o dono preferir sem música, basta ignorar esta seção.
- **Faixa:** `ytal-spirit-of-fire` ("Spirit of Fire", `data/music/catalog.json`: calmo, intensidade 3, sem vocal, 608 s,
  dura mais que o vídeo), a mesma de idempotência, consistent hashing, rate limiter e HashMap. Licença: YouTube Audio
  Library, só no YouTube.
- **Plano (por cena):**
  - `situacao`: fundo baixo desde o primeiro quadro.
  - `acerto`: fundo baixo, sem competir com a leitura do fluxo.
  - `expira`: sem música, para o número medido (987 ms) aparecer limpo.
  - `unica`: sem música (a virada e o resultado, 1 consulta e 59 ms).
  - `decisao`: sem música (a decisão e o limite).
  - `fecho`: fundo baixo volta e sai no último quadro.
- **Instagram:** sai sem a faixa (licença só do YouTube).
- **Mistura:** `vp short juntar` ainda não mistura música. Registrado como `música planejada, mistura pendente`; não
  declarar o vídeo "com música" antes da mistura. O `music.json` não foi escrito (a mistura não existe).
