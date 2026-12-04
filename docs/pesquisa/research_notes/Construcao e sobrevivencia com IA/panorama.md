# Panorama de canais: construção e sobrevivência (real × IA)

Ângulo 1 de 4 da validação de nicho. Consulta feita em **2026-11-26**, sem login, com `yt-dlp` (busca `ytsearch`,
listas `/videos` e `/shorts`) e o feed RSS público de cada canal (`https://www.youtube.com/feeds/videos.xml?channel_id=<id>`).
Dados brutos por vídeo em `panorama.csv`, na mesma pasta (641 linhas: até 10 longos e 10 Shorts mais recentes por canal,
47 canais).

Legenda da coluna `ia_ou_real` do CSV: `real` (gravação real), `real_encenado` (gravação real de obra montada para a
câmera, padrão Camboja/Vietnã: "piscina subterrânea com tobogã"), `reupload` (compilação de vídeos de outros canais),
`ia_declarada` (a descrição dos vídeos diz que a imagem é gerada por IA), `provavel_ia` (sem aviso, mas com sinais
indiretos; ver Inferências), `misto` (voz sintética com imagem real), `indefinido`.

## Conclusão

**Canal novo dedicado em pt-BR com clipes do Flow: não recomendo.** **Série dentro do Cena e Conceito: dá para testar
com um episódio, usando os clipes como ilustração de um ensaio narrado**, e não como o produto em si.

Os motivos, cada um apoiado nos Fatos abaixo:

1. O público é enorme, mas é da **gravação real**. A mediana dos 10 longos mais recentes é de 1,85 mi de views no
   Polissya Bushcraft e de 1,1 mi no Primitive Technology. Os canais que viraram com clipes de IA no mesmo molde
   ("N dias construindo X com ferramentas primitivas") **cresceram e caíram em menos de um ano**: o Primitive Wild
   Build (criado em 27/08/2025) tem 29 mi de views no 2º vídeo do canal e mediana de 1.650 views nos 10 mais recentes.
   O Ancient Builders (criado em 18/09/2025) foi de 251 mil para 893.
2. A IA que ainda se sustenta é outra coisa: **história em estilo Ghibli com família e ASMR** (Ghibli Cozy ASMR, 28,5
   mil de mediana recente, publicação quase diária de vídeos de ~9 min). Os canais que entraram depois ficam em
   centenas ou poucos milhares de views, e já existem vários tutoriais do tipo "como fazer vídeos de sobrevivência
   com IA", um deles com 283 mil views.
3. Em pt-BR **não achei nenhum canal de construção com IA acima de 101 inscritos**. Os canais pt-BR que funcionam
   nesse público têm uma pessoa real e voz: ABRIGOS e SOBREVIVÊNCIA (18,2 mil inscritos), Davi Moura (147 mil), Rick
   Miranda e Vitória (355 mil) e Sobrevivencialismo (2,97 mi).
4. A cota não acompanha o ritmo do nicho. 33 clipes de 10 s dão cerca de 5,5 min de imagem por mês. Os canais de IA
   que tiveram resultado publicam vídeos de 9 a 54 min quase todo dia.
5. O ângulo "Idade Média" também já tem fábrica de IA em pt-BR. O Reconstrução do Passado ("Reconstrução com IA",
   criado em 07/03/2026, 195 vídeos) caiu de 116 mil de mediana nos 10 vídeos mais antigos para 2,7 mil nos 10 mais
   recentes. Em compensação, o tema tem âncora real: o Gesiþas Gewissa tem 1,7 mi de views em "I Built a Medieval
   House Using Primitive Techniques", e o Idade Média já é o assunto que lidera o Cena e Conceito (memória do
   projeto, não medido aqui).

## Fatos (URL e data de consulta: 2026-11-26)

Notas sobre os números. As views das listas de canal vêm arredondadas pelo YouTube (ex.: "1.1M"); as do RSS são
exatas, mas só cobrem os 15 envios mais recentes. "Criado" é a data `published` do feed RSS; conferi um caso contra a
página "Sobre" (ABRIGOS e SOBREVIVÊNCIA: RSS 2025-06-16, página "Joined Jun 16, 2025"). Inscritos são o
`channel_follower_count` da página do canal, também arredondado. "Mediana 10" é a mediana de views dos 10 longos mais
recentes da aba Vídeos. "Ritmo" é o intervalo coberto pelos 15 envios mais recentes do RSS (longos e Shorts juntos).

### (a) Gravação real: construção primitiva, bushcraft e cabana

| Canal | URL | Inscritos | Criado | Ritmo (15 envios) | Mediana 10 | Duração típica | Shorts |
|---|---|---|---|---|---|---|---|
| Primitive Technology | https://www.youtube.com/@primitivetechnology9550 | 11 mi | 2015-05 | 2025-07-31 → 2026-10-01 (~1/mês) | 1.100.000 | 14 min | quase nenhum |
| Polissya Bushcraft | https://www.youtube.com/@PolissyaBushcraft | 1,32 mi | 2023-06 | 2025-11-22 → 2026-10-24 | 1.850.000 | 46 min | não |
| My Self Reliance | https://www.youtube.com/@MySelfReliance | 2,21 mi | 2013-04 | 2026-10-18 → 2026-11-26 | 120.000 | 30 min | sim (med. 23 mil) |
| Ben Kilner | https://www.youtube.com/@ben-kilner | 517 mil | 2024-02 | 2025-09 → 2026-11 | 617.000 | 15 min | sim (med. 73 mil) |
| Lesnoy | https://www.youtube.com/@lesnoy | 897 mil | 2020-12 | 2026-09-19 → 2026-11-24 | 126.000 | 32 min | não |
| Cyprien Outdoor Adventures | https://www.youtube.com/@CyprienAdventures | 2,93 mi | 2016-09 | 2026-07 → 2026-11 | 38.500 | 23 min | sim |
| Gesiþas Gewissa (medieval real) | https://www.youtube.com/@gesithasgewissa | 130 mil | 2021-06 | 2025-09 → 2026-09 (~1,3/mês) | 80.000 | 17 min | não |
| Bushcraft Farm (Vietnã) | https://www.youtube.com/@BushcraftFarm1 | 205 mil | 2025-07-29 | 2026-09-27 → 2026-11-24 (~2/semana) | 283.000 | 46 min | não |
| Mr Deep (Vietnã) | https://www.youtube.com/@mrdeep-survival | 189 mil | 2023-10 | 2026-10-22 → 2026-11-26 | 111.000 | 32 min | não |
| Silver Star | https://www.youtube.com/@Silver_Star_Ra | 106 mil | 2023-01 | semanal | 189.500 | 27 min | sim |

**pt-BR, gravação real** (bushcraft, vida no campo, bioconstrução, preparo):

| Canal | URL | Inscritos | Criado | Mediana 10 | Duração típica | Shorts |
|---|---|---|---|---|---|---|
| ABRIGOS e SOBREVIVÊNCIA (Bushcraft) | https://www.youtube.com/@Abrigosesobrevivencia | 18,2 mil | 2025-06-16 | 7.700 | 31 min | 512 Shorts, mediana 2.200 |
| DIVERSÃO E AVENTURA | https://www.youtube.com/@diversaoeaventura33 | 114 mil | 2022-06 | 108.000 | 40 min | poucos |
| Davi Moura (cabana) | https://www.youtube.com/@DaviMoura.Cabana | 147 mil | 2024-01 | 80.000 | 14 min | sim (med. 34,5 mil) |
| Rick Miranda e Vitória | https://www.youtube.com/@Rickmirandaevitoria | 355 mil | 2024-03 | 195.500 | 29 min | sim (med. 238 mil) |
| Sobrevivencialismo | https://www.youtube.com/@Sobrevivencialismo | 2,97 mi | 2011-08 | 171.000 | 17 min | sim |
| Chico Abelha (pau a pique, casas) | https://www.youtube.com/@chicoabelha | 1,91 mi | 2007-11 | 72.000 | longos, inclui lives | sim |
| Entre Pra Morar (obra) | https://www.youtube.com/@EntrePraMorar | 165 mil | 2019-08 | 13.500 | 10 min | sim |
| Polissya Bushcraft Portuguese (dublagem) | https://www.youtube.com/@PolissyaPortuguese | 5 | 1º envio em 2026-11-25 | 1.100 (1 vídeo) | 26 min | não |

- Vídeos mais vistos de todos os tempos (lista completa da aba Vídeos ordenada por views). **Primitive Technology**:
  "Tiled Roof Hut", 91 mi (`P73REgj-3UE`); a mediana dos 10 mais antigos é de 15 mi e a dos 10 mais recentes, de
  1,1 mi. **Polissya**: "Building a Warm and Cozy Hollow…", 34 mi (`rhrh8LU1lDU`); a mediana dos 10 mais recentes
  (1,85 mi) é **maior** que a dos 10 mais antigos (1,15 mi). **ABRIGOS e SOBREVIVÊNCIA**: "CONSTRUÍ MEU ABRIGO BEM
  seguro E A NOITE A ONÇA ESTURROU…", 762 mil (`CYvFFeAaT94`). **Gesiþas Gewissa**: "I Built a Medieval House Using
  Primitive Techniques | Start to Finish", 1,7 mi (`7yFuT9Wu5Xg`).
- O feed RSS do Cyprien Outdoor Adventures descreve o formato assim: "An immersive silent POV bushcraft experience…
  No talking, just nature, tools, and construction" (vídeo mais recente).

### (a') Gravação real encenada (obra montada para a câmera) e (r) reupload

| Canal | URL | Inscritos | Criado | Mediana 10 | Observação |
|---|---|---|---|---|---|
| Survival Builder | https://www.youtube.com/@SurvivalBuilder | 12 mi | 2015-07 | 987.000 | descrições com "real life construction" |
| The Survival | https://www.youtube.com/@TheSurvival | 2,63 mi | 2018-11 | 1.675.000 | "Real Life Build at 3x Speed"; topo de 124 mi (`vjjshcZoQxw`); a mediana dos 10 mais recentes (1,675 mi) supera a dos 10 mais antigos (97,5 mil) |
| Mr. Tfue | https://www.youtube.com/@MrTfue | 8,51 mi | 2018-01 | 604.050 | hoje publica documentário pré-histórico |
| Primitive Survival Tool | https://www.youtube.com/@PrimitiveSurvivalTool | 6,62 mi | 2015-12 | 68.500 | |
| Construções Primitivas - Oficial (pt) | https://www.youtube.com/@construcoesprimitivas-ofic1074 | 14,4 mil | 2015-01 | 5.500 | compilação, último envio em 2022-05 |
| Quantum Makers (reupload com crédito "by @…") | https://www.youtube.com/@QuantumMakers | 19,3 mi | 2015-06 | 1.500.000 | |
| AKLA GELEN (reupload) | https://www.youtube.com/@aklagelen | 1,11 mi | 2016-11 | 106.500 | |
| Lesnoy_Craft (reupload/dublado em pt) | https://www.youtube.com/@lesnoy_craft8607 | 470 mil | 2022-01 | 80.000 | |

### (b) Imagem gerada por IA (declarada na descrição) e provável IA

| Canal | URL | Inscritos | Criado | Longos | Mediana 10 recentes | Mediana 10 antigos | Maior vídeo | Duração | Aviso de IA visto no RSS |
|---|---|---|---|---|---|---|---|---|---|
| Ghibli Cozy ASMR | https://www.youtube.com/@Ghibli-ASMR01 | 21,9 mil | 2026-01-05 | 72 | 28.500 | 58.000 | 1,5 mi (`3gcqolyhfMo`, 4º vídeo do canal) | ~9 min | "customized AI rendering workflows" |
| Coca & Ken Cozy | https://www.youtube.com/@cocakencozy | 11,4 mil | 2026-03-25 | 140 | 2.300 | 4.600 | 561 mil (`gkk258WochY`) | ~14 min | "AI", "animated", "fictional" |
| Ghibli Survival Valley | https://www.youtube.com/@GhibliSurvivalValley | 4,47 mil | 2026-04-11 | 21 | 7.850 | 26.000 | 575 mil (`WHOTyNb6vIM`) | ~12 min | "AI-generated visuals"; parado desde 2026-05-24 |
| Survival Bushcraft 4k Cinematic | https://www.youtube.com/@SurvivalBushcraft4kCinematic | 87 | (2019; 1º longo de IA em 2026-04) | 5 | 383 | — | 2.000 | ~4 min | "4k AI Cinematic"; lista de ferramentas com o texto "[Insert Tool like … Kling]" esquecido na descrição |
| SoloAIBushcraft | https://www.youtube.com/@SoloAIBushcraft | 8 | 2026-01-19 | 5 | 40 | — | 654 | ~5 min | "This video is AI-generated"; parado desde 2026-02-20 |
| Slow Chronicle (narrado) | https://www.youtube.com/@SlowChronicle | 1,02 mil | (2019) | 34 | 1.900 | 128 | 127 mil (`VvI0KOOO4bg`) | ~11 min | "AI", "fictional", "generated" |
| **Primitive Wild Build** (provável IA) | https://www.youtube.com/@PrimitiveWildBuild | 295 mil | 2025-08-27 | 140 | **1.650** | **309.500** | 29 mi (`bTYtLUBwAlg`, 2º vídeo do canal) | ~46 min | nenhum |
| **Ancient Builders** (provável IA) | https://www.youtube.com/@AncientBuilders-e1i | 74,7 mil | 2025-09-18 | 86 | **893** | **251.500** | 5,5 mi (`aCZ0tkS2OdI`) | ~54 min | nenhum |

**pt-BR com IA** (todos minúsculos):

| Canal | URL | Inscritos | Vídeos | Views |
|---|---|---|---|---|
| Impossible Builds ("ELE CONSTRUIU UMA CASA…", provável IA) | https://www.youtube.com/@Impossible-Builds2 | 48 | 10 longos e 7 Shorts | mediana de 899; máximo de 3.000 |
| OLHAR DE PÁSSARO ("Este vídeo foi criado com o uso de tecnologia de inteligência artificial (IA)") | https://www.youtube.com/@OLHARDEPASSARO-r6f | 101 | 2 | 17.000 em "Construindo casa na floresta: Mini casa em tronco de árvore (ASMR)" (`fJVbh914Sw4`) |
| EvoluiCasa ("criados com o apoio de softwares de IA") | https://www.youtube.com/@EvoluiCasa | 40 | 2 longos e 13 Shorts | máximo de 1.400 no longo e 17.000 no Short |
| Nature's Odyssey (compilação, indefinido) | https://www.youtube.com/@n_Odyssey | 299 | — | mediana de 58; parado desde 2025-02 |

- Títulos recentes do Primitive Wild Build e do Ancient Builders mostram estruturas fantasiosas no mesmo molde:
  "190 Days Building a Clay Fighter Jet House in the Jungle…", "220 Days Building Anglerfish Waterpark with Glowing
  Lure…", "190 Days Building the World's Biggest Clay Hornet Pool House…". Os 15 envios do RSS de cada um caem em 15
  dias seguidos (12/11 a 26/11/2026), cada vídeo com 45 a 54 min.
- Tutoriais "como fazer" do formato, achados pela busca `ytsearch` "How to Make AI Survival ASMR Videos": "How to
  Make AI Survival ASMR Videos in 2026 – New Viral Niche Exploding Right Now" (`rPKTBKxeJN8`, 283.130 views); ZONETEK
  DHEER (`AGUzrYD_WCY`, 26.733); Lucas AI, "How to Build a Viral Forest Survival ASMR Channel Using AI (Full System)"
  (`UnbCT-SoIb0`, 26.280); Technical Mukut (`7Gq1Zc_IVqM`, 14.354); AI Maskman (`IqjHWNM46t4`, 11.159); Auto Flow,
  "How I Make AI Caveman Videos With AutoFlow Studio + Google Flow + Veo 3" (202). Em pt-BR, Zoom Shorts, "Como eu
  faço dinheiro com vídeos de sobrevivência GHBLI…" (`73dLsW_M5CU`, 220).

### (c) Misto e o ângulo medieval

| Canal | URL | Inscritos | Criado | Longos | Mediana 10 recentes | Mediana 10 antigos | Maior vídeo | Como é feito |
|---|---|---|---|---|---|---|---|---|
| Reconstrução do Passado (pt) | https://www.youtube.com/@reconstrucaodopassado | 70 mil | 2026-03-07 | 195 | 2.700 | 116.000 | 591 mil, casa em Pompeia (`n3RtYj3NgYM`) | "Reconstrução com IA" |
| Reconstrução Histórica (pt) | https://www.youtube.com/@ReconstruçãoHistórica | 71,2 mil | 2021-10 | 284 | 2.100 | 1.095 | 800 mil, castelo medieval (`2dqGsuQrxeM`) | "Recriação com IA" |
| The Dark Sigil PT | https://www.youtube.com/@TheDarkSigilPT | 14,6 mil | 2025-07 | — | 1.326 | — | 84 mil, "Building a castle in the Middle Ages…" (`VzsX25NC1cY`) | IA citada no vídeo de Pompeia; parado desde 2026-03 |
| Medieval Way | https://www.youtube.com/@MedievalWay | 180 mil | 2025-11-01 | 243 | 4.650 | 67.000 | 3,9 mi (`YtWokSMmC3Q`, pão) | narrado, sem rosto (indefinido) |
| Medieval Wisdom | https://www.youtube.com/@MedievalWisdom | 151 mil | (2011) | — | 6.450 | — | 153.842 na busca (`How Medieval Masons…`) | "the narration is a synthetic voice. The picture is mostly licensed photographs… plus… our own diagrams" |

- Buscas sobre o tema medieval (`ytsearch`, 2026-11-26). "How Medieval Peasants Built Their Homes Using Only Natural
  Materials" (Medieval Wisdom): 9.897 views. "Medieval Construction: How Communities Built Castles In The Middle Ages"
  (Timeline): 2.059.001. "I Rebuilt a 10,000 Year Old House - 80 Day Timelapse" (Ben Kilner): 2.376.773. "A Dura
  Realidade de Construir uma Casa na Idade Média" (The Dark Sigil PT, `pViYdd4Wtt8`): 9.876. "12 Maneiras que Faziam
  as Casas Medievais Durarem Séculos" (Segredos da Idade Média): 22.
- Pau a pique em pt-BR (`ytsearch` "casa de pau a pique construção"). "CONSTRUÇÃO DE PAU A PIQUE PASSO A PASSO
  COMPLETO" (Conhecimentos Antigos): 107.921. "De BARRO e PALHA a Um Lar Acolhedor…" (Ser Cósmico): 149.380. "MINHA
  CASINHA DE PAU A PIQUE NA MONTANHA" (Chico Abelha): 187.801. Vídeo da Terra Rosana sobre casa de barro: 6.816.620.

## Inferências

1. **A IA copiou o molde dos canais "encenados" do Sudeste Asiático, e a cópia perdeu fôlego.** Primitive Wild Build
   e Ancient Builders repetem títulos e temas do The Survival e do Survival Builder (piscina subterrânea, tobogã, "N
   Days Building"). Classifico os dois como provável IA porque publicam um vídeo de 45 a 54 min por dia, cada um
   "construindo por 190 a 300 dias" estruturas como avião de caça de argila ou peixe-pescador com isca luminosa, o que
   uma obra real não acompanharia. Não assisti aos vídeos, então isso é inferência. Os dois tiveram o pico nos
   primeiros envios e hoje fazem cerca de 0,5% daquilo. Os originais encenados seguem fortes (mediana recente de 1,7
   mi no The Survival). O público não cansou do tema; parece ter parado de receber, ou de clicar, a versão gerada. A
   causa (recomendação, política de conteúdo inautêntico ou fadiga) não está provada aqui.
2. **O que ainda rende com IA é narrativa, não processo de obra.** Ghibli Cozy ASMR e Coca & Ken contam uma história
   (família presa na nevasca, bunker, zumbis) em estilo de animação, e não fingem filmagem real. Mesmo assim, os
   recém-chegados (Coca & Ken, Ghibli Survival Valley, SoloAIBushcraft) estão em 40 a 8 mil views, e o Ghibli Survival
   Valley parou depois de 21 vídeos. Os tutoriais com centenas de milhares de views indicam muita gente entrando ao
   mesmo tempo.
3. **pt-BR está vazio de IA porque não deu certo, não porque ninguém tentou.** Há pelo menos 4 tentativas
   minúsculas. Os canais pt-BR que somam audiência no tema têm rosto, voz e lugar real (ABRIGOS, Davi Moura, Rick
   Miranda, Sobrevivencialismo). O espectador brasileiro desse nicho parece buscar a pessoa. Os canais grandes
   estrangeiros abrindo versão dublada (Polissya Portuguese, 1 vídeo, 1,1 mil views) vão disputar o mesmo espaço com
   filmagem real.
4. **A cota de 33 clipes de 10 s inviabiliza o formato que funcionou.** Um vídeo de 9 min estilo Ghibli Cozy pede
   ~54 clipes sem repetir; o molde "N dias construindo" pede 45 min. Com a cota, sai no máximo um longo curto por mês
   ou meia dúzia de Shorts, contra concorrentes que publicam todo dia. Mesmo que a qualidade do Veo fosse igual,
   volume e frequência perdem.
5. **Para o Cena e Conceito, construção medieval cabe como tema de ensaio e não como formato.** O Idade Média já
   funciona no canal (memória do projeto), e há demanda medida no tema (Gesiþas Gewissa com 1,7 mi, Timeline com 2
   mi). Os canais pt-BR de "reconstrução com IA" despencaram (Reconstrução do Passado, de 116 mil para 2,7 mil), o que
   sugere que a imagem gerada sozinha não segura. O diferencial possível é o roteiro com fontes do canal, com 6 a 10
   clipes do Flow como B-roll ilustrativo de um ensaio de ~8 min. Isso exige o aviso de conteúdo sintético realista
   (CLAUDE.md §2.4) e respeita o veto a "sobrevivência recente" (o tema aqui é histórico).
6. Os vizinhos com público parecido são, por ordem de força medida: bushcraft e abrigo real (Polissya), construção
   primitiva real (Primitive Technology, Ben Kilner), homestead do Sudeste Asiático (Bushcraft Farm, Mr Deep), cabana
   e off-grid (My Self Reliance, Lesnoy), medieval real (Gesiþas) e, em pt-BR, preparo e sítio (Sobrevivencialismo),
   vida simples (Davi Moura, Rick Miranda) e bioconstrução (Chico Abelha). Em todos, o que se vê é gente de verdade.

## Lacunas

- **Não assisti a nenhum vídeo.** Os sinais visuais de produção em série com IA (cortes de 8 a 10 s, rostos que
  mudam, texto quebrado) **não foram conferidos**. A classificação vem do aviso na descrição (RSS), dos títulos e da
  cadência. O YouTube bloqueou a leitura das páginas de vídeo com `yt-dlp` sem login (HTTP 429 e "Sign in to confirm
  you're not a bot"), então também não li o selo de "conteúdo alterado ou sintético" de cada vídeo.
- Os casos "provável IA" (Primitive Wild Build, Ancient Builders, Impossible Builds) e os "indefinidos" (Mr survival:
  64,2 mil inscritos, criado em 2024-12, maior vídeo com 9,7 mi; Medieval Way; Archaeo Girl) precisam de uma olhada
  humana em 1 ou 2 vídeos de cada.
- Views das listas de canal são arredondadas; inscritos também. Não consultei Social Blade nem outra fonte de
  terceiros, então não há estimativa de receita, RPM ou curva de inscritos.
- A causa da queda dos canais de IA (algoritmo, política de "conteúdo inautêntico" do YPP, desmonetização ou
  fadiga) não foi verificada; fica para o ângulo de direitos e monetização.
- A busca do YouTube favorece o que já é popular. Canais de IA pequenos e recentes estão sub-representados, e pode
  haver canais pt-BR de IA que não apareceram nas 15 primeiras posições das buscas feitas.
- TikTok, Instagram e Kwai não foram olhados. Shorts foram medidos só na amostra de 10 por canal.
- Não medi a aba "Mais populares" pela interface. Usei a lista completa da aba Vídeos ordenada por views (21 canais),
  que dá o mesmo topo.
