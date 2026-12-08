# Shorts de anime em pixel art: alternativas que passam pelas regras do projeto

Pesquisa de 2026-11-26 (ângulo 4: alternativas). Só leitura pública, sem login. Convenção: **[F]** = fato conferido
na fonte citada; **[I]** = inferência minha; **[?]** = lacuna. Todas as URLs foram consultadas em **2026-11-26**, salvo
quando indicado. Os números de views vêm do `yt-dlp --flat-playlist` sem cookies. Nas abas de canal eles chegam
arredondados (ex.: 63000), e nas buscas os títulos de canais brasileiros às vezes chegam traduzidos para o inglês pelo
YouTube. Brutos em `/tmp/claude-1000/-home-viniciusk-projetos-auto-play/18685b23-0b1c-457d-ac9c-7fc2e6498528/scratchpad/yt/`
(temporário). Não é parecer jurídico.

## Conclusão

A alternativa mais promissora é a **(b) "a física/matemática por trás do poder X"**. A narração explica o poder do
anime pelo nome. Na tela entram um personagem genérico próprio em pixel art (sprites CC0 de ninja/samurai feitos por
artistas), diagramas `Original` do motion-kit e, no máximo, alguns quadros `Citacao` oficiais (fora Toei e ShoPro).
É o mesmo gancho do canal de referência: 9 dos 22 Shorts do @pixelgeekBr têm "física/ciência/matemática" no título, e
o maior deles soma 836 mil views. A troca é só de imagem, e cada ativo cabe na lista fechada da ADR 007. Como série
secundária, a **(c) "a lenda real por trás do anime"** tem a vantagem de que gravuras ukiyo-e em domínio público
servem de registro legítimo (ex.: um Jiraiya de 1854 no Met). Por outro lado, ela mostrou demanda de Shorts bem menor.
O risco central das duas não está na licença: ninguém mediu se o público clica sem ver o personagem oficial
(ver Lacunas).

## Tabela-resumo

| Alternativa | Passa na ADR 007? | Ativos de onde | Demanda observada | Fonte |
|---|---|---|---|---|
| (a) Conceito do anime encenado por ninja genérico (ex.: "as 3 etapas do treino") + até 10 `Citacao` | Sim, se o sprite for CC0 e não copiar traços do personagem (roupa, bandana, marcas no rosto); `Citacao` pede quadro oficial, justificativa e teto (10 por vídeo, 8 s cada) | Ninja Adventure (CC0), LuizMelo *Martial Hero* (CC0), DezrasDragons *Ninja/Samurai Animated* (CC0); quadros oficiais (ex.: canal da VIZ) | "como naruto aprendeu rasengan": mediana de 25.769 views nos 15 resultados de até 180 s, quase todos **trechos do anime** (10,1 mi o maior). Não há prova de que a versão sem o personagem mantenha esse interesse | yt `a_pt`; itch/OGA abaixo |
| (b) "Física/matemática por trás de X" com personagem próprio | Sim (CC0 + `Original` + `Citacao` com teto) | Os mesmos sprites CC0 + diagramas do kit (estilo `pixel-art`: título em bitmap, cartões `number`/`comparison`) | @pixelgeekBr: 22 Shorts, mediana de 63 mil, máximo de 836 mil ("A matemática por trás do Infinito do Gojo"), 7.060 inscritos, **com fan art**. Vídeos longos do mesmo tema: Phanimations "Explaining Gojo's Infinity with Calculus" 3,1 mi; doc.offcall "Doctor Fact-Checks Dr Stone Anime" 1,1 mi | yt `canal_pixelgeekbr_shorts`, `b4_en`, `b_pt` |
| (c) Mitologia, folclore e história que inspiraram os animes (chakra no ioga, kitsune/Kurama, Jiraiya do teatro kabuki, ninjas históricos) | Sim: ukiyo-e anterior a 1930 = `PD-old`, imagens Open Access do Met = CC0; sprites CC0 para encenação | Met Open Access (ex.: objeto 76580, Jiraiya, 1854, `isPublicDomain: true`); Commons; sprites CC0 | Shorts de yokai: mediana de 11.560 nos 14 curtos da busca em inglês. Abas de Shorts de canais grandes de mitologia: Foca na História (1,51 mi inscritos), mediana de 5.350; See U in History (2,36 mi), mediana de 4.000. "kitsune lenda japonesa": mediana de 259 nos curtos. Busca "o que é chakra de verdade" desvia para espiritualidade e bem-estar | yt `c5_en`, `canal_foca`, `canal_seeu`, `c2_pt`, `c10_pt` |
| (d) Universo próprio de poderes no estilo anime | Sim (menor risco de direitos) | Sprites CC0 + efeitos CC0 (*2D Spell Effects*, OGA) + `Generated` para lacunas | Concentrada em sucessos isolados: Grimazure (animação própria "Mage VS Psychic", 1,9 mi) tem mediana de **473** nos 30 vídeos do canal | yt `canal_grimazure_videos`, `d4_en` |
| (e) Fan art dos personagens oficiais (o formato da referência) | **Não**: obra derivada sem licença; nem a emenda proposta `Holder-Program` cobre fan art ou personagem gerado por IA | — | ver ângulos de outros agentes | ADR 007, emenda proposta de 2026-10-17, item 4 |
| (f) Programa de licença do detentor (CSP da KADOKAWA) | Só depois da emenda `Holder-Program` (proposta, sem decisão) e só para títulos com diretriz. Não cobre fan art nem IA | Trechos do episódio, até 4 min por episódio de origem | 13 títulos com diretriz até 2026-10-17, nenhum de ninja/Shonen grande | `csp_kadokawa.md` (git f2ae12c) |

## Fatos

### 1. Fontes de pixel art com licença compatível

**Lista do projeto** [F] — `docs/decisions/007-contratos-de-dados.md`, decisão 4: aceitas `PD-US`, `PD-old`,
`CC0-1.0`, `CC-BY-2.0/2.5/3.0/4.0`, `Flickr-NKCR`, `Pexels`, `Generated` (Workers AI) e `Original`. Ficam fora
"CC-BY-SA (o compartilhamento pela mesma licença poderia alcançar o vídeo inteiro), qualquer NC (o canal pretende
monetizar) e licença não identificada". "Ampliar a lista de licenças exige nova ADR."

**Creative Commons CC0** — https://creativecommons.org/publicdomain/zero/1.0/deed.en
- [F] "You can copy, modify, distribute and perform the work, even for commercial purposes, all without asking
  permission."
- [F] Ressalva: a CC0 não afeta "the patent or trademark rights of any person", e outras pessoas podem ter direitos
  sobre a obra ou o uso dela, como "publicity or privacy rights".

**Kenney** — https://kenney.nl/support
- [F] "Yes, all game assets on the asset pages are public domain licensed (CC0)." / "You're free to use them, even in
  commercial projects." / "Attribution is not required."
- [?] Não procurei personagem ninja ou samurai no catálogo da Kenney. O acervo serve para cenário e interface genéricos.

**OpenGameArt (OGA)** — https://opengameart.org/content/faq (o WebFetch deu 403; lido com curl)
- [F] "I'm a commercial (closed-source) game developer. Can I use this art? Short answer: Yes, you can use this art.
  Even in commercial projects. Be sure to follow the terms of the license, though."
- [F] CC0: "Works released under this license may be copied, modified, distributed, performed or otherwise used in
  anyway without asking, crediting or notifying the creating artist. If you are using art, this license means
  commercial use is ok."
- [F] CC-BY: "commercial use is ok, so long as you provide appropriate credit and distribute the work in a way that
  does not include DRM."
- [F] OGA-BY 3.0/4.0: "derivatives of the CC-BY licenses […] which removes the restriction against technical measures".
- [F] Várias licenças no mesmo ativo: "You must follow only one of the licenses."
- [F] Licença trocada depois: "you are under absolutely no obligation to do so, because the license you obtained it
  under is irrevocable."
- [F] Busca avançada (arte 2D, filtro CC0), termos "ninja" e "samurai". Licença lida na página de cada ativo:

| Ativo | Autor | Data | Licença | Observação |
|---|---|---|---|---|
| https://opengameart.org/content/ninja-animated | DezrasDragons | 2015-07-20 | CC0 | "A ninja based on Jason-Em's Classic Hero"; plataforma, animado |
| https://opengameart.org/content/samurai-animated | DezrasDragons | 2015-07-20 | CC0 | idle, run, jump, sword attack, victory pose |
| https://opengameart.org/content/samurai-sprites | sebshady | 2017-01-19 | CC0 | do jogo *Seppuku Jisei*; 48x48, tags `japanese`, `pixelart` |
| https://opengameart.org/content/nesfeel-characters | Ragnar Random | 2025-01-11 | CC0 | "Samurai Duck", paleta NES |
| https://opengameart.org/content/2d-spell-effects | Mikodrak | 2013-05-14 | CC0 | 10 efeitos (fogo, raio, explosão), úteis para "poder" |
| https://opengameart.org/content/ninja-adventure-free-sprite e `ninja-girl-free-sprite`, `ninja-run-free-sprites` | pzUH | 2014-12 | CC0 | desenho vetorial em PNG, **não é pixel art** (gameart2d) |

**itch.io (filtro "assets-cc0")** — https://itch.io/game-assets/assets-cc0/tag-ninja e `/tag-samurai`

| Ativo | Licença declarada (campo "Asset license" + texto do autor) | Preço | Observação |
|---|---|---|---|
| https://pixel-boy.itch.io/ninja-adventure-asset-pack (Pixel-Boy e AAA) | [F] "They are released under the Creative Commons Zero (CC0) license. You can use any and all of the assets found in this package in your own games, even commercial ones. Attribution is not required but appreciated." Campo: "Creative Commons Zero v1.0 Universal"; "Content: No generative AI was used" | "Name your own price" (grátis) | [F] "Free top down ninja theme asset pack. 50+ Characters with animations and faceset, 30+ Monster […] 9 Bosses […] 30+ visual effect […] 100+ Sound effect, 37 Music". Top-down 16x16 |
| https://luizmelo.itch.io/martial-hero (LuizMelo, brasileiro) | [F] "This package can be used freely and commercially - CC0(creative commons zero). Credits are not required but I would appreciate it." | grátis | lateral, idle/run/jump/attack/death; tag `Ninja` |
| https://luizmelo.itch.io/fantasy-martial-characters | [F] CC0 no texto e no campo | [F] "Buy Now $5.00 USD or more" | **pago**: fere o custo zero (§2.1) |
| https://cyanglaz.itch.io/samuri-spritesheet-64x64 | [F] "License CC0" | grátis | samurai "cute", só idle/attack/block |
| https://deltasquib.itch.io/pix-realms-ninja-village-pack-1-turtle-village | [F] campo CC0; "Crediting me would be nice" | grátis | tag "No AI" |
| https://blackpotion.itch.io/training-ninja-assets | [F] o campo diz CC0, mas o texto diz "You can use the art provided by this asset pack for personal and commercial use […] You cannot redistribute this asset pack." | grátis | **campo e texto não batem**: tratar como licença própria, não como CC0 |

**LPC (Liberated Pixel Cup)**
- [F] https://lpc.opengameart.org/: a arte da competição é "dual licensed under CC BY-SA 3.0 and GPLv3".
- [F] README do gerador Universal LPC
  (https://raw.githubusercontent.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator/master/README.md):
  cada peça vem em CC0, CC-BY-SA, CC-BY, OGA-BY ou GPL; "If you wish to use LPC sprites in your project, you will
  need to credit everyone who helped contribute to the LPC sprites you are using."
- Consequência pela ADR 007: a maior parte cai fora (CC-BY-SA e GPL), e OGA-BY não está na lista.

**Lospec** — https://lospec.com/palette-list
- [F] Descreve-se como "a database of palettes for pixel art" (4.560 paletas), com tutoriais e ferramentas, como o
  "Procedural Pixel Art Generator". A página não descreve um acervo de arte para baixar nem os termos de licença do
  site.

### 2. Demanda por formato (yt-dlp, 30 resultados por busca, pausa de 3 s, sem 429)

- [F] **Referência** https://www.youtube.com/@pixelgeekBr/shorts (canal "pixel geekBr", `UCCJE-TCUXdsLrJjzLctfR7Q`):
  7.060 inscritos, 22 Shorts, mediana de 63 mil, máximo de 836 mil. Os mais vistos: "A matemática por trás do
  Infinito do Gojo" (836 mil), "A física por trás dos 4 atos do Tusk do Johnny" (230 mil), "Megumi's 10 Shadows
  explained with science" (212 mil), "A física por trás do Sangue Perfurante do Choso" (171 mil). Os temas são de
  *Jujutsu Kaisen*, *JoJo*, *Demon Slayer*, *To Aru* e *Eminence in Shadow*; nenhum de *Naruto*.
- [F] (a) busca "como naruto aprendeu rasengan shorts": 15 resultados de até 180 s, mediana de 25.769. Os mais vistos
  são trechos do anime: Animeto "Naruto vs Kakashi Rasengan vs Rasenshuriken" (10,1 mi, 35 s), "Los pasos para
  aprender el rasengan (Capitulo 89)" (130 mil). Radar Anime "COMO CADA NINJA APRENDEU O RASENGAN" tem 427 mil
  (duração não conferida). Em inglês ("how naruto learned rasengan pixel art shorts"): mediana de 1.932 nos curtos.
- [F] (b) busca "the physics behind anime power": nenhum resultado de até 180 s; os mais vistos são longos
  (Phanimations "Explaining Gojo's Infinity with Calculus", 3.127.260, 487 s; Anime Buzz Daily "6 Anime Powers That
  Are Secretly Real Science", 215.595). "rasengan physics explained": Swagkage "Explaining the Rasengan" 2.211.763
  (346 s); HitokageProduction "Rasengan in REAL LIFE - Naruto VFX" 153.733 (28 s).
- [F] (c) "yokai japanese folklore anime shorts": 14 curtos, mediana de 11.560 (Inaka Adventure "Kitsune, The Nine
  Tails", 29.485; See U in History "Kappa", 20.846). Abas de Shorts (40 mais recentes): Foca na História, mediana de
  5.350; See U in History, mediana de 4.000; Inaka Adventure (58 mil inscritos), mediana de 2.650. "real mythology
  behind naruto shorts": 9 curtos, mediana de 420 (Eastern Philosophy in Anime "The Naruto Run: REAL Origins…",
  1.490). "ninjas de verdade historia shorts": dois curtos (AFP "Japan's Last Ninja", 1,5 mi). Longos que unem o
  anime ao fato real: Asian Boss "Japan's 'Last Ninja' Explains The Naruto Run" (12.987.543); Histórias do Extremo
  Oriente "Jiraiya - A Lenda do Ninja dos Sapos" (142.437).
- [F] (c, chakra) "o que é chakra de verdade": mediana de 502; os mais vistos são de espiritualidade e bem-estar
  (Fatos Desconhecidos "Como despertar os poderes dos seus 7 chakras?", 1,58 mi). Ei Nerd "CHAKRA - EVERYTHING YOU
  NEED TO KNOW" tem 275.779.
- [F] (d) Grimazure (16,6 mil inscritos; descrição: "I'm a growing animator and a fan of Sakuga"): "Mage VS Psychic"
  1,9 mi (70 s) e "Mage VS Psychic 2" 297 mil; mediana de 473 nos 30 vídeos. "ninja pixel art animation": 26 curtos,
  mediana de 1.212; os mais vistos são paródias de franquias (Power Rangers, Ninjago, TMNT).
- [F] sticksimple (35,6 mil inscritos): "Demon Slayer Power System Explained in Under 8 Minutes" 351 mil; mediana de
  89 mil nos 15 vídeos longos. Não assisti para saber se usa personagem oficial.

### 3. Programas de licença de detentores

- [F] **KADOKAWA CSP** (pesquisa interna de 2026-10-17, `docs/pesquisa/research_notes/Nicho recap de anime/csp_kadokawa.md`,
  hoje só no histórico do git, commit `f2ae12c`; URLs lidas naquela data): é a MCN da KADOKAWA no YouTube. Para
  monetizar, o canal precisa do YPP e do contrato do CSP, com "service fee from the YouTube revenue generated"
  (formulário https://wwws.kadokawa.co.jp/support/csp/). O limite é de até 4 minutos por episódio. Fan art "não
  citada; arte de terceiros cai em 'conteúdo de terceiros'", e ilustração por IA dos personagens também não é
  mencionada. Não foi achado programa equivalente de Kodansha, Shueisha, Aniplex, Toho, Crunchyroll, Bandai Namco ou
  Pony Canyon.
- [F] ADR 007, emenda **proposta** de 2026-10-17 (`Holder-Program`), item 4: "Fora até haver resposta escrita do
  detentor: personagem gerado por IA, fan art, música do anime e imagem de episódio na miniatura."
- [F] ADR 007, emenda aceita de 2026-10-17 (`Citacao`): "Franquias fora até haver evidência de como o detentor trata
  ensaios: obras da Toei (*One Piece*, *Dragon Ball*) e da ShoPro (*Pokémon*)". A mesma emenda registra que "a
  Crunchyroll limita o uso de capturas a fins não comerciais".
- [F] **Khara (Evangelion)**, ANN de 2020-12-29
  (https://www.animenewsnetwork.com/interest/2020-12-29/khara-creates-guidelines-for-evangelion-fanart-keep-it-clean-folks/.167981):
  "Fan activities should generally be done without monetary compensation or for commercial purposes." /
  "Groundworks must be contacted for permission to use the IP for commercial purposes."
- [F] A busca achou diretrizes que permitem monetizar cortes com condições (*Dropkick on My Devil!*, 2022, só pela
  manchete da Automaton: "allows monetization of 'illegal' uploads with conditions"). O texto não foi lido.
- [F] **Wikimedia Commons, "Fan art"** (https://commons.wikimedia.org/wiki/Commons:Fan_art, editada em 2026-11-01):
  "you do not avoid copyright infringement merely by re-drawing an existing copyright work"; "Artworks that imitate
  the artstyles of other artists or media are allowed" se "they do not copy substantial elements"; elemento comum é
  aceito, ex.: "a drawing of a generic boy". Em "Free depictions of non-free works" (editada em 2026-10-05):
  "Tributes and replicas of artists' and works' aesthetics that don't lift any copyrighted characters or assets."

### 4. Imagem gerada (`Generated`) de personagem original em pixel art

- [F] **FLUX.2 [klein] 4B** (gerador do `scripts/provisorio/gerar_imagens_klein.py`, via Workers AI, cota grátis de
  10.000 neurons por dia segundo o docstring do script): https://huggingface.co/black-forest-labs/FLUX.2-klein-4B diz
  "Open weights available for commercial use under the Apache 2.0 license". A página do modelo no Workers AI
  (https://developers.cloudflare.com/workers-ai/models/flux-2-klein-4b/) aponta em "Terms and License" para
  https://bfl.ai/legal/terms-of-service ("Last Revised on August 1, 2026"): "We claim no ownership rights in and to
  Your Content". O uso comercial dos Outputs é ressalvado ("your use of your Output"), e é proibido usar o Output
  "to train, distill or fine-tune any other AI models". O usuário declara que o uso "will not breach any applicable
  law, contractual obligation or third party's right".
- [F] **Gemini (app do dono)**, registro interno `data/benchmarks/termos-gemini-imagem.md` (2026-11-14): "Google
  won't claim ownership over that content"; sem cláusula contra uso comercial; a política proíbe o que "Violates the
  rights of others, including privacy and intellectual property rights". A ADR 007 só prevê `Generated` pelo
  Workers AI; aceitar o Gemini depende de emenda (decisão do dono).
- [F] O CLAUDE.md, §6, limita a imagem gerada a lacunas: "no máximo 2 opções por cena e 12 por episódio (teto
  editorial)". O §2.4 diz que imagem gerada é ilustração, nunca registro.
- [F] Precedente no projeto: a protagonista em pixel art de `ainda-nao-adulto` "saiu de folhas geradas por IA"; o
  "registro do gerador está pendente no kit e vai ao gate 3"
  (`data/episodes/ainda-nao-adulto/plano-animacao.md`; `kit/LEIA.md`: "gerados com IA pelo dono em 2026-11-22,
  ferramenta não informada").

### 5. O que o projeto já tem em pixel art

- [F] `data/episodes/ainda-nao-adulto/plano-animacao.md` (2026-11-22): no motion-kit 0.24.0 existem `pixel_room`
  (quarto, atriz com 5 poses, paletas `night`/`bluehour`/`dawn`/`sun`, chuva), `pixel_building` (prédio de 7
  andares) e o estilo `pixel-art` (título digitado em bitmap e cenas `number`, `share`, `comparison`). O
  `pixel_stage` (cena por camadas com `actor`, `portrait`, `person`, `balloon`, `inset`, câmera) estava sem commit.
  Os figurantes foram "redesenhados sobre a pose `stand` da protagonista (`scripts/pixel-import/figurantes.py` no
  kit)".

## Inferências

- **[I] A licença não é o gargalo; o clique é.** Há sprites CC0 de ninja e samurai feitos por artistas, com
  animação, efeitos, música e sons (Ninja Adventure sozinho cobre elenco, monstros, efeitos, 37 músicas e mais de 100
  sons, tudo CC0). Isso respeita a regra do dono de usar "peças com licença aberta ou ilustrador" e a ADR 007 sem
  emenda. O que ninguém mediu é se o público de "curiosidade de anime" assiste sem o rosto do personagem.
- **[I] (b) tem a melhor relação gancho × risco.** No @pixelgeekBr, o que puxa views parece ser a promessa do título
  ("a física/matemática por trás de [poder com nome]"), e o nome do poder pode ser dito e escrito: o Commons aceita
  nomear o assunto "provided no original creative element has been taken". A explicação cabe em diagramas do kit, e
  o personagem genérico só encena. Os fatos de física exigem `claims` com fontes reais (§2.2). O que o poder faz na
  obra é descrição da obra, e o quadro `Citacao` serve exatamente para mostrar isso, com teto.
- **[I] (a) é o caminho mais arriscado das quatro.** Recontar "como Naruto aprendeu o Rasengan" passo a passo é o
  formato dos canais de trechos, cuja demanda vem da cena original. Um ninja genérico encenando "as 3 etapas" tende a
  virar fan art disfarçada se o sprite ganhar roupa laranja, bandana com símbolo ou marcas no rosto. Pelo Commons, só
  o "generic boy" sem elementos copiados passa. Para cada sprite, vale anotar em `usage_notes` que nenhum traço do
  personagem oficial foi acrescentado.
- **[I] (c) tem o registro mais limpo e a demanda mais fraca em Shorts.** A gravura de Jiraiya de 1854 é registro
  histórico de verdade (§2.4 satisfeito), não ilustração. Mesmo assim, canais de mitologia com milhões de inscritos
  ficam entre 4 e 5 mil de mediana nos Shorts. O tema chakra puxa para espiritualidade e saúde, o que pede cuidado
  para não afirmar efeito terapêutico. Funciona melhor como série de apoio do que como eixo do canal.
- **[I] (d) é o mais seguro e o mais lento.** Sem nome conhecido no título, a demanda depende de sucessos isolados
  (Grimazure: 1,9 mi em um vídeo e mediana de 473), e não há ponte com a busca do público de anime.
- **[I] O CSP não resolve o pixel art.** Ele cobre trechos do episódio e artes oficiais, não fan art nem personagem
  por IA, e afilia o canal inteiro a uma MCN com taxa sobre a receita. Para Naruto (Shueisha/Pierrot), não foi achado
  programa equivalente.
- **[I] `Generated` para personagem original só depois do registro.** FLUX.2 klein 4B (Apache 2.0, termos da BFL) é
  o candidato já previsto na ADR 007. Prompt que descreva traços de personagem protegido ("whisker marks, orange
  jumpsuit") gera obra derivada e fere os próprios termos (direito de terceiros). O teto de 12 imagens por episódio
  vale para longos; o teto de um Short não está escrito.
- **[I] Reaproveitamento do kit.** O estilo `pixel-art` (título em bitmap, cartões de número e comparação) e a câmera
  e as camadas do `pixel_stage` servem direto para os diagramas da (b). O quarto e o prédio são modernos e não servem
  para cenário ninja. Importar sprite sheets CC0 de terceiros no `pixel_stage` provavelmente exige trabalho no kit,
  algo parecido com o `scripts/pixel-import`, que não conferi. Os sprites de 16x16 a 64x64 precisam de escala inteira
  com vizinho mais próximo para não borrar em 1080x1920.
- **[I] Para a ADR 007, um ativo de itch.io pede três coisas:** `page_url` da página do pacote, o texto da licença
  copiado em `usage_notes` (o campo "Asset license" pode contradizer o texto, como no Black Potion) e o `sha256` do
  zip. OGA-BY e licenças próprias ("you cannot redistribute") ficam fora da lista sem emenda.

## Lacunas

- [?] **Nenhuma medida de demanda para a versão sem personagem oficial.** Não achei canal de "física por trás do
  anime" que use só personagem próprio e tenha números publicados. A forma de responder é um piloto curto, decisão do
  dono.
- [?] Não assisti a vídeos do @pixelgeekBr, do sticksimple nem do doc.offcall para confirmar a origem da arte (fan
  art própria, IA ou trechos). Fica para o ângulo de formato.
- [?] Diretrizes de fan work de Shueisha, Kodansha, Aniplex e Studio Pierrot não foram encontradas nesta busca; o
  texto da diretriz de *Dropkick on My Devil!* não foi lido (só a manchete).
- [?] A página de ajuda da Crunchyroll sobre capturas deu 403 e 302 nesta consulta; vale o registro da ADR 007.
- [?] A página de licença do Met (`/policies/image-resources`, `/hubs/open-access`) deu 429. O CC0 foi conferido no
  README de https://github.com/metmuseum/openaccess ("waived all copyright […] using Creative Commons Zero"; as obras
  cobertas aparecem "with the Creative Commons Zero (CC0) icon") e no campo `isPublicDomain` da API.
- [?] Termos de Bing Image Creator, Leonardo e outros geradores gratuitos não foram lidos. Só FLUX.2 klein e Gemini
  têm registro.
- [?] O catálogo da Kenney não foi varrido em busca de personagem oriental; o Universal LPC tem filtro por licença,
  mas não conferi quantas peças CC0 ou CC-BY servem a ninja.
- [?] O CLAUDE.md não fixa um teto de `Citacao` nem de imagem gerada por Short; os números da ADR (10 quadros, 8 s)
  são por vídeo.
- [?] Os números das abas de canal vêm arredondados pelo YouTube, e os da busca misturam vídeos longos e curtos. A
  mediana de "curtos" usa a duração de até 180 s como corte (Shorts podem ter até 3 min).
