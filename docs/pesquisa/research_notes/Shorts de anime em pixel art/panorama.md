# Shorts de anime em pixel art: panorama de canais e demanda

Ângulo 1 da validação de nicho: ficha do canal de referência, panorama de canais (pt-BR e inglês) e medição de
demanda. Consulta feita em 2026-11-26, só com páginas públicas (sem login nem cookies). Dados brutos em
`demanda.csv`, nesta pasta.

## Conclusão

- **O nicho existe nas duas línguas.** Já há Shorts de "física, ciência ou matemática por trás do poder X" e de
  explicação de poder com arte própria, gerada ou animada (grupo A).
- **pt-BR:** de 13 canais do grupo A, 6 têm mediana acima de 25 mil views por Short. O @pixelgeekBr tem 17 dias
  de vida e mediana de 67 mil.
- **Inglês:** 4 canais do grupo A passam de 100 mil de mediana (Yasseruto, 1,1 milhão; lingwost, 212 mil;
  AstrozVFX, 181 mil; Silenthys, 102 mil). Outros 9 ficam abaixo de 4 mil.
- **O grupo A compete com o B nos canais que acertam, mas a mediana do grupo é menor.** Mediana das medianas:
  13 mil (A pt) contra 34 mil (B pt), e 1,5 mil (A en) contra 31 mil (B en).
- **Resultado bimodal:** o grupo A tem uma cauda longa de canais novos perto de zero. O pt-BR já tem pelo menos
  três concorrentes diretos de "física de anime" com arte não oficial: Moldado., Física Shonen e o próprio
  pixel geekBr.
- **O exemplo do dono já foi feito:** "It Took Minato 3 Years to Make This Ball (Rasengan)", do Yasseruto, tem
  361 mil views.

## Ficha do @pixelgeekBr

| Item | O que se viu |
| :--- | :--- |
| Nome, ID | "pixel geekBr", `UCCJE-TCUXdsLrJjzLctfR7Q` |
| Inscritos | 7,06 mil ("7,06 mil inscritos" na página /about; yt-dlp: 7.060) |
| Views totais | 2.571.914 (/about) |
| Vídeos | 24 (/about): 22 Shorts + 2 vídeos na aba /videos (546 s e 507 s, sobre o Infinito do Gojo) |
| Criação | "Inscreveu-se em 9 de nov. de 2026" (/about), ou seja, 17 dias antes da consulta |
| Frequência | A descrição diz "VÍDEOS TODOS OS DIAS AS 13H E 21H". Bate com 24 vídeos em 17 dias |
| Views dos Shorts (todos os 22) | mediana 63.000; p25 43.500; p90 207.900; máximo 836.000 |
| Views dos Shorts (posições 6 a 22) | mediana 67.000; p25 47.000; p90 219.200; máximo 836.000 (17 Shorts) |
| Maior Short | "A matemática por trás do Infinito do Gojo" (836 mil), o mais antigo da aba |
| Idioma real | **Português.** O oEmbed dos 22 Shorts devolve títulos originais em pt. Os 10 mais novos mostram título em inglês para cliente sem `hl` (tradução de título cadastrada pelo canal), mas o original é pt |
| Franquias (22 Shorts) | Jujutsu Kaisen 14 (um deles cruzado com JoJo), JoJo 5, Demon Slayer 2, Eminence in Shadow 1, Toaru 1 |
| Molde de título | "A física/matemática/ciência por trás de X", "Por que X…", "Como funciona X", sempre com `#anime` + franquia + personagem |
| Arte | Pixel art de personagens de anime em quadro vertical, legenda palavra a palavra no centro (miniaturas do Gojo, do Johnny/Tusk e do longo Dabura × Gojo vistas em 2026-11-26) |
| Canal irmão | Nenhum link externo na /about. Não se achou canal irmão em inglês com o mesmo nome |

Fontes: <https://www.youtube.com/@pixelgeekBr/about>, <https://www.youtube.com/@pixelgeekBr/shorts>,
<https://www.youtube.com/@pixelgeekBr/videos> e oEmbed de cada Short
(`https://www.youtube.com/oembed?url=https://www.youtube.com/shorts/<id>&format=json`), todos consultados em
2026-11-26. O Social Blade (`https://socialblade.com/youtube/handle/pixelgeekbr`) respondeu HTTP 403 e não entrou.

## Tabela de grupos (grupo × idioma)

Métrica por canal: mediana de views dos Shorts nas posições 6 a 40 da aba /shorts. Métrica por grupo: mediana das
medianas dos canais, com p25 e p90. Resultado do script `build_csv.py` do scratchpad (ver Lacunas).

| Grupo | Idioma | Canais | Mediana das medianas | p25 | p90 |
| :--- | :--- | ---: | ---: | ---: | ---: |
| A: explicação com arte própria, gerada ou animada | pt | 13 | 13.000 | 1.550 | 65.800 |
| A | en | 14 | 1.525 | 1.020 | 202.700 |
| B: explicação ou curiosidade com quadros do anime/mangá | pt | 15 | 34.000 | 19.500 | 232.800 |
| B | en | 10 | 31.000 | 24.750 | 560.800 |
| C: vizinhos (histórias em pixel art, ciência geral, professor com anime) | pt | 5 | 1.500 | 1.300 | 2.620 |
| C | en | 8 | 4.525 | 1.275 | 32.700 |

O grupo C pt ficou com 5 canais, abaixo dos 8 pedidos.

## Fatos

Todos consultados em 2026-11-26. Views arredondadas pelo YouTube. "Mediana" é a das posições 6 a 40 da aba.

### Grupo A, pt-BR

| Canal | Inscritos | Mediana | Observação |
| :--- | ---: | ---: | :--- |
| [VGRN](https://www.youtube.com/@oProfessorDeQuaseTudo/shorts) | 9.790 | 110.000 | Cartum próprio, "Como seria ser o X de Blue Lock?". 20 Shorts |
| [pixel geekBr](https://www.youtube.com/@pixelgeekBr/shorts) | 7.060 | 67.000 | Pixel art; ver a ficha acima |
| [Moldado.](https://www.youtube.com/@nezimode/shorts) | 9.020 | 61.000 | "Por que o Infinito do Gojo para uma bala mas deixa a luz passar?"; ilustração não oficial |
| [Física Shonen](https://www.youtube.com/@FisicaShonen/shorts) | 3.310 | 42.000 | **Pixel art** com "Por que…/Como…" de física. 24 Shorts; máximo de 475 mil ("Por que o titã não quebra as pernas?") |
| [Explicando Poderes](https://www.youtube.com/@explicandopoderes/shorts) | 11.100 | 30.000 | Ilustração simples própria, "por que X" |
| [Poder na Real](https://www.youtube.com/@podernareal/shorts) | 3.490 | 25.000 | Cartum, "Expectativa vs realidade" |
| [Física Bugada](https://www.youtube.com/@FisicaBugada/shorts) | 645 | 13.000 | Cartum gerado, "E se você tivesse o poder X no churrasco?" |
| [Anima Chronicles](https://www.youtube.com/@AnimaChronicles_Tv/shorts) | 2.660 | 13.000 | Personagens em chibi |
| [Curiosidades Supimpas](https://www.youtube.com/@curiosidades.supimpas/shorts) | 528 | 6.100 | Cartum próprio; curiosidades misturadas |
| [buckyB](https://www.youtube.com/@PbuckyB/shorts) | 149 | 1.550 | "A física por trás do Clivar do Sukuna" |
| [Ciência Otaku](https://www.youtube.com/@cienciaotakubr/shorts) | 20 | 1.400 | Ilustração, ciência com anime |
| [Hayato Animes](https://www.youtube.com/@HayatoAnimes/shorts) | 1.700 | 1.400 | Arte de personagens com cara de gerada |
| [Anime é ciência · Servokind](https://www.youtube.com/@servokindbr/shorts) | 154 | 632 | Ilustração, "Naruto: correr com os braços pra trás é mais rápido?" |

### Grupo A, inglês

| Canal | Inscritos | Mediana | Observação |
| :--- | ---: | ---: | :--- |
| [Yasseruto](https://www.youtube.com/@Yasseruto/shorts) | 62.300 | 1.100.000 | "How X Actually Works" / "The Real Science of X". 22 Shorts; máximo de 3,4 milhões ("How Observation Haki Works in Real Life"). Tem "It Took Minato 3 Years to Make This Ball (Rasengan)", com 361 mil |
| [lingwost](https://www.youtube.com/@lingwost/shorts) | 23.300 | 212.000 | Animação própria (`#animation`), quase tudo de JoJo: "Why is this Stand so annoying?" |
| [AstrozVFX](https://www.youtube.com/@AstrozVFX/shorts) | 45.700 | 181.000 | JJK "explained" com personagens desenhados próprios |
| [Silenthys](https://www.youtube.com/@Silenthys/shorts) | 33.300 | 102.000 | `#animeexplained`: "The math behind Hakari's jackpot", "The physics of Yuki's Star Rage" (430 mil), "Why the Rasengan should be impossible" (35 mil) |
| [Kael](https://www.youtube.com/@1009kal/shorts) | 3.440 | 16.000 | "How X Works \| Jujutsu Kaisen Explained" |
| [Simply Unknown](https://www.youtube.com/@unknown_wxrlds/shorts) | 233 | 3.350 | Cartum, "How can Brook run on water?" |
| [Power Side Effects](https://www.youtube.com/@PowerSideEffects/shorts) | 69 | 1.600 | Arte gerada, "What X would actually do to your body" |
| [Shonen Science](https://www.youtube.com/@ShonenScienceTV/shorts) | 47 | 1.450 | Cartum próprio |
| [PowerSci](https://www.youtube.com/@powersci/shorts) | 35 | 1.400 | Cartum, "X Is Real" |
| [Crazy_Facts17](https://www.youtube.com/@crazy_facts1708/shorts) | 94 | 1.082 | Boneco de palito |
| [Hashira Mindset](https://www.youtube.com/@HashiraMindset/shorts) | 21 | 999 | Cartum, psicologia |
| [Anime Mythora](https://www.youtube.com/@AnimeMythora/shorts) | 80 | 843 | Arte gerada |
| [HiratoBuh](https://www.youtube.com/@HiratoBuh/shorts) | 1.900 | 712 | "X Would Actually KILL You" |
| [pacify_onepiece](https://www.youtube.com/@pacify_onepiece/shorts) | 4 | 160 | Arte gerada |

### Grupos B e C

- **B pt (15):** Radar Anime (947 mil inscritos; mediana de 390 mil), Time Trends (1,44 milhão; 248 mil),
  Johnny Joãoestrela (121 mil; 210 mil; títulos originais em pt sobre JoJo), Pirata Nation (148 mil), Animaginize
  (143 mil), A1zen - Shorts (49 mil), Zé dos animes, Cortes Do Kamuz, OTAGUST, Player Solo (1,79 milhão de
  inscritos; mediana de só 29 mil), Moving Quotes (ex-Animes Kali), Teeko Anime, Nerd Lane Beyond, Miso Explica e
  Mente Anime.
- **B en (10):** Ablaze.c7 (622 mil), xForts (554 mil), everwhat (210 mil), NCHammer 23, Anime Theory Vault,
  Viltrumnite, Cloudvale, Mr Mg Explain, Parzey Panels e Anime Lore Daily.
- **C en (8):** Insert Prompt (46 mil), Pixel Art Motion, Warp Dive e Eight Bit Fables, todos histórias de
  objetos em pixel art com o mesmo molde de título "The X Nobody… | Pixel Art #Shorts". Também Animator of how,
  BrainFood, IF Canon e AnimeScienceLabTV.
- **C pt (5):** Prof. Paulo Diniz (3,3 mil; física com anime, rosto em cena), Professor Marcos Vitsil, Curi PoP,
  CurioMics e Hipotrixa.
- Números exatos e links por vídeo estão em `demanda.csv`.
- O Pixel Art Motion tem títulos em inglês e em espanhol (oEmbed).

### Coincidências de pauta

Coincidência de pauta entre canais (fato; a interpretação está em Inferências):

| pixel geekBr (pt) | Silenthys (en) |
| :--- | :--- |
| "A matemática por trás do jackpot do Hakari" | "The math behind Hakari's jackpot" |
| "A física por trás da Fúria Estelar da Yuki Tsukumo" | "The physics of Yuki's Star Rage" |

- A Física Shonen também tem "Por que a ciência do Kashimo perdeu pro jackpot do Hakari?".

### Ferramenta e coleta

- Listas por `yt-dlp --flat-playlist` na aba /shorts de cada canal (até 45 itens).
- Idioma conferido pelo oEmbed em 2 títulos por canal e nos 22 do pixel geekBr.
- Formato classificado por 1 a 2 miniaturas por canal (`i.ytimg.com/vi/<id>/hqdefault.jpg`).
- Canais achados pela busca do YouTube (`/results`, `hl=pt-BR&gl=BR` e `hl=en&gl=US`, 16 consultas). Os IDs dos
  Shorts saíram do HTML e o canal de cada um saiu do oEmbed (406 Shorts).
- Um HTTP 429 ("Sign in to confirm you're not a bot") apareceu na página individual de um vídeo, ao tentar ler a
  data e as faixas de áudio. A coleta de páginas de vídeo parou ali. As listas e o oEmbed seguiram respondendo.

## Inferências

- *Inferência:* **o pixel geekBr parece adaptar ao pt a pauta do Silenthys** (en, canal mais antigo). Pelo menos
  dois títulos são tradução quase literal e a franquia dominante (JJK) é a mesma. Não há prova de que sejam do
  mesmo dono.
- *Inferência:* **a pixel art do pixel geekBr e da Física Shonen parece gerada por IA.** Pelas miniaturas: grade
  de pixels irregular, detalhe e degradê de pintura dentro do "pixel" e cenários complexos. Somado a 2 vídeos por
  dia num canal de 17 dias, é sinal de produção em série. Não foi possível ouvir a voz (sem download), então TTS
  não foi conferido.
- *Inferência:* a maior parte do grupo A usa arte gerada, não animação feita à mão. A exceção visível é o
  lingwost, com animação própria.
- *Inferência:* as histórias em pixel art do grupo C en (Insert Prompt, Warp Dive, Eight Bit Fables, Pixel Art
  Motion) parecem uma fazenda de conteúdo. Molde de título idêntico, arte parecida, Pixel Art Motion em dois
  idiomas e canais com poucas centenas de inscritos e milhares de views.
- *Inferência:* **"pixel art" sozinho não é o que traz audiência.** O que os canais grandes do A têm em comum é
  a pergunta "como funciona / a física por trás" sobre poder de franquia quente (JJK, JoJo, Dragon Ball,
  One Piece, Naruto). O pixel geekBr e a Física Shonen mostram que a pixel art cabe no formato.
- *Inferência:* a demanda em inglês é maior no topo (p90 do A en de 203 mil; Yasseruto acima de 1 milhão). Mas a
  mediana do A en é baixa porque a busca trouxe muitos canais novos e sem tração. Entrar em inglês é mais
  "tudo ou nada" que em pt.
- *Inferência:* em pt, o espaço "física de anime" ainda tem poucos canais com tração (3 a 4). Mas o pixel geekBr
  sozinho já soma 2,5 milhões de views em 17 dias e publica 2 por dia. Quem entrar agora disputa a mesma pauta
  (JJK, JoJo) com um canal que pode virar o dono do nicho.

## Lacunas

- **Sem idade dos vídeos.**
  - A aba de Shorts não traz data no modo plano e a página do vídeo deu 429. A janela é "posições 6 a 40 na
    aba", não "14 a 180 dias".
  - O `medianas.py` da skill aceitou o CSV, mas não contou nenhum vídeo (filtra por `idade_dias_aprox`, que ficou
    vazio). As medianas vêm do script próprio `build_csv.py`, no scratchpad
    (`/tmp/claude-1000/-home-viniciusk-projetos-auto-play/18685b23-0b1c-457d-ac9c-7fc2e6498528/scratchpad/scripts/build_csv.py`).
  - Em canais que postam muito, a posição 40 pode ter só semanas. Em canais que postam pouco, pode ter um ano.
- **Coluna `titulo` do CSV** vem do yt-dlp sem `hl` e pode estar traduzida para o inglês (caso do pixel geekBr e
  de canais pt com tradução de título). O idioma do canal na coluna `idioma` saiu do título original lido pelo
  oEmbed.
- **Social Blade** respondeu 403. Não há estimativa de terceiros para crescimento ou receita.
- **Formato e uso de IA** foram classificados por 1 a 2 miniaturas e pelo título, sem assistir. Voz TTS não foi
  conferida. Alguns canais têm classificação incerta: AstrozVFX, Viltrumnite, Player Solo (miniatura com cara de
  arte gerada, posto no B) e Miso Explica (narrador próprio sobre quadros do anime, posto no B).
- **Viés de amostra:**
  - A busca é personalizada pela região do IP. A amostra vem da busca, não de um censo.
  - O grupo A en tem muitos canais minúsculos achados por consultas de nicho, e isso puxa a mediana para baixo.
  - Há viés de sobrevivência nos grandes.
- **Faixas de áudio:** não se conferiu se o pixel geekBr tem dublagem automática em inglês. Os títulos traduzidos
  sugerem que ele mira o público em inglês pela tradução, mas a faixa de áudio não foi vista.
- **Views não são receita.** Shorts de anime com arte gerada podem cair na política de conteúdo "inautêntico" ou
  repetitivo do YPP. Este ângulo não avaliou direitos nem monetização.
- **Canais do grupo A com janela pequena** (5 a 11 Shorts: Power Side Effects, PowerSci, pacify_onepiece, Ciência
  Otaku, buckyB, Curiosidades Supimpas, Anima Chronicles) pesam igual aos outros na mediana do grupo.
