# Shorts de anime em pixel art (pt-BR e inglês)

Data: 2026-11-26. Relatório de validação de nicho escrito só a partir das notas em
`docs/pesquisa/research_notes/Shorts de anime em pixel art/` (`panorama.md`, `direitos.md`, `onde-publicar.md`,
`alternativas.md`, `demanda.csv` e `onde-publicar-buscas.csv`). Nenhuma pesquisa nova foi feita. Todas as consultas
das notas são de 2026-11-26, salvo quando indicado.

**Isto não é parecer jurídico.** É um resumo de fontes para a decisão de risco do dono, nos termos da ADR 007.

Legenda: número sem marca vem de uma nota, com a URL que ela traz. **Estimativa** = número de terceiros (ex.: RPM).
**Inferência** = leitura minha ou da nota, sem medida direta.

## 1. Resposta

**Não vale abrir agora um canal novo no formato do @pixelgeekBr, com os personagens oficiais redesenhados em pixel
art.** O formato fica fora da lista fechada da ADR 007. Os detentores das franquias citadas (Shueisha, Kodansha)
proíbem por escrito vídeo com os personagens. E a régua do YPP de 1º/02/2027 torna a receita de um canal novo só de
Shorts improvável a curto prazo. A demanda existe nas duas línguas, e o gancho que a puxa é o título "a física por
trás do poder X". Se o dono quiser o nicho, o caminho que cabe nas regras sem emenda é um piloto curto dessa
variante com personagem próprio (sprites CC0 e diagramas do motion-kit), antes de decidir canal. Ninguém mediu
ainda se o público clica sem ver o personagem oficial.

## 2. A pergunta e as restrições do projeto

**Pergunta do dono:** vale abrir um canal novo de Shorts 9:16 com animações em pixel art que explicam curiosidades
de anime ("como o Naruto aprendeu o Rasengan", "fluxo de chakra"), em pt-BR e em inglês, no molde do @pixelgeekBr?
O pipeline (Remotion + motion-kit, voz sintética, custo zero) faria roteiro, voz e render.

**Restrições que filtram a resposta:**

- **Licenças (ADR 007, lista fechada; CLAUDE.md §2.3).** Só entram PD, CC0, CC-BY (incl. 3.0 BR), Flickr-NKCR,
  bancos de imagem listados, `Generated`, `Original`, `Citacao` e a Biblioteca de Áudio do YouTube (só no YouTube).
  CC-BY-SA e NC ficam fora. `Citacao` cobre só quadro parado de material oficial, comentado na narração, até 10 por
  vídeo e 8 s cada, com Toei e ShoPro fora (`alternativas.md`, emenda aceita de 2026-10-17). A emenda proposta
  `Holder-Program` deixa de fora "personagem gerado por IA, fan art" até haver resposta escrita do detentor
  (`alternativas.md`, `direitos.md`). A emenda proposta de 2026-11-14 proíbe "franquia de terceiros" em imagem
  gerada (`direitos.md`).
- **Custo zero (§2.1).** Nada de ativo pago nem endpoint pago. Exemplo das notas: o pacote *Fantasy Martial
  Characters* do LuizMelo custa US$ 5 e fica fora (`alternativas.md`, https://luizmelo.itch.io/fantasy-martial-characters).
- **Gates humanos (§2.5).** Tema e fontes, roteiro, ativos e prévia passam pelo dono. Fato de física dito na
  narração exige `claims` com fonte real (§2.2).
- **Conteúdo inautêntico do YPP.** Desde 15/07/2025 a política se chama "inauthentic content" e inclui conteúdo
  "repetitive or mass-produced" e o que "looks like it's made with a template"
  (`direitos.md`, F1, https://support.google.com/youtube/answer/1311392?hl=en). A mesma página proíbe
  "AI-generated content made with generic or unoriginal templates" e aceita conteúdo reutilizado quando há
  "meaningful difference" (`onde-publicar.md`). A política vale "even if you have permission from the original
  creator" (`direitos.md`, F2). O YPP julga originalidade. Direito autoral segue outro processo.

## 3. Panorama e demanda

### Ficha do @pixelgeekBr

| Item | Valor | Fonte |
| :--- | :--- | :--- |
| Nome e ID | "pixel geekBr", `UCCJE-TCUXdsLrJjzLctfR7Q` | `panorama.md`, https://www.youtube.com/@pixelgeekBr/about |
| Inscritos | 7,06 mil (yt-dlp: 7.060; outra coleta: 7.070) | `panorama.md`; `onde-publicar.md` |
| Views | 2.571.914 no total (/about, com 2 longos); 2.534.000 somadas dos 22 Shorts | `panorama.md`; `onde-publicar.md` |
| Vídeos | 24: 22 Shorts e 2 longos (546 s e 507 s, sobre o Infinito do Gojo) | `panorama.md`, https://www.youtube.com/@pixelgeekBr/videos |
| Idade | Criado em 9/11/2026, 17 dias antes da consulta. O Short mais antigo é de 09/11 e o mais novo de 25/11 | `panorama.md`; `onde-publicar.md` |
| Ritmo | "VÍDEOS TODOS OS DIAS AS 13H E 21H" (descrição) | `panorama.md` |
| Views por Short | 22 Shorts: mediana 63 mil, p25 43,5 mil, p90 207,9 mil, máximo 836 mil. Posições 6 a 22: mediana 67 mil | `panorama.md`, https://www.youtube.com/@pixelgeekBr/shorts |
| Maior Short | "A matemática por trás do Infinito do Gojo", 836 mil | `panorama.md` |
| Duração | 60 a 77 s (4 Shorts conferidos) | `onde-publicar.md` |
| Idioma | Português. Os títulos originais (oEmbed) são todos em pt. Parte dos mais novos tem título traduzido para o inglês | `panorama.md`; `onde-publicar.md` |
| Franquias | Jujutsu Kaisen 14, JoJo 5, Demon Slayer 2, Eminence in Shadow 1, Toaru 1. Nenhum Short de Naruto | `panorama.md`; `alternativas.md` |
| Molde de título | "A física/matemática/ciência por trás de X", "Por que X…", "Como funciona X". 9 dos 22 têm física, ciência ou matemática no título | `panorama.md`; `alternativas.md` |
| Arte | Pixel art de personagens oficiais, legenda palavra a palavra no centro | `panorama.md` |
| Desconhecido | Se está no YPP, se já recebeu reivindicação, como a arte é feita, se tem faixa de áudio em inglês | `direitos.md`, F28; `panorama.md` |

**Inferências das notas sobre a referência.** A pixel art do canal e da Física Shonen parece gerada por IA (grade
irregular, degradê dentro do "pixel"; `panorama.md`). Dois títulos do @pixelgeekBr são tradução quase literal de
títulos do Silenthys, canal em inglês mais antigo ("A matemática por trás do jackpot do Hakari" / "The math behind
Hakari's jackpot"). Não há prova de que sejam do mesmo dono (`panorama.md`).

### Tabela de grupos

Métrica por canal: mediana de views dos Shorts nas posições 6 a 40 da aba. Métrica por grupo: mediana das medianas
(`panorama.md`, dados em `demanda.csv`).

| Grupo | Idioma | Canais | Mediana das medianas | p25 | p90 |
| :--- | :--- | ---: | ---: | ---: | ---: |
| A: explicação com arte própria, gerada ou animada | pt | 13 | 13.000 | 1.550 | 65.800 |
| A | en | 14 | 1.525 | 1.020 | 202.700 |
| B: explicação ou curiosidade com quadros do anime/mangá | pt | 15 | 34.000 | 19.500 | 232.800 |
| B | en | 10 | 31.000 | 24.750 | 560.800 |
| C: vizinhos (histórias em pixel art, ciência geral, professor com anime) | pt | 5 | 1.500 | 1.300 | 2.620 |
| C | en | 8 | 4.525 | 1.275 | 32.700 |

O que a tabela mostra:

- **pt-BR.** No grupo A, 6 de 13 canais têm mediana de 25 mil ou mais: VGRN (110 mil), pixel geekBr (67 mil),
  Moldado. (61 mil), Física Shonen (42 mil), Explicando Poderes (30 mil) e Poder na Real (25 mil). A Física Shonen
  também usa pixel art e tem um Short de 475 mil ("Por que o titã não quebra as pernas?",
  https://www.youtube.com/@FisicaShonen/shorts). O pt já tem pelo menos três concorrentes diretos de "física de
  anime" com arte não oficial: Moldado., Física Shonen e pixel geekBr (`panorama.md`).
- **Inglês.** Quatro canais do grupo A passam de 100 mil de mediana: Yasseruto (1,1 milhão), lingwost (212 mil),
  AstrozVFX (181 mil) e Silenthys (102 mil). Outros 9 ficam abaixo de 4 mil (`panorama.md`). *Inferência da nota:*
  em inglês o resultado é mais "tudo ou nada".
- **Arte própria rende menos que quadro oficial na mediana.** A mediana do grupo A fica abaixo da do B nas duas
  línguas (13 mil contra 34 mil em pt; 1,5 mil contra 31 mil em en). O grupo A tem uma cauda longa de canais novos
  perto de zero (`panorama.md`).
- **O exemplo do dono já foi feito.** "It Took Minato 3 Years to Make This Ball (Rasengan)", do Yasseruto, tem
  361 mil views (https://www.youtube.com/shorts/lxoNT9WvfOI, `demanda.csv`). Outros Shorts de Rasengan na amostra:
  Cortes Do Kamuz, 138 mil (grupo B, https://www.youtube.com/shorts/jshthVf86g8); Cloudvale, 108 mil (grupo B,
  https://www.youtube.com/shorts/uTkQC8hI0u4); Silenthys "Why the Rasengan should be impossible", 35 mil
  (`panorama.md`). A busca "como naruto aprendeu rasengan shorts" deu mediana de 25.769 nos 15 resultados de até
  180 s, quase todos trechos do anime. Em inglês, com "pixel art" na busca, a mediana caiu para 1.932
  (`alternativas.md`).
- **Audiência por franquia** (mediana dos 30 Shorts da página de hashtag; `onde-publicar.md`,
  `onde-publicar-buscas.csv`): Dragon Ball 4 milhões, Demon Slayer 2,45 milhões, Naruto 2,35 milhões, JoJo
  1,85 milhão, Jujutsu Kaisen 1,8 milhão, One Piece 1,75 milhão. #animepixelart fica em 23,5 mil. Essa medida
  mistura curiosidade, edição e meme, e o critério de ordem da página não é público.

*Inferência (`panorama.md`):* a pixel art sozinha não traz audiência. O que os canais grandes do grupo A têm em
comum é a pergunta "como funciona / a física por trás" sobre poder de franquia quente. O @pixelgeekBr e a Física
Shonen mostram que a pixel art cabe nesse formato.

## 4. Direitos e monetização

### O formato da referência fica fora da ADR 007

Personagem de anime redesenhado em pixel art é obra derivada. Não entra como `Original` (exige arte do projeto) nem
como `Citacao` (só quadro parado oficial, comentado). Para entrar, o dono precisaria de uma emenda nova, como decisão
de risco dele (`direitos.md`, conclusão 1). Gerar o personagem em pixel art com IA não muda isso: a Política de Uso
Proibido do Google veta uso que "Violates the rights of others, including privacy and intellectual property rights"
(`direitos.md`, F25, https://policies.google.com/terms/generative-ai/use-policy).

### O que a lei e os detentores dizem

- **Brasil.** A Lei 9.610/98 exige autorização prévia para "a adaptação, o arranjo musical e quaisquer outras
  transformações" (art. 29, III). A citação do art. 46, III cobre estudo, crítica ou polêmica "na medida
  justificada" (`direitos.md`, https://www.planalto.gov.br/ccivil_03/leis/l9610.htm). *Inferência da nota:* a
  citação não cobre redesenhar e animar o elenco inteiro em todo vídeo.
- **Japão.** A Agência de Assuntos Culturais diz que publicar obra derivada de fã na internet pede, em princípio,
  permissão, e que "沈黙は「公認」ではありません" (silêncio não é autorização oficial) (`direitos.md`, F11,
  https://www.bunka.go.jp/seisaku/chosakuken/taisetsu/index.html).
- **EUA.** Depois de Warhol v. Goldsmith (2023), uso comercial com propósito muito parecido com o da obra tende a
  perder no primeiro fator do fair use (`direitos.md`, F8,
  https://www.supremecourt.gov/opinions/22pdf/21-869_87ad.pdf). Em julho de 2026, na fase de intimação de um caso da
  KADOKAWA contra canais de recap, a juíza escreveu que narrar e descrever a obra "is not the sort of creative and
  transformative use … that the law permits". A decisão está em recurso e não julgou o mérito (`direitos.md`, F10,
  https://torrentfreak.com/images/orderquash.pdf).
- **Shueisha** (Naruto, JJK, Demon Slayer e One Piece no mangá). A FAQ nº 30 diz que a editora não dá licença de
  personagem a pessoa física e não analisa consultas individuais. Proíbe criar e publicar na internet "動画"
  (vídeos) com os personagens sem permissão (`direitos.md`, F16,
  https://faq.shueisha.co.jp/faq/show/30?site_domain=default). Em 31/10/2025 avisou que vai agir "com rigor", com ou
  sem IA generativa (`direitos.md`, F17, https://www.shueisha.co.jp/wp-content/uploads/2025/10/shueisha20251031.pdf).
- **Kodansha.** Proíbe criar e publicar ilustração e paródia com os personagens e ameaça medida legal
  (`direitos.md`, F18, https://www.kodansha.co.jp/inquiry/individual/copyright).
- **Studio Pierrot, Shogakukan, Aniplex, VIZ, Crunchyroll, MAPPA, Toei.** Nenhuma diretriz pública de fan work para
  anime foi achada (`direitos.md`, F23 e Lacunas).

### Casos de ação

- **Nintendo × PokéNational Geographic (abril e maio de 2026).** Canal com quase 100 mil inscritos e animação 3D
  original de Pokémon. Recebeu 4 strikes sobre cerca de 20 vídeos em 12 horas. Na data do artigo (28/04/2026), o
  canal estava "pending deletion by YouTube and will disappear in seven days"; a remoção em si não foi conferida
  (`direitos.md`, F22, https://kotaku.com/pokenational-geographic-pokemon-shut-down-nintendo-copyright-2000691365).
  *Inferência da nota:* é o paralelo mais próximo, porque o desenho era próprio e quem derrubou foi o detentor.
- **Toei.** Derrubou mais de 150 vídeos do Totally Not Mark em dezembro de 2021, deu strike no Uncle Roger em 2023 e
  nos TeamFourStar (`direitos.md`, F20,
  https://www.animenewsnetwork.com/interest/2022-02-02/anime-youtubers-targeted-for-copyright-strikes-by-toei-sho-pro/.182144).
  Segundo `onde-publicar.md`, 9 dos vídeos derrubados do Totally Not Mark eram de desenho, sem material da Toei
  (https://dexerto.com/entertainment/youtuber-celebrates-landmark-victory-over-toei-animation-after-150-copyright-strikes-1749317/).
- **ShoPro.** Processou o youtuber Suede no Japão por uma série paródia de Pokémon, o que contorna a
  contranotificação do YouTube (`direitos.md`, F21).
- **Lacuna:** nenhum strike documentado contra canal de pixel art de anime, nem da Shueisha ou da Pierrot contra fan
  animation (`direitos.md`).

### Content ID e música

O Content ID compara áudio e vídeo enviados pelos detentores (`direitos.md`, F6,
https://support.google.com/youtube/answer/2797370?hl=en). As duas notas concordam que ele dificilmente casa com
desenho refeito. O caminho do detentor contra arte redesenhada é o pedido manual de remoção, que gera strike. Três
strikes apagam o canal (`direitos.md`, conclusão 4 e I4; `onde-publicar.md`). A música pesa mais na reivindicação
automática: Short com mais de 1 min e conteúdo reivindicado é bloqueado e não monetiza (`direitos.md`, F3,
https://support.google.com/youtube/answer/12504220?hl=en). Com 60 a 77 s, como a referência, a trilha precisa ser
própria, CC0 ou da Biblioteca de Áudio (`onde-publicar.md`, inferência).

### Monetização

- **Régua do YPP.** Hoje um canal entra com 1 mil inscritos e 10 milhões de views qualificadas de Shorts em 90 dias
  (https://support.google.com/youtube/answer/72851?hl=en). A partir de 1º/02/2027, canal novo entra com 20 milhões
  em 90 dias (ou 8.000 h de longos em 365 dias); o post do YouTube não fala de inscritos, então os 1 mil de 2027
  não foram conferidos. Para receber do fundo de Shorts, todo canal
  precisa manter 10 milhões a cada 90 dias. Quem já está no YPP não muda de régua de entrada (`direitos.md`, F3 e F4;
  `onde-publicar.md`; https://support.google.com/youtube/answer/12843009?hl=en).
- **Ritmo necessário.** 10 milhões em 90 dias são cerca de 111 mil views por dia (vidIQ,
  https://vidiq.com/blog/post/10-million-youtube-shorts-views-90-day-plan); 20 milhões, cerca de 222 mil por dia
  (conta da nota, `onde-publicar.md`). A referência fez cerca de 158 mil por dia nos primeiros 16 dias, com 2 Shorts
  por dia e um Short responsável por um terço das views (**inferência**, `onde-publicar.md`). Um canal novo aberto
  depois de 26/11 teria cerca de 67 dias até 1º/02/2027 (**inferência**).
- **Quanto rende.** O criador fica com 45% da receita alocada (`direitos.md`, F3). RPM de Shorts: EUA US$ 0,328 e
  Brasil US$ 0,045 por mil views (**estimativa** da AIR,
  https://air.io/en/monetization/what-rpm-can-you-expect-from-shorts-in-2026). No limiar de 10 milhões por
  trimestre, isso daria cerca de US$ 450 com público brasileiro e US$ 3.280 com público dos EUA (**inferência** sobre
  estimativa, `onde-publicar.md`). Um relato de criador fala de 9 milhões de views por cerca de US$ 2.600 (Reddit,
  citado pela Cartoon Brew, https://cartoonbrew.com/shorts/youtube-shorts-monetization-rule-changes-265682.html).
- **Divulgação de IA.** Pixel art não é realista, então a divulgação não é obrigatória (`direitos.md`, F5,
  https://support.google.com/youtube/answer/14328491?hl=en).

*Inferência (`direitos.md`, I2):* o enquadramento "explicar com ciência" ajuda no YPP (valor educativo, narração
original) e não ajuda no direito autoral. São dois filtros diferentes.

## 5. Onde publicar

| Plataforma | Paga? | Requisito | Fonte |
| :--- | :--- | :--- | :--- |
| YouTube Shorts | Sim, pelo YPP (fundo de Shorts, 45% ao criador) | Ver régua acima | https://support.google.com/youtube/answer/12504220?hl=en |
| TikTok (Creator Rewards) | Só vídeo original com mais de 1 min | 18+, 10 mil seguidores, 100 mil views em 30 dias. Brasil só em listas de terceiros | https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en |
| Instagram Reels | Sem programa aberto de pagamento por view | Bônus por convite | `onde-publicar.md` (página oficial não carregou) |
| Facebook Reels | Brasil: Creator Fast Track, valor fixo de US$ 25 a US$ 75 por 30 dias até 100 mil seguidores | 20 mil seguidores em outra rede, 30 mil views em 30 dias, 20 Reels originais por mês | https://socialmediatoday.com/news/facebook-expands-creator-fast-track-program-to-brazil/873821 (secundária) |

- **Idioma.** O pt-BR rende cerca de 7 vezes menos por view que os EUA (**estimativa** AIR). Mesmo assim, a
  referência provou demanda em pt. Os 13 Shorts com título em pt somam 1,98 milhão (mediana de 77 mil). Os 9 com
  título em inglês, mais novos, somam 556 mil (mediana de 43 mil), mas a descrição seguiu em pt e não dá para dizer
  que o inglês rende menos (`onde-publicar.md`).
- **Faixa de áudio em vez de dois canais.** A faixa multilíngue vale para "a single video or Short", só para quem tem
  recursos avançados. Quem usa viu "over 25% of their watch time" vir do idioma secundário
  (https://support.google.com/youtube/answer/13338784?hl=en). *Inferência da nota:* as views dos dois idiomas somam
  na mesma régua, e dois canais a dividem. A página oficial não diz isso com todas as letras.
- **Recomendação da nota (inferência):** começar em pt-BR no YouTube, com faixa em inglês no mesmo Short quando
  houver acesso. Canal separado em inglês só depois que um formato provar retenção. TikTok, Reels e Facebook servem
  para alcance; no começo, não pagam.

## 6. Alternativas que passam pelas regras

| Alternativa | Cabe na ADR 007? | Demanda observada | Fonte |
| :--- | :--- | :--- | :--- |
| (a) Conceito do anime encenado por ninja genérico ("as 3 etapas do treino") | Sim, se o sprite for CC0 e não copiar traços do personagem | Busca do Rasengan: mediana de 25.769, quase toda de trechos do anime. Nada mede a versão sem o personagem | `alternativas.md` |
| **(b) "A física/matemática por trás de X" com personagem próprio** | Sim: sprites CC0, diagramas `Original` do kit, `Citacao` com teto | É o gancho da referência (mediana de 63 mil, máximo de 836 mil), mas com fan art. Longos do tema: Phanimations "Explaining Gojo's Infinity with Calculus", 3,1 milhões; Swagkage "Explaining the Rasengan", 2,2 milhões | `alternativas.md` |
| (c) Lenda real por trás do anime (kitsune, Jiraiya do kabuki, ninjas históricos) | Sim: ukiyo-e anterior a 1930 é PD; Met Open Access é CC0 (ex.: Jiraiya de 1854, objeto 76580) | Fraca em Shorts: yokai, mediana de 11.560; Foca na História, mediana de 5.350; See U in History, 4.000. "O que é chakra de verdade" desvia para espiritualidade (mediana de 502) | `alternativas.md` |
| (d) Universo próprio de poderes | Sim, menor risco | Sucessos isolados: Grimazure tem "Mage VS Psychic" com 1,9 milhão e mediana de 473 no canal | `alternativas.md` |
| (e) Fan art dos personagens oficiais (formato da referência) | Não | — | `alternativas.md`, `direitos.md` |
| (f) Programa de licença do detentor (CSP da KADOKAWA) | Só com a emenda `Holder-Program`. Cobre trechos oficiais, não fan art nem IA. Afilia o canal a uma MCN com taxa | 13 títulos com diretriz até 2026-10-17, nenhum shonen grande | `alternativas.md` |

**Ativos que cabem sem emenda e sem custo** (`alternativas.md`):

- *Ninja Adventure* (Pixel-Boy e AAA), CC0, grátis: mais de 50 personagens animados, mais de 30 efeitos, 37 músicas
  e mais de 100 sons (https://pixel-boy.itch.io/ninja-adventure-asset-pack).
- *Martial Hero* (LuizMelo), CC0, grátis, visão lateral (https://luizmelo.itch.io/martial-hero).
- *Ninja Animated* e *Samurai Animated* (DezrasDragons), CC0 (https://opengameart.org/content/ninja-animated).
- *2D Spell Effects* (Mikodrak), CC0 (https://opengameart.org/content/2d-spell-effects).
- Ficam fora: a maior parte do LPC (CC-BY-SA e GPL), OGA-BY (fora da lista) e o *Training Ninja* do Black Potion
  (campo diz CC0, texto proíbe redistribuir).
- O kit já tem o estilo `pixel-art` (título em bitmap, cartões `number` e `comparison`) e o `pixel_stage` (sem
  commit em 2026-11-22). Importar sprite sheets de terceiros provavelmente exige trabalho no kit (**inferência**).

*Inferência (`alternativas.md`):* a licença deixa de ser o gargalo na variante (b). O risco passa a ser o clique.
O nome do poder pode ser dito e escrito; o personagem genérico só encena, e os diagramas explicam. Na (a), o sprite
tende a virar fan art disfarçada se ganhar roupa laranja, bandana com símbolo ou marcas no rosto.

## 7. Divergências entre as notas

| Tema | O que uma nota diz | O que a outra diz | Leitura |
| :--- | :--- | :--- | :--- |
| Idioma dos títulos do @pixelgeekBr | `panorama.md`: os 22 títulos originais são em pt (oEmbed); os **10** mais novos aparecem em inglês por tradução cadastrada | `onde-publicar.md`: **9** títulos em inglês (18/11 a 25/11) e 13 em pt, contando o mais novo; trata como teste de título. `alternativas.md` cita títulos em inglês ("Megumi's 10 Shadows explained with science") sem ressalva | O original é pt pelas duas coletas. A contagem 10 × 9 difere; o número exato não muda a conclusão |
| Inscritos | 7.060 (`panorama.md`, `alternativas.md`; 7,06 mil em `direitos.md`) | 7.070 (`onde-publicar.md`) | Coletas em horas diferentes no mesmo dia |
| Views | 2.571.914 no total (/about) | 2.534.000 somadas dos 22 Shorts | O total inclui os 2 longos |
| Idade do canal | 17 dias (criação em 9/11, `panorama.md`) | 16 dias (entre o 1º e o último Short, `onde-publicar.md`) | Os 158 mil views por dia usam 16 dias; com 17 seriam cerca de 149 mil (**inferência**) |
| Mediana dos Shorts | 63 mil (22 Shorts) e 67 mil (posições 6 a 22), `panorama.md`; 63 mil em `alternativas.md` | 77 mil (títulos em pt) e 43 mil (títulos em inglês), `onde-publicar.md` | Cortes diferentes da mesma lista |
| Content ID × reclamação manual | `direitos.md`: o Content ID quase não pega desenho; o pedido manual é o risco e "cresce com a audiência"; o formato fica fora da ADR 007 | `onde-publicar.md`: o Content ID dificilmente casa; o risco "que sobra" é a reclamação manual e a música; o formato passa no teste de "meaningful difference" | Concordam no mecanismo. Divergem no peso: `onde-publicar.md` mede contra a política do YouTube, `direitos.md` contra a lei, os detentores e a ADR 007 |
| Casos recentes | `onde-publicar.md`: "Não achei caso recente (2025–2026)" (busca restrita à Toei) | `direitos.md`: Nintendo derrubou o PokéNational em 05/2026; Shueisha publicou aviso em 10/2025 | `direitos.md` tem a busca mais larga |
| Totally Not Mark | `direitos.md`: vídeos bloqueados só no Japão "pela negociação com o YouTube" | `onde-publicar.md`: o YouTube manteve os vídeos fora do Japão "por possível fair use"; 9 eram de desenho | Fontes diferentes (ANN × Dexerto e Kotaku). O detalhe dos 9 vídeos de desenho só aparece em `onde-publicar.md` |
| Lei fora dos EUA | `onde-publicar.md`: "não pesquisei a lei nesta rodada" | `direitos.md`: cita a Lei 9.610 e a lei japonesa | Vale `direitos.md` |
| Data do anúncio do YPP 2027 | `direitos.md`: a data não aparece na página | `onde-publicar.md`: blog do YouTube de 10/08/2026 (https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/) | Os números batem nas duas |
| Origem da arte da referência | `panorama.md`: parece gerada por IA (**inferência** pelas miniaturas) | `direitos.md` e `alternativas.md`: não se sabe | Ninguém assistiu aos vídeos |
| Grupo A pt "acima de 25 mil" | `panorama.md` diz 6 canais acima de 25 mil | A tabela da mesma nota põe o Poder na Real em 25.000 exatos | São 6 com 25 mil ou mais |
| Lista de licenças da ADR 007 | `alternativas.md` cita a decisão 4 original (PD-US, PD-old, CC0, CC-BY, Flickr-NKCR, Pexels, Generated, Original) | O CLAUDE.md §2.3 lista também Pixabay, Unsplash, Coverr, `Citacao` e a Biblioteca de Áudio | A lista atual inclui as emendas aceitas. Nenhuma das duas aceita fan art |

## 8. Lacunas que pesam na decisão

1. **Ninguém mediu a demanda da versão sem personagem oficial.** Não há canal de "física por trás do anime" com só
   personagem próprio e números publicados (`alternativas.md`). Só um piloto responde.
2. **Situação da referência.** YPP, reivindicações, origem da arte, voz e faixa de áudio em inglês do @pixelgeekBr
   são desconhecidos (`direitos.md`, `panorama.md`). Sem isso, não se sabe se o canal ganha dinheiro nem se já
   levou aviso.
3. **Sem idade dos vídeos.** A janela é "posições 6 a 40 da aba", não um intervalo de dias. A página do vídeo deu
   HTTP 429 (`panorama.md`). Medianas de canais que postam muito e pouco ficam misturadas.
4. **Sem caso documentado contra pixel art de anime** nem da Shueisha ou da Pierrot contra fan animation. A amostra
   de casos pende para Toei, ShoPro e Nintendo (`direitos.md`).
5. **Views multilíngues somam na régua?** A página oficial não diz. Também não diz se a dublagem automática funciona
   em Shorts (`onde-publicar.md`).
6. **Quantos canais novos chegam a 10 ou 20 milhões em 90 dias.** Não há dado público. O estudo da vidIQ só mostra
   que 48% dos canais com 10 ou mais Shorts tiveram um acima de 10 mil views em 30 dias
   (https://vidiq.com/research/youtube-first-10-videos-study/).
7. **RPM de anime em Shorts.** Nenhuma fonte separa o nicho (`onde-publicar.md`).
8. **Teto de `Citacao` e de imagem gerada por Short.** A regra (10 quadros, 8 s cada) é por vídeo. Num Short de
   60 s, o teto ainda não está escrito (`alternativas.md`).
9. **Capacidade de produção** (**inferência** minha a partir das regras do projeto). A referência posta 2 Shorts por
   dia. Com 4 gates e `claims` com fonte para cada fato de física, o ritmo do pipeline tende a ficar bem abaixo. As
   notas não medem isso.
10. **Status de YPP dos canais do dono.** Fora das notas. Pesa porque quem já está no YPP não enfrenta a régua de
    entrada de 2027.

## Conferência do coordenador (2026-11-26)

| Fato decisivo | Situação | Fonte primária aberta |
| :--- | :--- | :--- |
| Shueisha não licencia personagem a pessoa física e proíbe criar e publicar "動画等" com os personagens sem permissão | **Conferido.** "個人の方に対してキャラクター・作品利用の許諾は行っておりません。"; a lista de proibições inclui "キャラクター等を利用して…動画等を作成しインターネット上に掲載・頒布すること". FAQ atualizada em 05/03/2025. É resposta de atendimento, ressalvadas as exceções legais | https://faq.shueisha.co.jp/faq/show/30?site_domain=default |
| Régua do YPP para canal novo a partir de 1º/02/2027: 8.000 h em 365 dias **ou** 20 milhões de views de Shorts em 90 dias; 10 milhões em 90 dias para dividir a receita de Shorts | **Conferido**, salvo os 1 mil inscritos em 2027 (o post não cita inscritos). "This update won't impact creators already in YPP." Post de 10/08/2026 | https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ e https://support.google.com/youtube/answer/12504220?hl=en |
| Nintendo × PokéNational Geographic: animação 3D própria, 4 strikes em ~20 vídeos | **Conferido em parte.** Strikes e animação original confirmados (relato do criador ao Kotaku, 28/04/2026). A remoção efetiva **não** foi conferida | https://kotaku.com/pokenational-geographic-pokemon-shut-down-nintendo-copyright-2000691365 |
| Medianas da tabela de grupos | **Refeitas** a partir de `demanda.csv` com script próprio (o `medianas.py` não conta linhas sem `idade_dias_aprox`): os seis grupos batem com a tabela | `demanda.csv` |

Limite que vale para toda a leitura da referência: o @pixelgeekBr tem 17 dias. Um canal tão novo pode ainda não ter
recebido reclamação de detentor, e canais derrubados somem da amostra (viés de sobrevivência).

## 9. Recomendação

1. **Não abrir o canal novo no formato do @pixelgeekBr.** Personagem oficial redesenhado fica fora da ADR 007. Os
   detentores das franquias mais procuradas proíbem por escrito. Um lote de strikes apaga o canal, como no caso
   PokéNational. Entrar nesse formato exigiria emenda e decisão de risco do dono.
2. **Se o dono quiser o nicho, testar a variante (b) antes de abrir canal.** Três a cinco Shorts em pt-BR, "a física
   por trás de [poder com nome]", com sprite CC0 genérico, diagramas do kit e trilha do catálogo, sem traço copiado
   do personagem. Franquias de partida pela demanda medida: JJK e JoJo, onde a referência cresceu (**inferência**).
   Naruto tem audiência alta na hashtag e o Rasengan já foi feito pelo Yasseruto. Toei e ShoPro ficam fora.
3. **Um canal só, com faixa de áudio em inglês no mesmo Short**, em vez de dois canais (**inferência** da nota de
   onde publicar). Canal em inglês só depois de um formato provar retenção.
4. **Receita fica fora da conta do piloto.** Com a régua de 2027, um canal novo só de Shorts precisa de 20 milhões de
   views em 90 dias. O piloto mede clique e retenção.

### Próximos passos

| # | Passo | Quem decide | Quem executa |
| :--- | :--- | :--- | :--- |
| 1 | Decidir se o formato com personagem oficial fica descartado ou vira pedido de emenda à ADR 007 | Dono (risco de direitos, emenda de ADR) | — |
| 2 | Decidir se o piloto da variante (b) acontece, e em qual canal (existente ou novo) | Dono (piloto, abertura de canal) | — |
| 3 | Conferir o status de YPP dos canais do dono, que muda a régua de entrada | Dono (dado do Studio) | Assistente consulta o que o dono liberar |
| 4 | Fixar o teto de `Citacao` por Short (hoje só existe por vídeo) e a lista de franquias permitidas | Dono (emenda de ADR) | Assistente redige a proposta |
| 5 | Registrar os sprites CC0 (Ninja Adventure, Martial Hero, DezrasDragons, 2D Spell Effects) com `page_url`, texto da licença e `sha256` | Dono no gate 3 | Assistente |
| 6 | Importar os sprite sheets no `pixel_stage` do kit, com escala inteira e vizinho mais próximo | Dono aprova o plano | Assistente |
| 7 | Pauta e roteiro de 3 a 5 Shorts com `claims` e fontes reais para cada fato de física | Dono nos gates 1 e 2 | Assistente |
| 8 | Assistir a uma amostra do @pixelgeekBr, do Yasseruto e do Silenthys (análise de formato), para confirmar arte, voz e ritmo | Dono autoriza a coleta | Assistente |
| 9 | Render e publicação do piloto, depois métricas aos 7 e 28 dias | Dono (render, gate 4, publicação) | Assistente monta e mede |
| 10 | Só depois do piloto: decidir canal próprio e faixa em inglês | Dono (abertura de canal) | Assistente compara os números com a referência |
