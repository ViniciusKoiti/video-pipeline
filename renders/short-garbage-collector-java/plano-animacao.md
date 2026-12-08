# Garbage collector em Java: plano de animação

**Pauta:** `data/episodes/short-garbage-collector-java-pt/pauta.md`. **Roteiro e lição:** `roteiro.md`. **Fontes:**
`fontes.md`. **Medição:** `demo/resultado.txt` (Java 25.0.5, 15 rodadas por coletor). Vertical 1080×1920,
`safeArea: shorts`. Forma aprovada de 2026-11-17: cada cena de explicação é uma animação Lottie original com
quadradinhos (cena `animation` do kit, `colors: original`), só formas geométricas e texto, com os tempos tirados das
palavras da voz. **Cada quadradinho do heap é um objeto ilustrativo** (dito na tela); a quantidade não é medida.
Um cenário só: caixa **heap** no centro, coluna de **threads** à esquerda, fila de **requisições** no alto.

Rodapé: "Java 25 · heap 2 GB · 2000 req/s · em memória · 15 rodadas · 2026-11-26".

## 1. Abertura e capa (decisão de 2026-11-15)

`situacao` abre na imagem concreta, sem cartão de pergunta (`cover: true`): requisições descendo para a caixa
"Serviço Java", heap quase cheio. Em "parado", todas as requisições congelam no lugar, a caixa ganha uma faixa coral
"PARADO" e o relógio mostra "24 ms".

## 2. Trechos da fala e cenas

| Cena | Trecho da fala | Estado inicial → final | Blocos e conexões | Ação visível | Texto na tela | Fonte |
| --- | --- | --- | --- | --- | --- | --- |
| `situacao` | "As requisições chegam… pode ficar 24 milissegundos parado para limpar a memória" | requisições em movimento → congeladas | requisições → serviço → heap | descem, congelam, faixa "PARADO" | "Serviço Java", "parado: 24 ms (maior parada, G1)" | D1 (`parada_max_ms`); F3 |
| `alcance` | "O coletor parte do que as threads ainda alcançam, e o que ninguém alcança é lixo" | quadradinhos todos azuis → vivos verdes, resto cinza | threads → objetos → objetos (setas = referências) | as setas acendem uma a uma a partir das threads; o que não recebe seta fica cinza em "lixo" | "raízes: threads", "alcançado", "lixo" | F1, F2, F3 |
| `copia` | "No G1… a aplicação fica parada enquanto os objetos vivos são copiados, e o espaço antigo fica livre" | região velha cheia → vivos na região nova, velha vazia | região A → região B; requisições esperando no alto | faixa "PARADO"; verdes voam de A para B; A esvazia; requisições voltam a andar | "G1 (padrão)", "copia os vivos", "livre" | F3, F8 |
| `medido` | "A requisição típica levou 0,2… 1 em cada 1000 levou 17 ou mais" | 1000 pontos iguais → 999 rápidos e 1 destacado | fileira de requisições com duração | a maioria passa direto; uma fica presa atrás da faixa de pausa | "típica: 0,2 ms", "1 em 1000: 17 ms ou mais" | D1 (`mediana_ms`, `p999_ms` do G1) |
| `zgc` | "O ZGC trabalha com a aplicação rodando… meio milissegundo, em troca de um pouco de vazão" | uma faixa com paradas → duas faixas paralelas | faixa **aplicação** ‖ faixa **coletor** | as requisições seguem andando enquanto o coletor marca e copia na faixa ao lado; a barra de 17 encolhe para 0,5 | "ZGC", "1 em 1000: 0,5 ms", "maior parada: 0,035 ms", "custo: vazão (guia da Oracle, não medido aqui)" | D1 (`zgc p999_ms`, `parada_max_ms`); F4, F5 |
| `decisao` | "Então quem escolhe o coletor é o tempo que a sua API promete…" | duas colunas | API → G1 × ZGC | as duas colunas lado a lado; acende a linha das respostas lentas; a linha "típica" fica igual nas duas | "típica 0,2 × 0,2 ms", "p99 0,42 × 0,38 ms", "1 em 1000: 17 × 0,5 ms" | D1; consequência |
| `fecho` | "Qual coletor a sua API usa hoje em produção?" | — | cartão do kit (`end_card`) | — | "G1 ou ZGC?" / "Comenta o seu" | pauta |

Números de dentro do Lottie não passam pelo `vp medicao`: conferir à mão contra `medicao.json`.

## 3. Sequência de impacto no System Design

1. **Aplicação:** serviço que monta respostas com muitos objetos curtos e um cache grande vivo (`situacao`).
2. **Mecanismo:** alcançável × lixo, cópia dos vivos (`alcance`, `copia`).
3. **Impacto:** a parada segura as requisições que chegam naquele instante (`copia`, `medido`).
4. **Decisão:** G1 ou ZGC pela latência prometida nas respostas lentas (`zgc`, `decisao`).
5. **Limite:** típica e p99 iguais; custo de vazão do ZGC só pela documentação; carga sintética em memória.

## 4. Quadro de controle obrigatório (direção editorial)

| Item | Antes da voz/render | Depois do render |
| --- | --- | --- |
| Aplicação | serviço com objetos curtos e cache vivo (`situacao`) | pendente (nada renderizado) |
| Decisão de System Design | escolher o coletor pela latência das respostas lentas (`decisao`) | pendente |
| Benefício e limite | p99,9 16,8 → 0,48 ms; típica e p99 iguais; vazão por F5 | pendente |
| Explicação visual | threads → alcance → cópia com parada × coletor em paralelo | pendente |

## 5. Música (planejada; mistura pendente)

- **Faixa:** `ytal-spirit-of-fire` ("Spirit of Fire", `data/music/catalog.json`: calmo, intensidade 3, sem vocal,
  608 s), a mesma dos Shorts anteriores. YouTube Audio Library, só no YouTube.
- `situacao`: fundo baixo desde o primeiro quadro, sai no instante do "parado" (silêncio junto da parada; o efeito do
  corte vence a música).
- `alcance`, `copia`: fundo baixo, sem competir com a leitura dos blocos.
- `medido`, `zgc`, `decisao`: sem música (resultado medido e lição).
- `fecho`: fundo baixo volta e sai no último quadro.
- Instagram: sem a faixa.
- `vp short juntar` não mistura música: **música planejada, mistura pendente**. `music.json` não escrito.
