# Construção e sobrevivência com clipes de IA — ângulo 4: alternativas dentro das regras (2026-11-26)

Pergunta do dono: vale entrar no nicho de sobrevivência e construção (cabana, abrigo, casa do zero, bushcraft,
construção primitiva) com clipes do Google Flow (~33 clipes de 10 s por mês, sem API paga), em canal novo pt-BR ou
como série no Cena e Conceito? Este arquivo cobre só as **alternativas que passam pelas regras do projeto**. Demanda,
concorrência e direitos de forma mais ampla ficam com os outros ângulos.

Consulta de todas as páginas: 2026-11-26. Contagens de licença do Commons vieram da API pública
(`commons.wikimedia.org/w/api.php`, até 100 arquivos por categoria ou 25 por busca), sem login.

## Conclusão

1. **O formato "puro" do nicho (bushcraft ou cabana do zero, sem narração, só clipes gerados) não passa pelas regras.**
   Ele é 100% ilustração gerada, que é exatamente o motivo do veto "sobrevivência recente" (`docs/ROADMAP.md:53`:
   "fotos de agência, vira 100% ilustração gerada"). O veto, ao pé da letra, fala de casos reais recentes (sem foto
   licenciável); a construção inventada não é "sobrevivência recente", mas herda o mesmo problema, e ainda bate na
   lista do YPP que não monetiza "AI-generated content made with generic or unoriginal templates" e "template-driven
   stories" (citado em `docs/pesquisa/nichos-clipes-ia-2026-11-26.md` §2). Leitura minha: o veto não alcança
   construção histórica narrada e pesquisada; alcança, pelo motivo, o vídeo de construção sem eixo próprio.
2. **Passa: construção como assunto histórico narrado, com eixo próprio.** Os três formatos que melhor cabem:
   - **A. "Como se construía X" com fontes** (taipa de pilão, pau a pique, casa medieval de pau e barro), no
     `roteiro-explicativo` com `claims` (§2.2). Clipe gerado só para o gesto que nenhuma foto mostra.
   - **B. "Um ano construindo como um camponês medieval" em segunda pessoa** (ADR 055, `fiction: true`), extensão
     direta do piloto `flow-piloto-colheita`. É o que mais aproveita os clipes e o que mais arrisca anacronismo.
   - **C. "O que dava errado na técnica"** (parede que racha, telhado que pega fogo, cupim no pau a pique), com
     fontes. É o eixo mais original e o mais distante do molde da "fazenda" de IA.
3. **Orçamento:** um longo de 8–9 min **não** cabe só em clipe gerado (seriam ~50 clipes; o mês tem ~33). Cabe com
   4–8 clipes por longo e o resto com Commons PD/CC0/CC-BY, quadros de manuscrito e pintura em domínio público e
   peças do kit. Short de 30–40 s: 3 clipes (como o piloto).
4. **Canal novo dedicado: não recomendo agora.** **Série dentro do Cena e Conceito, ligada à Idade Média e ao
   "como era ser X": sim, como teste**, mas ela esbarra na decisão do dono de 22/11 (fila de longos só com peças do
   kit, citada em `nichos-clipes-ia-2026-11-26.md` §3) e pede decisão nova, ou começa por Shorts.
5. Nenhum dos formatos é "o nicho de sobrevivência" que o dono viu. São vizinhos dele que o projeto consegue fazer
   sem fonte inventada e sem vídeo de IA solto. Se o que interessa é o formato puro, a resposta deste ângulo é não.

## Fatos

### Regras do repositório que decidem o caso

- `CLAUDE.md` §1: "Temas a evitar: sobrevivência recente (vira 100% ilustração gerada), true crime,
  Titanic/Hindenburg/Everest 1996 e Segunda Guerra". `docs/ROADMAP.md:53` acrescenta o motivo: "(fotos de agência,
  vira 100% ilustração gerada)". `docs/pesquisa/brainstorm-como-era-a-vida-2026-11-08.md:201` lê o veto como
  "sobrevivência recente com foto de agência" (desastre recente, campo de concentração).
- `CLAUDE.md` §2.2: nenhuma fonte inventada; `claims` com `source_ids` em toda afirmação de fato, exceto o
  `roteirista-ficcao-historica` (`"fiction": true`, ADR 055).
- `CLAUDE.md` §2.4: stock e imagem gerada são ilustração; imagem sintética realista de fato histórico exige
  divulgação de conteúdo alterado.
- ADR 007, item 4 (`docs/decisions/007-contratos-de-dados.md`): lista fechada `PD-US`, `PD-old`, `CC0-1.0`,
  `CC-BY-2.0/2.5/3.0/4.0`, `Flickr-NKCR`, `Pexels`, `Generated`, `Original`; fora CC-BY-SA e NC. Item 6: Coverr só à
  mão e sem os clipes "AI Generated" nem os da Shutterstock. Item 7: B-roll de banco entra sem som.
- ADR 007, emenda de 2026-11-26: `media: clip` aceita `Generated` com `provider: original`; `origin` com gerador,
  modelo e projeto; `usage_notes` com prompt e conferência de pessoas, marcas e texto; do áudio do gerador só som
  ambiente; "Clipe gerado é ilustração (§2.4), nunca registro do fato"; cena realista leva rótulo no Studio.
- ADR 055 (`docs/decisions/055-ficcao-historica-declarada.md`): formato "como era ser X" dispensa fichas, fontes e
  claims; o agente `.claude/agents/roteirista-ficcao-historica.md:15` manda "não afirme com precisão o que você não
  saberia sustentar (número, data, preço, nome específicos)".
- Custo: 30 créditos por clipe de 10 s no Omni 1.2 Flash; plano Pro com 1.000 créditos por mês
  (`data/benchmarks/termos-google-flow.md`). Daí os ~33 clipes. O Flow não aceita vídeo como referência
  (`data/episodes/flow-piloto-colheita/geracao.txt`).
- **Anacronismo já aconteceu no piloto:** "a casa do senhor saiu com cara de casa georgiana (século 18), não de solar
  do século 14"; o dono manteve sem regerar (`data/episodes/flow-piloto-colheita/geracao.txt`). O clipe 1 pediu
  "wattle and daub", chão de terra e fogo central sem chaminé (`prompts-flow.md`).
- Política do YouTube resumida em `docs/pesquisa/nichos-clipes-ia-2026-11-26.md` §2 (monetiza "using AI to visualize
  a unique character and narrative you invented"; não monetiza molde repetido nem clipes soltos; o revisor olha o
  canal inteiro). O mesmo relatório (§1) registra Worlds Before Us ("como era sobreviver em X no ano Y") e a reação
  pública a erro de época (History Hit, "Medieval Historian Reacts To HORRIFIC AI Slop", 1,09 mi).

### Política de conteúdo perigoso (YouTube)

Fonte: https://support.google.com/youtube/answer/2801964?hl=en (consulta 2026-11-26).
- "YouTube doesn't allow content that encourages dangerous or illegal activities that risk serious physical harm or
  death."
- Lista "Activities with a serious risk of severe burns, freezing, frostbite, or electrocution" e "Using weapons, like
  guns or knives, without proper safety precautions".
- Exceção EDSA (educacional, documental, científico, artístico), mas "Saying, 'Don't try this at home' is not
  sufficient context."

### Fontes de texto que existiriam (vistas só como resultado de busca ou resumo, salvo indicação)

| Fonte | O que é | Onde vi | Situação |
|---|---|---|---|
| Butser Ancient Farm | arqueologia experimental; casa da Idade do Bronze baseada nos buracos de poste de Dunch Hill, com "no evidence even for walls, or for a doorway"; parede de turfa testada; Maiden Castle House com ash nos esteios e hazel no trançado | [the-past.com](https://the-past.com/news/experimental-bronze-age-roundhouse-unveiled/), [butser.org.uk/maidencastle.html](https://butser.org.uk/maidencastle.html) (trechos de busca) | páginas não abertas por inteiro |
| Guédelon (França) | castelo do século 13 construído desde 1997 com técnicas da época e comitê científico | [Wikipedia](https://en.wikipedia.org/wiki/Gu%C3%A9delon_Castle), [Smithsonian](https://www.smithsonianmag.com/travel/a-medieval-castle-in-the-making-101292837/), [Archaeology, set.–out. 2025](https://archaeology.org/issues/september-october-2025/features/how-to-build-a-medieval-castle/) (resumo da busca) | páginas não abertas |
| EXARC Journal | revista de arqueologia experimental, "open access", listada no DOAJ; sumário diz "Copyrights: EXARC" | [exarc.net/issue-2025-1](https://exarc.net/issue-2025-1) (resumo da busca) | licença por artigo **não confirmada** |
| Taipa de pilão (definição técnica) | "socar a terra entre duas tábuas, por meio, entre outros instrumentos, do pilão em madeira" | [tese UFMG](https://repositorio.ufmg.br/bitstream/1843/BUOS-APDM6P/1/tese___avalia__o_da_integridade_mec_nica_em_paredes_de_taipa_de_pil_o.pdf) (trecho de busca) | não aberta |
| Taipa e pau a pique em São Paulo | livro *Construções paulistas* (Mackenzie), sumário com capítulos sobre pau a pique e taipa de pilão | [amostra PDF](https://www.mackenzie.br/fileadmin/ARQUIVOS/Public/top/midias_noticias/editora/Amostras/AMOSTRA_ConstrucoesPaulistas_-compactado.pdf) (trecho de busca) | só amostra |
| Patrimônio de terra (USP/IEA) | taipa de pilão, pau a pique e adobe como patrimônio | [iea.usp.br](https://www.iea.usp.br/publicacoes/projeto-sabatico-andrea-cavicchioli) (trecho de busca) | não aberta |
| IPHAN | só achei cartilhas gerais de conservação preventiva (2020, 2021) | [gov.br/iphan](https://www.gov.br/iphan/pt-br/assuntos/noticias/iphan-lanca-material-sobre-a-preservacao-da-cultura-catarinense/conservacao-preventiva-de-imoveis-antigos-em-nucleos-historicos.pdf) | **publicação do IPHAN sobre taipa não encontrada** |
| Anais do Museu Paulista | artigos no Commons como PDF em **CC BY 4.0**, ex. "Das caixas da casa colonial às arcas do Museu Paulista", "Em casas térreas com alcovas … São Paulo, 1875 e 1900" | API do Commons (busca "Debret casa") | licença vista; conteúdo não lido |

### Imagem e vídeo licenciados para complementar (licença lida na API ou na página do Commons, 2026-11-26)

Distribuição por categoria do Commons (primeiros arquivos que a API devolveu):

| Categoria | Arquivos | Licenças |
|---|---|---|
| Rammed earth | 100 | CC BY-SA 4.0: 47 · CC BY-SA 3.0: 27 · PD: 9 · CC BY 3.0: 6 · CC BY 2.0: 3 · CC0: 1 · outros SA: 7 |
| Wattle and daub | 41 | CC BY-SA (3.0/4.0/2.0): 24 · CC0: 7 · CC BY 3.0: 4 · PD: 3 · CC BY 4.0: 2 · CC BY 2.0: 1 |
| Wattle and daub in Brazil | 11 | CC BY-SA: 8 · CC BY 3.0: 2 · CC BY 2.0: 1 |
| Butser Ancient Farm | 26 | CC BY-SA 2.0: 17 · CC BY-SA 4.0: 3 · CC BY 4.0: 4 · CC BY 2.0: 2 |
| Ocas | 23 | PD: 7 · CC BY 3.0 br: 5 · CC BY-SA: 6 · CC BY 2.5: 2 · CC BY 2.0: 2 · CC0: 1 |
| Stilt houses in Brazil | 28 | PD: 12 · CC BY-SA: 14 · CC BY 2.0: 1 · CC BY 3.0 br: 1 |
| busca "Guédelon chantier" | 25 | quase tudo CC BY-SA (fora) |

Exemplos aceitáveis pela ADR 007 (licença como a API mostrou; conferir autor e página antes do gate 3):

- Pau a pique: `File:Casa de pau a pique, típica no interior do nordeste. (1376815610).jpg` (CC BY 2.0);
  `File:CASA DE SAPÉ EM BOITUVA - … CASA DE PAU À PIQUE. - SAPÉ LITTLE HOUSE - panoramio.jpg` (CC BY 3.0).
- Taipa/pisé: `File:Percée d'un mur d'enceinte en pisée pour création d'un portail en novembre 2022 (France).JPG`
  (CC0); `File:2017-08-24 South wall and stone plinth, Paderne Castle (1).JPG` (CC BY 3.0, muralha de taipa).
- Pau e barro europeu: `File:Mur en torchis à Oetz 01.JPG` a `03` (CC0); `File:WattleAndDaubBedfordMuseum.JPG` (PD);
  `File:Late Neolithic - Copper Age wattle-and-daub houses from Quadrato di Torre Spaccata, Rome.png` (CC BY 4.0).
- Telhado de palha: `File:Thatcher at work 2.jpg` (CC0); `File:Thatcher-loc.jpg` (PD).
- Arqueologia experimental: `File:Butser Ancient Farm 7.jpg`, `9.jpg` (CC BY 2.0); `File:Butser Forge Interior -
  55403949264.jpg`, `File:General View of Buster Ancient Farm.jpg` (CC BY 4.0);
  `File:Project illustration for the Chantier Médiéval de Guyenne, France.jpg` (CC0).
- Vídeo real: `File:Château Guédelon avec L'histoire au quotidien.webm` (CC BY 3.0, ~146 s). O outro vídeo de
  Guédelon, do moinho, é CC BY-SA 4.0 (fora).
- Brasil, domínio público: `File:Pauvre famille dans sa maison by Jean-Baptiste Debret.JPG`, `File:Visita a uma
  fazenda by Jean Baptiste Debret.jpg`, `File:Habitação de Negros. Rugendas.jpg` (PD); ocas:
  `File:Ermanno Stradelli oca.png` (PD), fotos de Olga Nordenskiöld no SMVK (PD), `File:Kamaiurá village in Xingu
  Indigenous Park.jpg` (CC BY 2.5).
- Palafita: `File:Palafita Brasil.JPG` (CC BY 3.0 br, que a ADR 007 aceita como CC-BY 3.0 BR pelo §2.3 do
  `CLAUDE.md`); `File:O homem do igarapé.jpg` (CC BY 2.0).
- Bancos: Pexels — "All photos and videos on Pexels are free to use", "Attribution is not required", "You can modify",
  e "Identifiable people may not appear in a bad light" ([pexels.com/license](https://www.pexels.com/license/)).
  Pixabay — uso livre e modificação, mas "If Content contains any recognisable trademarks, logos or brands, you
  cannot use that Content for commercial purposes" e "You cannot use Content in a misleading or deceptive way"
  ([pixabay.com/service/license-summary](https://pixabay.com/service/license-summary/)). Não fiz busca nos bancos
  (API com cota só com pedido do dono, `CLAUDE.md` §8).

## Inferências

### Formatos que passam (com estimativa de clipes)

| Formato | Por que é original | Fontes reais que existiriam | Clipes por vídeo | Cabe em ~33/mês? |
|---|---|---|---|---|
| **A. "Como se construía X na época Y"** (casa camponesa inglesa do séc. 14; taipa de pilão paulista; pau a pique) — `roteiro-explicativo`, longo 16:9 ou Short | pesquisa própria, tese e conta ("quantas pessoas, quantos dias, quanta terra"); a voz e a montagem são do projeto | Butser e Guédelon (relatos de obra), EXARC (licença a confirmar), teses UFMG/USP, *Construções paulistas*, Anais do Museu Paulista (CC BY 4.0); fotos Commons acima | longo: 4–6 (só os gestos: socar a taipa, trançar o pau a pique, cobrir com palha); Short: 2–3 | sim: 1 longo + 4 Shorts ≈ 6 + 12 = 18 |
| **B. "Um ano construindo como camponês medieval"** (segunda pessoa, ADR 055) — Short em série ou longo | personagem e enredo inventados (o caso que a política diz monetizar); cada episódio muda a estação, o problema e o desfecho | dispensa fichas (ADR 055), mas a regra do agente pede forma geral onde não houver base; na prática, Butser/Guédelon como referência visual para o prompt | Short: 3 (piloto); longo: 10–15 (não cabe com o resto do mês) | Shorts sim (até ~8–10 por mês); longo inteiro gerado, não |
| **C. "O que dava errado"** (taipa sem beiral que se desfaz na chuva, palha e fogo, cupim e barbeiro no pau a pique) — explicativo com fontes | eixo de falha e consequência, que o vídeo de construção bem-sucedida não tem; conversa com o tom acolhedor (errar faz parte) | teses de conservação (UFMG, ultrassom em trincas), cartilhas do IPHAN de conservação preventiva, relatos de obra de Guédelon/Butser ("no evidence even for walls") | 3–5 (o momento da falha, que foto nenhuma tem) | sim |
| **D. Técnicas vernaculares brasileiras** (taipa, pau a pique, oca, palafita) | pouca oferta em pt-BR com pesquisa (não medido aqui); acervo PD brasileiro (Debret, Rugendas, Nordenskiöld) | livros e teses acima; IPHAN só com cartilha geral até agora | 3–5 | sim |
| **E. B-roll de construção no ensaio longo** (2–3 planos de abertura ou pausa) | o ensaio continua sendo o eixo | as do ensaio | 2–3 | sim, mas bate na regra "só kit" dos longos (22/11) |

Leitura do orçamento (~33 clipes, ~30% de refação como o relatório de 26/11): A + C em Shorts e um longo híbrido por
mês, ou B em 6–8 Shorts, cabe. Um canal novo com 3 longos por semana não cabe, a não ser que o longo use quase só
Commons e kit, e aí o clipe gerado deixa de ser o diferencial.

### O que fica de fora pelas regras

- **Bushcraft ou cabana "de verdade" sem narração** (o molde de "Primitive Technology" refeito com IA): 100%
  gerado, sem pesquisa e com o mesmo desfecho (a casa fica pronta). É o caso de molde repetido da política.
- **Vídeo que parece registro real de alguém construindo**: viola §2.4 se apresentado como real; com estilo
  realista, exige rótulo de conteúdo sintético; sem a narração dizendo que é reconstrução, engana.
- **Sobrevivência recente** (náufrago, perdido na mata, desastre): vetada pelo §1.

### Riscos específicos

1. **Técnica perigosa imitável.** Fogo dentro de casa de palha, telhado sobre esteio improvisado, faca e machado sem
   proteção, abrigo de neve. A política do YouTube veda conteúdo que incentive risco grave e diz que "não tente em
   casa" não basta. Saída: narrar como história ("era assim, e por isso pegava fogo"), nunca como tutorial; nada de
   passo a passo com medidas; o formato C transforma o risco em assunto.
2. **Técnica errada ensinada como certa.** O modelo gera o que parece plausível, não o correto (o pau a pique sem
   trançado, a taipa sem taipal). Em A, C e D o roteiro descreve a técnica pela fonte e o clipe só ilustra; quando o
   clipe errar a técnica, regerar ou trocar por foto do Commons.
3. **Anacronismo.** Já ocorreu no piloto (casa georgiana no séc. 14). O público de história caça isso (History Hit).
   Saída: lista de conferência por clipe no gate 3 (telhado, chaminé, vidro, ferramenta de metal, roupa),
   referência visual do Commons no prompt, e preferir o estilo guache não realista do piloto.
4. **Parecer registro real (§2.4).** Com guache, a divulgação vai na descrição; com estilo realista, rótulo no
   Studio. Em A e D, misturar foto real de taipa com clipe gerado pede separação visível (selo "reconstrução" no
   clipe, por exemplo), senão o espectador lê o gerado como documento.
5. **Povos indígenas (oca).** Fotos do Commons incluem rituais e luto (ex.: arquivos do Kuarup em CC BY 3.0 br com
   "família chorando parente morto"). Gerar indígena por IA ou usar foto de ritual pede cuidado redobrado; eu deixaria
   a oca fora do primeiro teste.

### Canal novo dedicado × série no Cena e Conceito

| | Canal novo pt-BR | Série no Cena e Conceito |
|---|---|---|
| Prós | identidade clara para quem busca construção; não mistura com filosofia; pode testar sem afetar as métricas do canal principal | Idade Média já lidera no canal (`nichos-clipes-ia-2026-11-26.md` §3); "como era ser X" e ADR 055 já existem; o piloto colheita é o mesmo mundo; o revisor do YPP olha o canal inteiro, e uma série curta num canal pesquisado pesa menos; Shorts cortados de longo já têm receita |
| Contras | ~33 clipes não sustentam cadência de canal (o relatório de 26/11 estima ~11 Shorts por mês sem longo atrás); o canal inteiro seria de IA, o que concentra o risco de "inautêntico"; os canais de IA genéricos da amostra ficaram em 700–6 mil inscritos; partida do zero | público é de 20–30 anos com desânimo, e construção não é o assunto dele: precisa da ponte (o que essa vida diz sobre a sua, "ensaio sobre você"); a regra de 22/11 (longos só com kit) pede decisão do dono; risco de anacronismo atinge a reputação do canal que já existe |
| Minha leitura | não agora | sim, como teste em Shorts (B e C), e um longo híbrido A/C só se o dono abrir exceção ao "só kit" |

Primeiro teste sugerido (dentro do mês): 3 Shorts B ("um ano construindo": verão, colheita da palha, inverno), 1
Short C ("por que a casa medieval pegava fogo"), medidos contra os Shorts de tela dividida, como o piloto. ~12 clipes
mais refação.

## Lacunas

- **Nenhuma publicação do IPHAN específica sobre taipa ou pau a pique** foi achada; só cartilhas gerais. Falta buscar
  os Cadernos Técnicos do IPHAN e o "Manual de conservação de taipa" (se existir).
- **Licença dos artigos do EXARC** não confirmada (a página diz "open access" e "Copyrights: EXARC"); não usar
  figura do EXARC até ler a licença por artigo ou o registro no DOAJ.
- Teses, livros e páginas de Butser/Guédelon vistos só por trecho de busca; nenhum foi aberto nem fichado. Sem isso,
  nada deles entra como `claim`.
- Licenças do Commons conferidas só pela API (campo `LicenseShortName`); autor, página e categoria do país de origem
  (regra de DP do Commons) ainda não foram lidos arquivo a arquivo. Algumas categorias de busca trouxeram arquivos
  fora do assunto (ex.: pinturas do Museu Paulista em "Stilt houses in Brazil").
- Pexels, Pixabay e Coverr não foram buscados (API com cota exige pedido do dono). Não sei quantos clipes de taipa,
  barro ou palha sem pessoas reconhecíveis existem lá.
- Acervos de cinejornal em domínio público (Open Beelden, LoC) podem ter filmes de ofícios; vi só um item
  (`File:RIET VOOR DE GETEISTERDE GEBIEDEN-PGM4011863.webm`, PD, 85 s, assunto não conferido).
- Demanda do nicho de construção/bushcraft com IA em pt-BR não foi medida por este ângulo.
- Não conferi se o Flow gera de forma estável técnicas específicas (taipal, trançado de pau a pique) nem quantas
  refações isso custa.
