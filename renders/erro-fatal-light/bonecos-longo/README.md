# Bonecos no longo `erro-fatal-light`

A camada é 16:9 (1920×1080, 30 fps) e vai por cima do render do longo, com alfa. O longo usa a voz do Caio a 1,0 e dura 9:37,6 (17.327 quadros). Fora dos momentos, a camada fica vazia. Nos momentos em tela cheia, traz o próprio fundo e cobre a imagem de baixo; o motivo do canto é transparente. Isto não é aprovação de gate.

**Tempos fechados.** As cenas vêm de `data/episodes/erro-fatal-light/cenas.words.json` (ffprobe dos WAVs) e as deixas de `palavras.words.json` (Whisper; "40" vale por "quarenta", "12" por "doze"). Tudo isso vai para `video/src/previews/erro-fatal-light/deixas.json`, gerado por `deixas.mjs`.

## Camada renderizada (uma por momento)

Cada janela entra no longo no segundo indicado, no quadro inicial de `janelas.json`, e dura a sua contagem de quadros:

| Arquivo | Entra em (s) | Sai em (s) | Quadros |
|---|---|---|---|
| `janela-1-abertura-4444.mov` | 0,000 | 30,267 | 908 |
| `janela-2-canto-4444.mov` (transparente) | 74,233 | 141,167 | 2008 |
| `janela-3-retomada-4444.mov` | 141,167 | 147,667 | 195 |
| `janela-4-larga-4444.mov` | 439,733 | 441,800 | 62 |
| `janela-5-giz-4444.mov` | 487,167 | 502,300 | 454 |
| `janela-6-pergunta-4444.mov` | 549,467 | 552,500 | 91 |
| `janela-7-lupa-4444.mov` | 564,167 | 572,633 | 254 |

Montagem com ffmpeg: uma entrada por janela, com `-itsoffset <entrada>`, e `overlay=enable='between(t,<entrada>,<saída>)':format=auto` sobre o longo. As bordas de cada janela já fazem fade de 6 a 8 quadros no alfa.

## Quadros (`folha.jpg`, numerada)

| # | Momento (s) | O que se vê |
|---|---|---|
| 1 | S01 (3,7) | A TV à esquerda, com "AO VIVO" e o balão; à direita, a palavra-chave da própria cena, "a prisão de **Kira**", desde "alguém". |
| 2 | S02 (10,5) | Light com raiva riscando o caderno. |
| 3 | S03 (17,7) | O mapa aprovado (a mesma geometria do SVG do ativo `mapa-kanto`) em cinza-claro, mais perto (de 1,25 a 1,42 em Kanto). O L aponta Kanto e o anel pulsa. |
| 4 | S04 (24,1) | Close no choque à esquerda; "Mas não foi o **pior**" à direita, desde "ego". |
| 5 | S05 (28,5) | Light começa a cavar em "cava". |
| 6–8 | Canto, S11, S14 e S16 (83,6 / 114,2 / 133,6) | Uma pazada em "computador", "40", "sequestrar" e "12", e um degrau mais fundo a cada uma; em S16 só aparece o cabelo. O fundo é a prévia na mesma cena (62,6 / 82,3 / 96,6 s da voz antiga). |
| 9 | S17 (141,6) | Começa tão fundo quanto o canto termina, cavando. |
| 10 | S17 (142,5) | Subiu um pouco cavando; em "nome", para com a pá no ar e olha para cima. A camada sai em "funcionou". |
| 11–12 | S43 (440,4 / 441,4) | Solta a pá, que cai no fundo, e fica com cara de alívio. À direita, "Três coisas **tiveram**". |
| 13 | S48 (488,4) | Risco de giz "ATÉ AQUI" na parede do fundo, em "combinar". |
| 14 | S48 (499,4) | A escada desce e ele agarra o degrau, em "tornar". À direita, o gráfico da própria cena desde "Quem fez isso", com os mesmos dados, título, unidade, destaque e fonte do roteiro. |
| 15 | S58 (551,6) | A pose da S05 (cava em "cava"); sai depois de "fundo". |
| 16 | S59 (572,2) | O L na beira do buraco, com a lupa; Light olha para ele. À direita, "em que conseguiu **parar**", desde "ou". |

Os textos são só os planos `keyword` e `chart` que o roteiro já põe nessas cenas; o `check.mjs` confere que são iguais aos de `scenes.json`. Duas palavras-chave das mesmas cenas ficam de fora porque aparecem depois que a camada sai, e então o próprio longo as mostra:
- S17: "o que funcionou não foi pensar mais";
- S58: "fatores de associação mais forte".

## Trechos do anime (dono, 2026-11-19): só quadros, à espera da aprovação

Os trechos que narram o anime viram animação em tela cheia:
- **animeA:** S06–S15, 30,267–130,567 s; em S11–S15 o motivo do canto continua por cima, com uma pazada por jogada;
- **animeB:** S24–S28, 219,100–267,833 s;
- **animeC:** S53–S55, 526,167–549,467 s.

O canto transparente fica só em S16 (130,567–141,167 s), no mais fundo, e a S17 emenda dele. Os momentos já aprovados não mudaram.

Regras seguidas:
- cada ação está na fala da própria cena;
- só aparecem os personagens que a fala cita;
- as pessoas comuns não têm rosto conhecido nem nome;
- mortes só simbólicas (silhueta que some, linha de batimento que para);
- o tiro fica fora de quadro;
- textos só dos planos `keyword` e `number` do roteiro, e mapas só com a geometria do ativo `mapa-kanto` (`check.mjs` confere).

Folha: `folha-anime.jpg` (rótulo: número · cena · palavra de deixa).

| # | Cena · deixa (s) | O que se vê |
|---|---|---|
| 1 | S06 · "nome" (38,8) | Light com o caderno olhando a TV; na tela, o apresentador e uma tarja de nome em branco (sem letra) entrando. À direita, "A **isca**". |
| 2 | S07 · "condenado" (44,1) | Em "morrido", o apresentador vira silhueta cinza; em "condenado", descem grades. |
| 3 | S07 · "mensagem" (46,8) | A tela muda para uma onda de voz: a mensagem de L, sem rosto e sem letra. |
| 4 | S08 · "inacreditável" (53,8) | L agachado diante do monitor cuja linha de batimento parou em "morte"; à direita, "um poder **inacreditável**". |
| 5 | S08 · "Kanto" (60,8) | O mapa claro: em "Japão", o L aponta o Japão; em "Kanto", Kanto acende, a câmera aproxima e o dedo entra em Kanto. |
| 6 | S10 · "jura" (64,3) | Light ergue o punho com raiva; em "humilhado", baixa a cabeça. |
| 7 | S10 · "depois" (73,4) | Na pergunta, uma pá cai e se finca ao lado dele; em "depois", ele a segura. |
| 8 | S11 · "computador" (83,5) | L pensa num capelo de estudante ("hipótese", "estudante"); Light no computador, que acende em "computador"; canto com a 1ª pazada; "Mais **fundo**". |
| 9 | S12 · "40" (91,5) | Light escreve; 40 silhuetas de presos somem uma a uma, no ritmo do relógio (uma por hora); número "mais de 40" do roteiro; 2ª pazada no canto. |
| 10 | S13 · "polícia" (108,5) | L com o relatório; em "escolhe a hora", os pontos da linha do tempo acendem; "informação detalhada da **polícia**". |
| 11 | S14 · "sequestrar" (113,8) | Ônibus: a namorada, Light e o perseguidor sentados; o criminoso entra pela frente; 3ª pazada no canto. |
| 12 | S14 · "agente" (120,8) | O perseguidor se levanta e mostra um distintivo sem texto. |
| 13 | S15 · "mata todos" (129,3) | O agente escreve 12 linhas de rabisco; as 12 silhuetas de agentes somem e ele também (em "incluído"); número "12" do roteiro; 4ª pazada. |
| 14 | S24 · "polícia" (227,9) | Light; as doze silhuetas apagadas; em "saiu", a pasta do caso sai; "Kira mata também quem o **enfrenta**". |
| 15 | S25 · "seguia" (242,2) | L no quadro de pistas: os cartões acendem em "entre as pessoas"; em "seguia Light", uma linha leva a um cartão com o Light; "os agentes do FBI **investigavam**". |
| 16 | S26 · "distintivo" (251,7) | A ex-agente fala; em "noiva", aparece um anel; no balão, um ônibus e o distintivo. |
| 17 | S27 · "escreve" (263,0) | Light mostra um distintivo ("finge"), lê o documento dela (foto e linhas, sem nome) e escreve no caderno. Nenhuma morte, porque a fala não diz. |
| 18 | S28 · "parado" (267,1) | Light pensando, com um balão do buraco e da pá. |
| 19 | S53 · "Kanto" (532,1) | Light escreve com raiva; em "a transmissão entregou Kanto", o mapa com Kanto aceso. |
| 20 | S54 · "escapar" (536,3) | Light escreve; as silhuetas de agentes somem; "para **escapar** da captura". |
| 21 | S55 · "baleado" (542,4) | Fora de quadro: um clarão curto e o Light some; o caderno e a caneta caem. |
| 22 | S55 · "cardíaco" (548,8) | Em "O nome dele", uma página com um nome em rabisco; em "ataque cardíaco", a linha de batimento para. |

**Estimativa do render das janelas novas** (só depois da aprovação):

| Janela | Quadros |
|---|---|
| animeA | 3009 |
| canto (só S16) | 318 |
| animeB | 1462 |
| animeC | 699 |
| **Subtotal** | **5488** |
| janela-1 (abertura) e janela-6 (S58), refeitas sem o fade na emenda com animeA e animeC | +999 |
| **Total** | **6487** |

- **Velocidade medida no último render:** 1,43 s por quadro, num processo só.
- **Tempo:** cerca de 2 h 10 min para as janelas novas, ou 2 h 35 min contando abertura e S58.
- **Disco:** perto de 2,5 GB, ou 3 GB com as duas refeitas.
- **Arquivos substituídos:** o `janela-2-canto` atual (S11–S16) e as duas janelas refeitas. Só apago os antigos com o seu aval.

## Gerar

Na pasta `video/`, rode `cpu_probe()` antes, com nenhum vídeo renderizando:

```sh
node src/previews/erro-fatal-light/deixas.mjs     # deixas, cenas e textos da cena
node src/previews/erro-fatal-light/mapa.mjs       # caminhos do mapa aprovado (mapa-kanto.paths.json)
node src/previews/erro-fatal-light/check.mjs
node src/previews/erro-fatal-light/render.mjs --stills    # 16 quadros + folha + verificacao.json
node src/previews/erro-fatal-light/render.mjs --anime     # 22 quadros dos trechos do anime + folha-anime.jpg
node src/previews/erro-fatal-light/render.mjs --janelas   # uma camada por momento + janelas.json
```

## Genérico × Death Note (para o motion-kit)

- **Genérico**, em `video/src/previews/erro-fatal-light-short/rig/`:
  - `Feijao.tsx`, `rosto.tsx` e `membros.tsx`: o boneco articulado;
  - `cavar.ts`: o ciclo de cavar;
  - `Buraco.tsx`: o buraco com profundidade ajustável;
  - `Pa.tsx`, `Escada.tsx` e `RiscoGiz.tsx`: a pá e a pá caindo, a escada e o risco com rótulo;
  - `PalavraChave.tsx` e `GraficoBarras.tsx`: os textos da cena;
  - `deixas.mjs`: palavra, frase-âncora com tolerância a erro do Whisper, ou estimativa.
- **Death Note (pele local)**:
  - `erro-fatal-light-short/puppets.tsx` e `face.tsx`;
  - `erro-fatal-light/rostos.ts`.
