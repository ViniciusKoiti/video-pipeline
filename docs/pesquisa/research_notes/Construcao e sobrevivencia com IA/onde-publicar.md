# Construção e sobrevivência com IA: onde publicar (ângulo 3 de 4)

Consulta: 2026-11-26. Números do YouTube vieram do `yt-dlp` sem login (busca `ytsearch` e abas de canal em modo
plano, sem baixar vídeo); são contagens públicas do dia. A página de cada vídeo é
`https://www.youtube.com/watch?v=<id>`, a do canal `https://www.youtube.com/channel/<id>`. As páginas de vídeo
individuais deram 429/"confirme que não é robô" no meio da coleta, por isso data de envio e idioma de áudio ficaram
de fora.

## Conclusão

1. **Plataforma: YouTube longo é onde o nicho rende; o volume de clipes do dono não chega lá.** Os vídeos que
   dominam as buscas têm de 20 a 45 min (alguns de 2 a 4 h) e somam de milhões a mais de um bilhão de views. Com 33
   clipes de 10 s por mês, o dono tem cerca de 5,5 min de imagem gerada por mês: dá para 5 a 10 Shorts de 30 a 60 s,
   ou para um longo de ~5 a 8 min só se a narração e outras imagens fizerem a maior parte do trabalho. Copiar o formato
   dominante (timelapse mudo de 30 min) não cabe nessa cota.
2. **pt-BR não está vazio: a demanda já é atendida por canais estrangeiros com título traduzido.** Buscas em
   português devolvem Polissya Bushcraft (1,32 mi de inscritos, mediana de 2,6 mi de views nos últimos 15 vídeos),
   Lesnoy_Craft e outros com títulos em português. Os canais nativos de "construção primitiva" são pequenos (14 a
   18 mil inscritos, mediana de 2,5 a 3,3 mil views), com acertos isolados acima de 1 mi.
3. **O subnicho "cabana/abrigo em timelapse" está saturado e desgastado.** O próprio autocompletar sugere
   "construção primitiva fake", "construcción primitiva falsa" e "primitive building behind the scenes exposed", e há
   vídeos de denúncia com 6 a 24 mi de views. Quem chega com IA declarada entra no ponto onde o público já desconfia.
4. **Os canais de IA declarada nesse nicho quase não têm audiência na amostra:** 2 a 654 views por vídeo e 115
   inscritos no maior que deu para medir.
5. **"Construção histórica explicada" (medieval, pau a pique, taipa, oca, palafita) não está vazia, mas ninguém
   venceu.** Há uma dúzia de canais faceless com nome em português e títulos multilíngues, com medianas de 5 a 3 mil
   views. A produção brasileira sobre técnicas regionais é amadora ou institucional, e a demanda de busca parece
   baixa (o autocompletar não devolveu nada para "casa de pau a pique").
6. **Como série no Cena e Conceito:** o ângulo histórico ("como se construía uma casa na Idade Média", "por que a casa
   de taipa durava") cabe na linha "como era ser X / Idade Média" que já lidera no canal (memória do diagnóstico de
   2026-11-14). O timelapse de sobrevivência mudo não cabe no público de 20 a 30 anos com desânimo nem no tom do canal.
   Recomendação deste ângulo: **não abrir canal novo pt-BR de sobrevivência com IA.** Se testar, faça Shorts de 30 a
   60 s de construção histórica narrada, como série dentro do Cena e Conceito, usando os clipes gerados como ilustração
   rotulada (regra 4 do CLAUDE.md).
7. **RPM (estimativa):** com 2 a 4,50 dólares de RPM no longo DIY em público dos EUA e um multiplicador de 0,2 a 0,35
   para o Brasil, o longo em pt-BR ficaria por volta de 0,40 a 1,60 dólar por mil views. O Short no Brasil rende cerca
   de 0,045 dólar por mil views. Shorts em pt-BR pagam quase nada; o retorno estaria no alcance e no funil para o longo.

## Fatos

### Buscas: autocompletar do YouTube

Endpoint público `suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=pt-BR`, consultado em 2026-11-26.

| Termo | Sugestões (seleção literal) |
| :--- | :--- |
| construção primitiva | "construção primitiva na floresta", "construção primitiva **fake**", "construção primitiva com bambu", "construção primitiva **real**", "construções primitivas abandonadas", "area secreta construção primitiva" |
| casa de pau a pique | **nenhuma sugestão** (lista vazia) |
| bushcraft | "bushcraft survival skills", "bushcraft camping", "bushcraft brasil", "bushcraft survival shelter", "bushcraft visual effects" |
| cabana na floresta | "com chuva", "filme", "minecraft", "com neve", "construindo", "filme de terror", "asmr", "brasil" |
| sobrevivência na selva | "amazônica", "completo", "ed stafford", "discovery completo", "jogo", "bear grylls", "roblox", "dose dupla" |
| como era construir na idade média | sem completar o termo; só "como era na idade média", "como era a vida na idade média", "como era a vida dos camponeses na idade média" |
| primitive building | "burn", "techniques", "house", "crocodile", "dog", "puppies", "**behind the scenes exposed**", "shorts" |
| survival shelter | "build", "design", "ideas", "**mod apk**", "building", "fire", "food", "storm" |
| taipa de pilão | "passo a passo", "casa", "moderna", "como fazer", "bioconstrução taipa de pilão", "forma para taipa de pilão" |
| construcción primitiva | "construcción primitiva **falsa**", "construcción de casas primitivas", "tecnologia primitiva construccion" |

O Google Trends (`trends.google.com/trends/api/explore`) respondeu **HTTP 429** em 2026-11-26. Não há dado de Trends.

### YouTube longo: quem aparece nas buscas (views do dia, duração em segundos)

Busca "construção primitiva" / "construcción primitiva" / "primitive building":

| Views | Duração | Canal | Título (truncado) | id |
| ---: | ---: | :--- | :--- | :--- |
| 1.592.931.163 | 1819 | Primitive Jungle Lifeskills | My Summer Holiday 155 Days Building 1M Dollars Water Slide Park… | P-j3S-Qvfo4 |
| 392.077.075 | 1086 | Mr.Heang Update | Spend 278 Days To Build A Dream Water Park | d6QXxMDp7Zg |
| 282.904.741 | 1565 | Mr.Heang Update | Building a Private Pool in a Luxury Underground House… | XyyeLpmPPPY |
| 38.925.850 | 1136 | Survival Skills Asia | Primitive Survival 4K Video - Build PYTHON House… | MRnORGSYGCQ |
| 24.609.633 | 985 | Primitive Survival Tool | [ Full Video ] Building Underground Private Living Room… | Gw4uQANQGMg |
| 18.206.082 | 1638 | Jungle Survival | Building a Primitive House With the most Beautiful… | u6PV-yNidbY |
| 16.906.088 | 2694 | Quantum Makers | How This Man Built a Stone House in the Forest… | j6CZwQHxqGA |
| 16.831.860 | 794 | Primitive Technology | Wood Ash Cement & Fired Brick Hut | eesj3pJF3lA |
| 13.915.109 | 13508 | Thành Triệu TV | Build houses, fish ponds… alone build life | H_g2ZaS23bU |
| 7.026.915 | 2557 | Primitive Wild Build | 300 Days Building a $1M Modern Luxury House Inside a Cave… | r0vBkQgd5h0 |
| 1.251.078 | 1565 | Primitive Builders (pt) | Construindo uma Casa luxuosa com Piscina na Floresta Parte 1 | Lsl9QHs17fk |
| 1.001.376 | 2197 | Construções Primitivas - Oficial (pt) | 100 Days Building A Modern Underground Hut… | x0vjGeCZpDw |
| 679.996 | 1741 | Ciudadanía Primitiva (es) | Como construir una casa con piscina y gimnasio en el bosque | bdSry8VOIqE |
| 27.480 | 982 | Nature's Odyssey (pt) | Construção Épica de Abrigo na Floresta… | ev7RnEhIdc8 |

Busca "cabana na floresta construindo" / "sobrevivência na selva construindo abrigo" / "survival shelter build":

| Views | Duração | Canal | Título (truncado) | id |
| ---: | ---: | :--- | :--- | :--- |
| 281.397.212 | 1248 | Cyprien Outdoor Adventures | Building complete and warm survival shelter… | skcqFTi3s_A |
| 76.508.361 | 1546 | Outdoor Boys | 3 Days in Arctic Survival Shelter… | iys_pmJSp9M |
| 42.043.727 | 5500 | My Self Reliance | Two Years Alone in the Wilderness… | AxM9FYSs8V4 |
| 18.633.588 | 2177 | Polissya Bushcraft | **Construindo um abrigo aconchegante**… (título em pt) | 3LziNDk4kng |
| 17.612.992 | 2375 | Polissya Bushcraft | **Construindo um abrigo secreto de sobrevivência**… | mu80vaqaEZg |
| 10.149.902 | 5024 | My personal journal outdoor | 6 months building cabin in the woods… | -L7SpPYJ-oE |
| 5.733.037 | 2231 | Sobrevivencialismo | TIMELAPSE: Cabin construction in the jungle… | YkJnMP9Ere8 |
| 3.198.323 | 1383 | Lesnoy_Craft | Building a Survival Shelter Alone in the Snowy Winter | GohLvXTHmcs |
| 2.227.908 | 414 | Discovery Brasil | Matt builds a shelter out of a tree trunk! | wRMMomUdibs |
| 1.102.040 | 3146 | Lesnoy_Craft | **Homem constrói casa de estilo bushcraft em 30 dias**… | 4IrxtPGukHU |
| 762.076 | 2216 | ABRIGOS e SOBREVIVÊNCIA (Bushcraft) (pt) | CONSTRUÍ MEU ABRIGO BEM seguro E A NOITE A ONÇA ESTURROU… | CYvFFeAaT94 |

Desgaste do formato (vídeos de denúncia):

| Views | Canal | Título | id |
| ---: | :--- | :--- | :--- |
| 24.360.710 | SunnyV2 | How Primitive Building Videos Are Staged | Hvk63LADbFc |
| 6.547.471 | penguinz0 | Most Primitive Building Videos Are Fake | 5Hc8do-BwlE |
| 6.374.090 | Wefere news | The Lies of Primitive Constructions (were false) | XNKIcnObkRY |
| 2.011.542 | The Sciencoder | PRIMITIVE BUILD: The Fake with 10M Subscribers | gsEOELSDZvI |
| 781.973 | kracc bacc | primitive building videos (40 s) | 8fsVDQrlpZc |
| 411.728 | Arttur (pt) | A farsa dos videos de construções primitivas | IQ39DDorKx4 |

### Canais: inscritos e mediana dos 15 últimos (aba Vídeos; aba Shorts quando acessível)

| Canal | Inscritos | Mediana dos longos | Máx. | Mediana dos Shorts | Observação |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Quantum Makers | 19.300.000 | 1.500.000 | 9.000.000 | — | compilações "start to finish" |
| Primitive Technology | 11.000.000 | — | — | — | referência original |
| Chico Abelha (pt) | 1.910.000 | 57.000 | 127.000 | 25.000 | rural/bioconstrução; pau a pique com 119 mil e 1,16 mi |
| Polissya Bushcraft | 1.320.000 | 2.600.000 | 9.300.000 | — | títulos aparecem em pt na busca pt |
| Primitive Wild Build | 295.000 | 1.900 | 2.600 | 21.000 | Shorts rendem ~10× a mediana dos longos recentes |
| Conhecimentos Antigos (pt) | 190.000 | 990 | 12.000 | 2.800 | hoje faz saúde; pau a pique com 108 mil |
| Reconstrução Histórica (nome pt) | 71.200 | 2.800 | 14.000 | — | títulos em inglês |
| ABRIGOS e SOBREVIVÊNCIA (pt, pessoa real) | 18.200 | 10.000 | 117.000 | 1.700 | |
| Primitive Builders (pt) | 17.100 | 3.300 | 1.200.000 | 2.300 | |
| The Dark Sigil (pt) | 14.600 | 1.900 | 24.000 | 4.100 | último: "Pompeii: Before the Disaster (AI Reconstruction)" |
| Construções Primitivas - Oficial (pt) | 14.400 | 2.500 | 1.000.000 | — | |
| Nos Caminhos Medievais (pt) | 11.900 | 880 | 10.000 | — | último: "10 técnicas de construção esquecidas…" |
| Arquivo Morto (pt) | 11.000 | 45.000 | 500.000 | — | "American builders thought Brazilian brick houses were PRIMITIVE" (132 mil) |
| Medieval Library | 2.700 | 1.400 | 9.600 | — | casas medievais de madeira e barro |
| Singularidade Infinita (pt) | 1.850 | 84 | 15.000 | 84 | |
| Impérios do Norte (pt) | 1.300 | 5.700 | 102.000 | — | casas medievais escandinavas |
| Vozes do Brasil Antigo (pt) | 1.010 | 117 | 1.600 | 11.600 (2 Shorts) | "How They Built Wattle and Daub Houses" com 2.183 |
| Nature's Odyssey (pt) | 299 | 59 | 27.000 | 235 | |
| Project AI from Zero (IA declarada) | 115 | 5 | 10 | — | "AI-Generated / Primitive Cavemen Build…" |
| Segredos da Idade Média (pt) | 104 | 5 | 295 | — | |
| Antes Que a Terra Esqueça (pt) | 36 | 134 | 230 | — | "Casa de taipa: 400 anos…" com 325 |

Outros vídeos com IA declarada (busca "AI generated survival shelter shorts", "primitive building AI generated"):
SoloAIBushcraft 654 e 40 views; Primitive Era AI 26; JUNGLE BUILD AI 2; Root and Roof 18; Beat Flicks 113;
Wild Toons AI 34; Stone Root Project 1.589. Contraexemplo: o tutorial "2 AI Tools to Create VIRAL Construction
Timelapse Videos In 3 Minutes" (ScalingwContent, 0szz_Qk6j_8) tem 90.556 views, o que indica muita gente tentando
o mesmo formato.

### Construção histórica e regional

- "construção medieval" (pt) devolve sobretudo Minecraft. Exceções em inglês: TA Outdoors, "Building a Medieval
  House | 10 Day Bushcraft Shelter Build", 22.243.507 views (tBiu1Emv31Q); Gesiþas Gewissa, "Building an Anglo-Saxon
  Pit House with Hand Tools", 1.127.089 views (3OjSGJ-LLLE); Canal Mundo Único, "Guédelon: O Castelo Medieval…",
  63.271 views (iyrihbzHcTU).
- "como construíam casas na idade média": Veronica Chiarelli, 97.405 views; Medieval Library, 165.708; Impérios do
  Norte, 102.579; Reconstrução Histórica, 40.994; Nos Caminhos Medievais, 10.893; The Dark Sigil ("A Dura Realidade
  de Construir uma Casa na Idade Média"), 9.876; Segredos da Idade Média, 22.
- Pau a pique: Chico Abelha, 119.576 e 158.025; Conhecimentos Antigos, 107.921 e 122.531; Ser Cósmico, 191.995;
  Entre Pra Morar, 35 a 58 mil.
- Taipa de pilão (história): todos abaixo de 3,2 mil, exceto Henrique Iwao ("Casas Bandeiristas, Módulo Didático:
  Taipa", 26.415).
- Oca: "Oca dos índios Mehinakus" (Casas na Terra), 110.111; Profe Gisi, 70.757; outros abaixo de 14 mil.
- Palafita: Câmera Record, 152.512; Bello Mundo, 137.654; Casa GNT, 86.010; o timelapse do Sesc Santos, 7.590.
- Observação de método: o `yt-dlp` mostrou títulos em inglês para canais com nome em português (ex.: Vozes do Brasil
  Antigo, Chico Abelha). Isso é compatível com título multilíngue, mas não conferi o idioma do áudio.

### Duração

Nos 40+ longos de topo listados acima, a duração vai de 414 s a 13.508 s; a maioria fica entre 1.000 e 3.000 s
(17 a 50 min). Única comparação Shorts × longos medida no mesmo canal: Primitive Wild Build, com mediana de 21.000
nos Shorts contra 1.900 nos longos recentes.

### TikTok, Instagram e Facebook

- Lead Stories, "Prebunk: Digging Into AI Videos Of Secret Bunker Construction" (junho de 2026),
  https://leadstories.com/hoax-alert/2026/06/prebunk-digging-into-ai-videos-of-secret-bunker-construction-deep-wish-fulfillment-fantasy.html
  (consultado em 2026-11-26): cita no TikTok os perfis @Its_hacks (27/06/2026) e @silentwhispers7785 (28/06/2026,
  "Creator labeled as AI-generated") e, no X, @Buraq515 (02/04/2026). Diz que uma busca no TikTok por "building",
  "secret" e "bunker" acha muitos exemplos rotulados como IA. **Não traz contagem de views** e não cita Veo nem Flow.
- Não coletei números de TikTok, Reels ou Facebook (ver Lacunas).

### Monetização e política

- AIR Media-Tech, "Which YouTube niche makes the most money in 2026" (atualizada em 01/07/2026; dados de maio de 2025
  a maio de 2026, 300 canais),
  https://air.io/en/air-data-findings/which-youtube-niche-makes-the-most-money-in-2026-ranked-by-real-rpm-and-cpm.
  Mediana de RPM: Crafting & Handmade 2,39 dólares (P25–P75: 1,00–3,90); Entertainment 2,43; Education & Science
  10,22; Lifestyle 2,98. Os números misturam países. Não há linha de outdoors nem de sobrevivência.
- 1of10, "YouTube CPM and RPM by Niche: 2026 Rate Tables" (21/08/2026), https://www.1of10.com/blog/youtube-cpm-rpm-by-niche/:
  DIY e reforma, CPM de 4 a 10 dólares e RPM de 2 a 4,50; viagem, RPM de 2 a 4; educação, RPM de 3 a 7. Público
  majoritariamente dos EUA. Multiplicador de CPM de Brasil e México: 0,2x a 0,35x do dos EUA. O próprio site chama os
  números de "directional bands".
- AIR Media-Tech, "RPM do YouTube Shorts" (atualizada em 11/11/2026),
  https://air.io/pt/monetization/what-rpm-can-you-expect-from-shorts-in-2026: RPM de Shorts no **Brasil de cerca de
  0,045 dólar** e nos **EUA de 0,328 dólar** por mil views. Na maioria dos nichos, o RPM do Short equivale a 3% a 14% do
  RPM do longo.
- YouTube Help, "YouTube Shorts monetization policies", https://support.google.com/youtube/answer/12504220: o criador
  fica com 45% da parte que lhe cabe no fundo mensal de Shorts, dividido pela fatia de views.
- TechCrunch (09/07/2025),
  https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows:
  atualização do YPP em 15/07/2025 contra conteúdo "mass-produced" ou "repetitive", tratado como "inauthentic".

## Inferências

- **O nicho é global e sem idioma.** O formato dominante é mudo ou quase mudo, e canais estrangeiros aparecem em
  buscas pt-BR com título traduzido. Um canal pt-BR concorre com Polissya e Quantum Makers, não só com os nativos de
  14 mil inscritos. O português só protege se houver narração, ou seja, explicação.
- **Shorts são o único formato que a cota de ~5,5 min de clipe por mês sustenta sozinha.** O longo exigiria narração
  com imagem de outra origem (Commons, kit, mapa), e aí o produto vira ensaio histórico ilustrado, não vídeo de
  construção.
- **Rótulo de IA pesa contra neste nicho.** O público já procura o "fake" (autocompletar e vídeos de denúncia com
  dezenas de milhões de views), e os canais de IA declarada da amostra têm views de um ou dois dígitos a centenas. O
  rótulo de conteúdo sintético que o projeto exige (regra 4) deixa isso explícito. Com o "inauthentic" do YPP desde
  07/2025, uma série repetitiva de clipes gerados tem risco de monetização num canal novo.
- **RPM (estimativa derivada, não medida):** longo em pt-BR de cerca de 0,40 a 1,60 dólar por mil views (2 a 4,50 × 0,2
  a 0,35, ambos do 1of10); Short no Brasil de ~0,045 dólar. Mil Shorts com mil views cada dariam uns 45 dólares; dez
  Shorts por mês com 10 mil views cada, uns 4,50 dólares. Em inglês, o Short sobe para ~0,33 dólar e o longo DIY para 2
  a 4,50 dólares (faixa do 1of10).
- **Inglês ou espanhol teriam mais teto, mas a concorrência é maior e não muda o problema de volume.** O espanhol
  repete o padrão do português: poucos canais nativos e sugestão de busca "falsa".
- **Lacuna real de oferta:** construção histórica *explicada com narração* em pt-BR (por que a casa de pau a pique
  durava, como se erguia uma casa camponesa medieval, a taipa dos bandeirantes). Os canais que tentam são faceless,
  pequenos e de títulos multilíngues, sem um vencedor. A demanda de busca parece baixa, então o tráfego viria de
  Sugeridos/Shorts, não de busca.
- **Encaixe no Cena e Conceito:** "como era construir/morar na Idade Média" conversa com o conteúdo de Idade Média
  que já lidera no canal. Sobrevivência solitária em timelapse não conversa com o público nem com o tom. Série dentro
  do canal existente evita começar do zero em YPP e não espalha o risco "inauthentic" por um canal novo inteiro.

## Lacunas

- **Google Trends** devolveu 429: não há curva de interesse para nenhum termo. Refazer no navegador do dono
  (trends.google.com, Brasil, 5 anos, propriedade "Pesquisa do YouTube").
- **TikTok, Instagram Reels e Facebook:** nenhum número coletado. As páginas exigem login ou bloqueiam robôs, e as
  ferramentas do vidIQ consomem créditos, o que pede autorização do dono. A única evidência é a Lead Stories (o
  formato existe no TikTok com rótulo de IA), sem views.
- **Datas de envio e idioma do áudio** dos vídeos não foram coletados (as páginas de vídeo deram 429). As medianas dos
  "15 últimos" podem incluir vídeos novos, ainda sem views acumuladas.
- **Narração ou não:** não conferi se os vídeos de topo têm narração. Pela duração e pelos títulos, a maioria parece
  timelapse sem fala, mas isso é suposição.
- **Shorts do nicho:** a busca do `yt-dlp` não filtra Shorts, então só há a comparação dentro de dois canais (Primitive
  Wild Build e Primitive Builders). Faltam Shorts virais do nicho em pt-BR com número.
- **RPM específico de outdoors/sobrevivência** não existe nas fontes; usei DIY, Crafting e Education como proxies. Não
  há RPM medido de pt-BR por nicho.
- **Não sei se os canais faceless de construção medieval usam IA**, exceto The Dark Sigil, que declara "AI
  Reconstruction" num título.
