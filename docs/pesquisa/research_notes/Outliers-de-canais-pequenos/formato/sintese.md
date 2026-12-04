# Síntese: como os outliers de canal pequeno são feitos (2026-11-27)

Pergunta do dono: como são os temas desses vídeos, como eles são montados e como são as miniaturas.

A amostra saiu da busca de outliers do mesmo dia
([outliers-2026-11-27.md](../../banco-de-ideias-2026-11-27/outliers-2026-11-27.md), parte 4): 9 vídeos que furaram
em canais pequenos e 1 que não furou, do mesmo canal e do mesmo molde de um dos que furaram. Método da skill
`analise-de-formato`, passos 1 a 4: download em 360p, medição por script, uma ficha por vídeo (nesta pasta) e
conferência da sessão principal. Os passos de batidas, molde e partitura não rodaram: ainda não há episódio nosso
para comparar.

Material baixado (516 MB, fora do Git): `data/cache/nicho/Outliers-de-canais-pequenos/`. A lista está em
`amostra.tsv`; a folha das dez miniaturas, em `capas-amostra.jpg`.

Tipo de cada linha: **medida** sai dos scripts; **leitura** vem das fichas e das folhas de quadros; **inferência** é
da sessão principal.

## A amostra em números (medida)

| Vídeo (canal) | Views | Duração | Palavras/min | Cortes/min | "Você" por mil | Capítulos |
|---|---:|---:|---:|---:|---:|---:|
| O Brasil não tinha SUS até 1988 (Arquivo Brasil), `-PEs7gnBeGU` | 305.006 | 34:58 | 143 | 12,3 | 4,6 | 0 |
| O vale-transporte só virou obrigatório em 1987 (Arquivo Brasil), `Vq8-8wT4zss`, **não furou** | 176 | 43:09 | 142 | sem vídeo | 3,8 | 0 |
| Por que quase ninguém era gordo nos anos 70 (NoMeuTempo), `F6df4Dd1mk4` | 328.145 | 21:48 | 177 | 9,1 | 1,3 | 14 |
| como era ter 15 anos no brasil em 1982 (Brasil de Outros Tempos), `13ndQWrNi5M` | 26.374 | 12:06 | 127 | 7,9 | 1,3 | 0 |
| Como era viver no Rio de Janeiro logo após a Abolição? (E SE VOCÊ VIVESSE...), `BGNt99roP_4` | 63.724 | 11:38 | 156 | 10,8 | 28,6 | 0 |
| Assim era viver em Salvador em 1960 (Brasil para Viver), `ud6LrPyiIVA` | 125.364 | 17:55 | 140 | 0,1 (só fusão) | 0,8 | 0 |
| Como era a vida real nos castelos medievais (History of Tomorrow), `CvhWzM6HC8Y` | 200.699 | 11:00 | 135 | 3,2 (troca por escurecimento) | 0,7 | 10 |
| A vida dentro de um castelo medieval no inverno, anos 1200 (Avesso), `suV2TVrBOCg` | 313.893 | 34:18 | 141 | 11,5 | 7,0 | 10 |
| Desencanto: a fase que ninguém te explica (Diógenes de Sínope), `04qd_4hgex0` | 288.136 | 20:59 | 137 | 17,8 | 22,2 | 8 |
| Por que as pessoas lúcidas perdem o "encanto" pela vida, Tolstói (A Sombra Do Eu), `r8DLx7oRjWs` | 442.195 | 20:58 | 135 | 7,0 | 11,3 | 0 |

O medidor só conta corte seco. Nos vídeos de Salvador e dos castelos a troca é por fusão ou escurecimento, e as
folhas mostram muito mais planos do que a medida.

## Alcance e reação (medida)

Pergunta seguinte do dono: quais tiveram os números mais interessantes. Views, curtidas, comentários e data de envio
vêm do `info.json` de cada vídeo (baixado em 2026-11-27); inscritos e mediana do canal, de
[outliers-canais.csv](../../banco-de-ideias-2026-11-27/outliers-canais.csv).

| Vídeo (canal) | Views | Dias no ar | Views por dia | Inscritos do canal | Views por inscrito | Vezes a mediana do canal | Curtidas (por mil views) | Comentários (por mil views) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Castelo no inverno (Avesso) | 313.893 | 25 | 12.556 | 1.590 | 197,4 | 130,8 | 4.302 (13,7) | 131 (0,4) |
| Tolstói (A Sombra Do Eu) | 442.195 | 63 | 7.019 | 35.300 | 12,5 | 27,6 | 10.005 (22,6) | 467 (1,1) |
| Ninguém era gordo (NoMeuTempo) | 328.145 | 50 | 6.563 | 2.100 | 156,3 | 273,5 | 3.613 (11,0) | 452 (1,4) |
| SUS (Arquivo Brasil) | 305.006 | 62 | 4.919 | 5.700 | 53,5 | 333,0 | 13.799 (45,2) | 2.000 (6,6) |
| Desencanto (Diógenes de Sínope) | 288.136 | 73 | 3.947 | 27.200 | 10,6 | 37,4 | 6.949 (24,1) | 441 (1,5) |
| Castelos, 11 min (History of Tomorrow) | 200.699 | 58 | 3.460 | 408 | 491,9 | 407,9 | 1.174 (5,8) | 33 (0,2) |
| Salvador em 1960 (Brasil para Viver) | 125.364 | 69 | 1.817 | 1.700 | 73,7 | 150,0 | 1.397 (11,1) | 45 (0,4) |
| O Rio depois da Abolição (E SE VOCÊ VIVESSE...) | 63.724 | 44 | 1.448 | 242 | 263,3 | 289,7 | 716 (11,2) | 98 (1,5) |
| Ter 15 anos em 1982 (Brasil de Outros Tempos) | 26.374 | 70 | 377 | 812 | 32,5 | 20,3 | 378 (14,3) | sem dado |
| Vale-transporte (Arquivo Brasil), **não furou** | 176 | 16 | 11 | 5.700 | 0,03 | 0,2 | 15 (85,2) | sem dado |

Como ler a tabela:

- "Dias no ar" vai do envio até 2026-11-27. "Views por dia" é a média desde o envio. Como a onda desses vídeos é
  curta (parte 4 das notas dos outliers), o vídeo mais novo aparece mais rápido nessa conta: o do Avesso tem 25 dias
  e os outros que furaram, de 44 a 73.
- "Inscritos" é o número de hoje, já depois do vídeo.
- As views são as exatas dos metadados. Nas notas dos outliers elas vêm arredondadas da lista do YouTube, e a conta
  de vezes a mediana pode diferir um pouco (com os 63 mil da lista, o Rio daria 286; aqui dá 289,7).
- O total de comentários do SUS vem redondo (2.000) nos metadados: vale como "cerca de 2 mil".
- As 85,2 curtidas por mil do vídeo que não furou são 15 curtidas em 176 views: número pequeno demais para comparar.

Quanto o canal depende de um vídeo só (do CSV: outliers entre os longos de três meses, e a fatia do maior vídeo do
canal nas views desses longos): Diógenes de Sínope, 13 de 47 e 19%; A Sombra Do Eu, 7 de 27 e 24%; Brasil para
Viver, 8 de 27 e 29%; Brasil de Outros Tempos, 4 de 51 e 45%; NoMeuTempo, 4 de 34 e 59%; Arquivo Brasil, 8 de 38 e
69%; Avesso, 5 de 16 e 70%; E SE VOCÊ VIVESSE..., 1 de 19 e 93%; História do Amanhã (History of Tomorrow), 3 de 12 e
95%. Em três desses canais o maior vídeo não é o da amostra: "Metanoia" no Diógenes de Sínope, o de Brasília no
Brasil para Viver e o dos costumes de vizinhança no Brasil de Outros Tempos.

Leitura (inferência):

1. **O mais rápido** é o castelo no inverno: 12,6 mil views por dia; o segundo, Tolstói, tem 7,0 mil.
2. **A maior reação** é a do SUS: 45,2 curtidas por mil views, contra 5,8 a 24,1 nos outros que furaram, e 6,6
   comentários por mil, contra 0,2 a 1,5.
3. **Os dois ensaios** têm perto do dobro de curtidas por mil dos vídeos de passado, tirando o SUS (22,6 e 24,1
   contra 5,8 a 14,3).
4. **O maior salto e a menor reação** são do vídeo de castelos de 11 min: 491,9 views por inscrito, 5,8 curtidas por
   mil e 33 comentários.
5. **Duração:** os cinco de mais views têm de 21 a 35 min; os quatro de menos, de 11 a 18 min.
6. **Repetição:** o Diógenes de Sínope é o canal da amostra com mais outliers e com as views mais espalhadas.

## Os temas (leitura)

O recorte é estreito: um lugar, um tempo e uma situação. Cada vídeo segue um fio só.

| Vídeo | Fio |
|---|---|
| SUS | oito crenças sobre a saúde de antes ("traços de um retrato falado"), corrigidas em ordem de data, de 1543 a 1993, com a lei e o ano de cada passo; a pergunta do balcão ("você tem a carteirinha?") volta |
| Ninguém era gordo | 12 motivos em contagem regressiva; o número 1 vira o jogo: muita gente era magra por falta de comida (19:38) |
| Ter 15 anos em 1982 | um dia comum, do despertador à hora de dormir, com um adolescente-tipo; a contradição da abertura (responsabilidade de adulto, pouca liberdade) volta em cada parada |
| O Rio depois da Abolição | uma cena em segunda pessoa: o policial pergunta de que você vive (0:00), a cena fica em suspenso e se resolve em 8:14; a chave (9 vezes) e o recibo (7 vezes) voltam |
| Salvador em 1960 | retrato de um ano por assunto (relevo, transporte, bairros, moradia, economia), sem pessoa nem caso |
| Castelos (11 min) | passeio por problemas, mito contra realidade (frio, sujeira, higiene, cerco, trabalho, noite, banquetes), sem personagem |
| Castelo no inverno (34 min) | o inverno como moldura (o portão fecha em 0:35 e reabre em 33:26) e uma fila de "inimigos" (a pedra fria, a lenha, o escuro, a água, a despensa); uma promessa guardada em 2:04 e paga em 28:02 |
| Desencanto | dá nome a um estado (1:19) e passa por um pensador por bloco (Weber, Camus, Tolstói, Jung, Nietzsche), até "as duas saídas" |
| Tolstói | um autor só, contado por seis obras, com cenas de hoje no meio de cada bloco |

Três dos vídeos de nostalgia recusam a nostalgia na própria fala: o número 1 do "ninguém era gordo"; "nem uma
época simplesmente melhor" (15 anos, 11:08); e Salvador, em 7:24.

## A montagem (medida e leitura)

1. **Nenhum tem apresentador** (0 de 9). É narração por cima de imagem. A fala vai de 127 a 177 palavras por
   minuto; 7 dos 10 ficam entre 135 e 143.
2. **Abertura sem vinheta.** Nenhum apresenta o canal antes do conteúdo. 7 de 10 põem "você" numa cena nos primeiros
   25 segundos ("Você já chegou num balcão de hospital com dor, com febre ou com um filho no colo?"; "Outubro de
   1890. Você atravessa uma praça do centro do Rio…"). A promessa fica clara até cerca de 1 minuto em 9 de 10; no
   Desencanto o nome só vem em 1:19. Só o Arquivo Brasil pede inscrição antes do conteúdo (1:33), depois da
   promessa.
3. **De onde vem a imagem** (pela aparência; só um vídeo declara):

   | Base | Vídeos | Movimento e texto |
   |---|---|---|
   | imagem realista gerada, parada | Ninguém era gordo (32 de 32 quadros; a descrição declara IA); 15 anos em 1982 (32 de 32; a descrição diz "reconstituições visuais") | zoom lento, uma imagem por frase (6,6 e 7,6 s por plano), legenda queimada |
   | vídeo gerado realista | os dois de castelo (31 e cerca de 28 de 32); Salvador (32 de 32) | em movimento, sem texto na tela |
   | desenho animado gerado | o Rio de 1890 (32 de 32) | em movimento; o mesmo rapaz volta em 11 dos 32 quadros; sem texto da edição |
   | documentário misto | SUS: imagem gerada (cerca de 12 de 32), foto e TV antigas (7), cartões de texto (6), banco de imagens (5) e tela da Wikipédia (2) | 12,3 cortes por minuto; cartões com número e linha "FONTE", frase-chave e linha do tempo |
   | desenho antigo e cinema mudo | Desencanto: desenhos dos anos 1920–30 e animações de outros autores (cerca de 24 de 32), filme antigo (5) | preto e branco em moldura de TV antiga; legenda no centro, com uma palavra colorida; 3,4 s por plano |
   | pintura digital gerada | Tolstói (21 de 32) | zoom lento, 8,6 s por plano; o rosto de Tolstói muda de um quadro para outro |

4. **Fonte.** Dois canais dizem a lei e o ano na fala (Arquivo Brasil e E SE VOCÊ VIVESSE...). Três listam fontes
   na descrição (NoMeuTempo, com 6 links; E SE VOCÊ VIVESSE...; A Sombra Do Eu, com as obras). Os outros não citam
   nada. Só o NoMeuTempo declara as imagens de IA.
5. **Fecho.** A última ideia volta à abertura (a pergunta do balcão, o portão, a praça, o truque de mágica). 5 de 10
   fecham com uma pergunta para os comentários; em 3 ela já vem com respostas prontas (Avesso, 15 anos e Tolstói).
6. **O que furou e o que não furou são montados igual.** No Arquivo Brasil, o do SUS (305 mil) e o do
   vale-transporte (176) têm 143 e 142 palavras por minuto, a mesma abertura (cena de hoje com "você", a surpresa,
   "então, como…?" aos 52 s e aos 42 s, a lista do que vem e o pedido de inscrição) e a mesma capa.

## As miniaturas (leitura da folha `capas-amostra.jpg`)

- **Brasil de antes:** imagem com cara de foto antiga, pessoa ou família em primeiro plano, uma etiqueta pequena com
  o ano ("ANOS 70", "BRASIL 1982", "ANTES DE 1988") e de duas a quatro palavras grandes em caixa colorida, que dão
  a surpresa ou fazem uma pergunta ("NINGUÉM ERA GORDO", "JÁ ERA ADULTO?", "E QUEM NÃO PODIA PAGAR?", "RIO LIVRE?").
  A de Salvador é um antes e depois, com uma seta.
- **Idade Média:** uma cena com gente e um detalhe de riso ou nojo, com três palavras ("O LADO PODRE"); ou um
  cartaz de filme, o castelo na neve com um título pequeno ("INVERNO · 1200").
- **Ensaio:** de uma a quatro palavras numa faixa preta no alto e uma ilustração estranha (um esqueleto de óculos
  escuros num campo de girassóis; uma multidão eufórica e um rapaz sozinho, apontado por uma seta).
- **Fora das regras do projeto:** a capa do vale-transporte (e a do seguro-desemprego, vista na folha da parte 4)
  põe à direita um homem de bigode e faixa presidencial, que lembra um presidente real.

## O que dá para levar e o que não dá (inferência)

| Dá para levar (forma) | Não dá (material ou regra do projeto) | Substituto |
|---|---|---|
| narração sem apresentador, imagem parada com zoom, uma imagem por frase | foto e TV antigas sem licença registrada (SUS) | acervo em domínio público ou imagem original |
| abrir com "você" numa cena e fechar voltando a ela | tela da Wikipédia (CC-BY-SA, fora da lista da ADR 007) | cartão de texto do kit com a fonte primária |
| cartão de número com a fonte, frase-chave e linha do tempo (SUS) | animação de outros autores (Desencanto) | desenho até 1930 em domínio público, conferido caso a caso, ou peças do kit |
| o mesmo personagem desenhado voltando no vídeo inteiro (o Rio de 1890) | rosto parecido com o de pessoa real na capa | personagem do canal |
| uma promessa guardada para o fim e paga com hora marcada (Avesso) | imagem realista gerada de fato histórico sem aviso | desenho, ou o aviso de conteúdo alterado |

Onde um vídeo nosso ficaria acima da amostra: fonte com nome na fala ou na tela, personagem que não muda de rosto
e cena sem erro de época. O vídeo do Rio mostra documentos em inglês e um policial de capacete inglês; o do SUS, um
"MEMORANDO SECRETO" com palavras que não existem.

## Quais se destacam (inferência)

Pergunta seguinte do dono: quais têm as coisas mais interessantes. Cruzando a tabela de alcance com as fichas:

- **Número e forma juntos: castelo no inverno (Avesso).** O mais rápido da amostra e o mais bem construído: moldura
  do portão, blocos com nome ("inimigos") ligados por causa ("Água custava fogo, fogo custava lenha, lenha custava o
  outono inteiro de trabalho.", 14:53), promessa paga e o limite dito em primeira pessoa (28:13). Nada depende de
  material de terceiros. É o recorte da pauta `data/episodes/idade-media-inverno/pauta.md`, que já o cita.
- **Repete e fala com o público do Cena e Conceito: Desencanto (Diógenes de Sínope).** Cenas pequenas antes do nome
  ("Isso tem nome. Chama-se desencanto.", 1:19) e a objeção de quem assiste dita e concedida ("Justo. Você tem razão
  em desconfiar.", 11:17). A imagem é toda de terceiros: só a forma do texto se aproveita.
- **Reação mais forte e tema que pede fonte: SUS (Arquivo Brasil).** Uma crença por bloco, respondida curto ("A
  primeira parte é verdade. A segunda não.", 10:19), e a volta a um objeto de hoje (o cartão do SUS, 32:01). A onda
  do canal foi curta e parte da imagem é de terceiros.
- **Forma rica, número menor: o Rio depois da Abolição.** A lei vira uma pergunta feita a uma pessoa ("Você lê essa
  frase e percebe que ela não pergunta quem você é. Ela pergunta onde você trabalha e onde você dorme.", 4:32); a
  chave e o recibo carregam a tese. 63,7 mil views, num canal de 242 inscritos.
- **Número alto, forma comum: castelos de 11 min.** Lista de problemas, sem personagem, e a menor reação da amostra.

## Limites

- São 10 vídeos de 9 canais. Serve para descrever, não para dizer o que anda com mais views.
- O áudio não foi ouvido: voz humana ou sintética, trilha e efeitos ficam sem dado.
- A origem da imagem é leitura pela aparência dos quadros; só o NoMeuTempo declara.
- Conferido pela sessão principal: as folhas de quadros de três vídeos (SUS, Desencanto e o Rio), as aberturas
  de todos (primeiros 60 s) e sete trechos nas transcrições (o recibo e a chave, o pedido de inscrição do SUS, o
  número 1 do "ninguém era gordo", a promessa do Avesso e o pagamento dela, o nome "desencanto", a lei do
  vale-transporte).
- Conferido depois, para os destaques, nas transcrições: a cadeia "água custava fogo" e o "preciso ser honesto" do
  Avesso; a pergunta do policial, "não pergunta quem você é", a chave e a pergunta final do Rio; "a primeira parte é
  verdade" e o cartão do SUS; as três frases do Desencanto; e a abertura e a ressalva do "ninguém era gordo".
