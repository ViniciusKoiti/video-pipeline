# Nicho "E se…?" histórico (pt-BR)

Data: 2026-11-26. Pedido do dono: análise mais funda do formato, porque haveria um roteirista só para ele.
Substitui a leitura rasa de `docs/pesquisa/formato-e-se-historico-2026-11-25.md` (4 vídeos).

**Resposta em uma frase:** os "E se" que mais funcionam são **explicados, não narrados como fato**. O narrador
declara a mudança, testa se ela é plausível e sustenta cada consequência com um caso real comparável. Os vídeos
de pouca view fazem o contrário: crônica com datas inventadas e imagem gerada fotorrealista. Esse molde cabe na
pipeline (a analogia é fato com fonte, a especulação é leitura pela ADR 019).

## Adendo: como o nicho faz os vídeos

### Método

- **Coleta:** 21 buscas públicas no YouTube (`coleta.py busca`, 2026-11-25), com 239 vídeos. Ficaram 101 com
  título "E se / como seria / história alternativa", 3 min ou mais e tema histórico
  (`research_notes/Nicho E se historico/achados-e-se.csv`).
- **Amostra:** os 15 de mais views, um por canal, mais 6 de poucas views para contraste (`amostra.py --incluir`).
  21 vídeos baixados e medidos; um (`R_Qth1uNy10`, mapa com música) não tem fala e saiu das contas. **n = 20.**
- **Medidas** (`medir.py`, `analisar.py`): ritmo, cortes, pessoa gramatical e curva por décimo.
- **Leitura cega:** 5 subagentes, 4 vídeos cada, sem as views. Cada vídeo ganhou uma ficha
  (`formato/<id>.md`, com a seção 8 "Camada E se"), as batidas padrão (`formato/batidas/`) e as batidas próprias do
  formato (`formato/batidas-ese/`, definidas em `formato/batidas-ese.md`, porque as batidas padrão foram feitas
  para o ensaio e não marcam divergência, analogia nem bifurcação).
- **Concordância:** um segundo agente remarcou 2 vídeos. Batidas padrão: 74,2% e 88,2% do tempo com o mesmo tipo.
  Batidas E se: 78,0% e 81,1%. Ficou no limite dos 80%; as dúvidas foram `CONSEQUENCIA` × `CRONICA` e
  `ANALOGIA` × `JUSTIFICA`.
- **Contas:** `analise/ese.csv` (camada E se, `formato/contar_ese.py`), `formato/batidas/narrativa.md`,
  `analise/molde-H.json`, `analise/molde-TOPO.json`, `analise/moldes-lado-a-lado.md`.

### Limite que pesa em tudo

O terço de cima é quase todo canal grande e generalista (Canal Nostalgia, DGP Mundo, Tinocando, Nerdologia).
Parte da diferença é **tamanho do canal**, não forma: o ρ de quase todas as medidas com views por inscrito fica
perto de zero. Com n = 20, nada aqui é `padrao` pela regra da skill (n ≥ 20 com |ρ| ≥ 0,4 só em palavras/min e
"eu"). O que segue é **indício forte**, sustentado pela leitura das fichas, não lei.

### O que separa o terço de cima do de baixo (camada E se, 6 × 6 vídeos)

| Medida | Cima | Baixo | Leitura |
| :--- | ---: | ---: | :--- |
| Tempo em consequência **especulada** ("provavelmente", "seria") | 30,6% | 5,0% | o topo argumenta |
| Tempo em **crônica** (alternativa narrada como fato, com data) | 0,0% | 38,8% | a base inventa história |
| Vídeos com **analogia** (caso real de outro lugar sustenta a consequência) | 6 de 6 | 1 de 6 | o traço mais nítido |
| Vídeos com **bifurcação** (dois caminhos, o narrador escolhe) | 4 de 6 | 1 de 6 | |
| Tempo em **justificativa** (por que a mudança é plausível) | 5,6% | 2,0% | |
| Vídeos com ressalva | 6 de 6 | 5 de 6 | quase todos admitem incerteza |
| Vídeos com custo (quem perde na linha alternativa) | 6 de 6 | 6 de 6 | é piso (14 de 20 no total), não diferença |
| Divergência entra em (% do vídeo, mediana) | 21% | 14% | o topo gasta mais tempo no real antes |
| Tempo em "você" | 1,5% | 3,4% | segunda pessoa não é alavanca aqui |

Estilo (rótulo das batidas) por ordem de views: os 4 primeiros são `explicado`; nenhum `cronica` passa de
161 mil views; 3 dos 6 de baixo são `cronica` ou crônica com trecho no condicional.

### Medidas gerais (pandas, n = 20)

| Medida | Terço de cima | Terço de baixo | ρ com log(views) |
| :--- | ---: | ---: | ---: |
| Palavras por minuto | 157 | 135,5 | **0,60** |
| "Eu" do narrador por mil palavras | 4,4 | 0,2 | **0,53** |
| "Você" por mil palavras | 4,3 | 2,2 | 0,41 |
| Cortes por minuto | 6,1 | 2,3 | 0,22 (−0,38 por inscrito) |
| Duração | 16,3 min | 14,7 min | ≈ 0 |
| Fonte citada na fala por mil palavras | 0,4 | 0,5 | ≈ 0 |

O "eu" que conta é o de opinião e de método ("eu acho difícil", "vou mudar só uma coisa"), não a confissão:
confissão aparece em 3 de 20 vídeos. Ninguém cita fonte na fala (piso do nicho; o nosso rodapé já faz isso).

### Molde do nicho (mediana e q1–q3, amostra inteira; `moldes-lado-a-lado.md`)

- Título: pergunta em 20 de 21 vídeos (o outro é "História Alternativa do Brasil"), 52 caracteres (45–64),
  9 palavras; o título é dito na fala em 100% dos vídeos, aos 19 s (1–44).
- Duração 14,8 min (11,3–21,4); o topo reproduzível fica em 11,5 min.
- Abertura (até o primeiro bloco) 68 s (36–94); no topo reproduzível, 34 s.
- 7 blocos (5–7); primeiro ano dito aos 65 s.
- Chamada em 16 de 20; fecho que volta à abertura em 11 de 20 (indício, diverge entre os moldes).
- Na curva, "você" só aparece no primeiro e no último décimo: o meio é a linha do tempo.

### Leitura das fichas: as jogadas que se repetem no topo

1. **Regras do jogo ditas antes de começar.** Sala de Guerra expõe as regras (mudança pequena, sem inflar forças);
   Video Mapas promete "dentro do realismo"; tem caroço criou uma plaquinha "E SE?" que o mascote levanta quando é
   chute e diz "não é chute" quando é fato; Um Mundo Paralelo abre com aviso de método. É o mesmo que separar fato
   de especulação, e é o que a nossa regra 2.2 já exige.
2. **Uma divergência pequena e datada.** "Hitler não manda parar os blindados em Dunquerque" (Professor HOC),
   "julho de 1940, Mediterrâneo em vez da Inglaterra" (Sala de Guerra), "Napoleão para em Smolensk". Quanto menor a
   mudança, mais o vídeo pode gastar em consequência. O tipo "cenário ideal" (tudo dá certo para o Brasil) funciona
   em canal de mapa, mas não argumenta.
3. **O teste de plausibilidade antes da cascata.** DGP Mundo passa 11 min mostrando se a volta da monarquia é
   possível (plebiscito de 1993) antes de especular; Tinocando parte de cada tentativa real que falhou (França
   Antártica, Nova Holanda).
4. **Cada consequência presa a um caso real.** Quebec, Haiti, Suriname e Austrália (Tinocando); o custo de trocar a
   bandeira da Nova Zelândia e o RG de quem assiste (DGP); Vichy e o plano americano de ocupar Natal em 1941 (tem
   caroço). É aqui que o vídeo deixa de ser fanfic.
5. **A bifurcação honesta.** Tinocando abre três caminhos para a Inglaterra e escolhe um "por exercício"; Canal
   Nostalgia tem duas; Hoje na Segunda Guerra fecha cada consequência com o limite dela.
6. **Duas escalas.** Professor HOC primeiro segue o dominó militar e depois "tira o zoom" (ONU, ciência,
   economia), fechando no presente real (Ucrânia, China).
7. **Índice pago.** tem caroço abre com uma cena de 1962 alternativo e cada detalhe dela (Zepelim, Sul, sirene,
   samba) vira um capítulo que paga a cena com o fato real. Cabeção da História usa uma moeda que volta três vezes.

O que a base faz e o topo não: crônica de séculos narrada como fato ("O ano é 1955…"), imagem gerada
fotorrealista repetida com legenda queimada (5 dos 6 de baixo), personagem fictício em segunda pessoa que
envelhece, voz sintética de roteiro traduzido. Um caso de crônica funcionou (Um Mundo Paralelo, Roma, 161 mil),
mas o mesmo canal teve 717 views com o mesmo molde (Napoleão).

### Imagem: o que é reproduzível

Pela folha de quadros (`formato/reproduzivel/leitura-todas.tsv`; `mapa` contado como gráfico próprio):
- **topo reproduzível** (sem apresentador, ≥ 100 mil views): Nerdologia (colagem animada sobre quadro-negro),
  Histórias Alternativas e Video Mapas (mapa animado), Um Mundo Paralelo (imagem gerada), Hoje na Segunda Guerra e
  Crônicas da Frente de Guerra (foto de arquivo e mapa);
- fora: TV MAPER (mapa de jogo de estratégia, gameplay), os de apresentador real (Nostalgia, Tinocando, Sala de
  Guerra, Professor HOC);
- a pipeline já cobre: foto e pintura de arquivo (Commons, DP), texto gráfico, personagens do kit (o mascote do
  Plano Piloto e da tem caroço é o mesmo papel). **Falta o mapa histórico animado**, a base de 3 dos 20 vídeos e
  secundária em mais 4.

## O que o roteirista dedicado precisa (recomendação)

Molde proposto (~11–15 min), tirado das jogadas 1–7 e dos números acima:

| Casa | Tempo | Conteúdo | Sustentado por |
| :--- | :--- | :--- | :--- |
| Abertura | 0–35 s | título dito como pergunta até ~20 s; cena ou fato real curto; promessa ("vou mudar uma coisa só e seguir até hoje") | molde: título dito 100%, abertura 34 s no topo reproduzível |
| Regras | 35–60 s | o que é real e o que é chute, e o sinal que separa os dois na tela | Sala de Guerra, Video Mapas, tem caroço, Um Mundo Paralelo |
| Real | até ~20% | a história como foi, só o que a divergência precisa, com fonte | divergência aos 21% no topo |
| Divergência | ~20% | uma mudança pequena e datada | Professor HOC, Sala de Guerra |
| Plausibilidade | 1–2 min | por que ela poderia ter acontecido (tentativa real que falhou, decisão por pouco) | DGP, Tinocando; justificativa 5,6% × 2,0% |
| Cascata | o miolo | 4 a 6 passos "causa → caso real comparável → o mais provável", ditos como leitura do narrador | analogia em 6 de 6 × 1 de 6; consequência 30,6% × 5,0% |
| Bifurcação | no meio | dois caminhos e a escolha com motivo | 4 de 6 × 1 de 6 |
| Custo | junto da cascata | quem perde na linha alternativa | 14 de 20 têm (6 de 6 nos dois terços) |
| Presente | último décimo | o país hoje, concreto, e a volta ao real | Professor HOC, Video Mapas |
| Fecho | 30 s | a pergunta da bifurcação para os comentários, a chamada do estágio | ADR 026; chamada em 16 de 20 |

Regras para a skill do roteirista:
- **Nunca crônica.** Toda linha alternativa vai no condicional ou como leitura ("o mais provável é", "na minha
  leitura"). Data inventada não vai para a tela como se fosse fato.
- **A analogia é fato com ficha.** O caso comparável (Quebec, Suriname) entra no `facts.json` e em `claims` como
  qualquer fato. Isso põe a parte mais forte do formato dentro da regra 2.2, e é o que o nicho não faz.
- **"Eu" de método e opinião**, não de confissão; "você" só na abertura e no fecho.
- **Ritmo:** ~150–157 palavras por minuto (ρ 0,60 com views; mediana do nicho 152).
- **Uma divergência por vídeo.** "Cenário ideal" e lista de cenários ficam para canais com apresentador ou mapa
  de jogo.

O que falta decidir ou construir:
1. **Mapa histórico animado no kit** (regiões que mudam de cor, ano no canto, cor ou borda de "e se"). Precisa
   conferir no MCP `motion-kit`, que não conectou nesta sessão.
2. **Como o schema marca a especulação.** Hoje a ADR 019 cobre opinião; "consequência provável" é outro tipo de
   fala. Proposta: um campo por cena (por exemplo `mode: real | especulacao`) que o `vp check` usa para exigir
   `claims` só no real e marcador de especulação no resto, e que o render usa para o sinal visual. É contrato novo,
   pede ADR.
3. **O canal.** Este relatório é de forma; a demanda por canal (mediana de views em 14–180 dias) não foi medida.

## Lacunas

- n = 20, terço de 6: a diferença pode ser tamanho do canal (ver "Limite").
- Concordância no limite de 80%; `CONSEQUENCIA` × `CRONICA` é a fronteira mais disputada.
- A busca favorece o que já deu certo; canais derrubados ou parados não aparecem.
- Cortes por minuto não contam transições suaves (zoom, fusão): vídeos de imagem gerada aparecem com 0 corte.
- Nenhum vídeo da amostra tem trilha medida; som ficou fora.
- Um vídeo (Plano Piloto) quase não é "E se" (hipótese só a 90%); entrou pela busca.

## Adendo: demanda por canal (2026-11-26)

**Resposta:** "E se" funciona como **tipo de episódio**, mas não sustenta um **canal dedicado**. Os canais só
de história alternativa param pequenos ou param de vez, e o maior deles está parado há ~8 meses. Já o "E se"
dentro de um canal de história ou de explicação puxa mais que a média desse canal.

### Método

`coleta.py canal` em 17 canais dedicados (grupo A, achados na busca de 2026-11-25) e 8 canais de história geral
que já fizeram "E se" (grupo B). As views são as da página pública em 2026-11-26. Os dados estão em
`research_notes/Nicho E se historico/demanda.csv` e as contas foram refeitas com `medianas.py`. A recoleta de
3 canais, um de cada grupo e mais um, deu medianas iguais: TVMAPER 6.900, brandonnn 2.300 e Plano Piloto 365.000.
O @BrasilAlternativoBR deu 404.

### Grupos (vídeos de 14 a 180 dias)

| Grupo | Canais ativos no período | Mediana das medianas | p25 | p90 |
|---|---:|---:|---:|---:|
| A: dedicados ao "E se" | 9 de 17 | 1.850 | 520 | 8.920 |
| B: história geral | 5 de 8 | 283.000 | 25.000 | 442.700 |

### Canais dedicados, um a um

| Canal | Inscritos | Último vídeo (aprox.) | Mediana 14–180 d | Mediana do que foi coletado |
|---|---:|---|---:|---:|
| Histórias Alternativas | 38,1 mil | há ~8 meses | sem vídeo no período | 28.000 |
| Video Mapas | 24 mil | há ~4 meses | 17.000 (3 vídeos) | 31.000 |
| TVMAPER | 18,3 mil | há ~10 dias | 6.900 | 4.300 |
| Countryballs Explicam | 15,5 mil | há ~1 ano | sem vídeo no período | 39.000 |
| Imperio MagmaBR | 9,3 mil | há ~1 ano | sem vídeo no período | 6.600 |
| brandonnn | 2,4 mil | há ~8 dias | 2.300 | 2.150 |
| Divergência | 905 | há ~5 dias | 2.100 | 2.200 |
| Um Mundo Paralelo | 1,9 mil | há ~1 dia | 1.850 | 990 |
| Outros 9 | menos de 2 mil | | de 79 a 703, ou parados | |

- **8 dos 17 dedicados não publicaram nos últimos 180 dias.** Os que estão ativos e têm menos de 2,5 mil inscritos
  ficam em centenas a ~2 mil views por vídeo, mesmo publicando com frequência (brandonnn: 29 vídeos no período).
- **Ninguém do grupo A passou de 40 mil inscritos.** O Denzetsu, no nicho de anime, chegou a 32 mil em 10 meses.

### "E se" contra o resto do mesmo canal (inferência pelo título; o "E se" foi contado só no início do título)

| Canal | Mediana dos "E se" | Mediana do canal |
|---|---:|---:|
| Imperio MagmaBR | 30.500 (4 vídeos) | 6.600 |
| Mundo Histórico | 23.000 (2) | 6.300 |
| TVMAPER | 12.000 (7) | 4.300 |
| Professor HOC | 473.000 (1) | 260.500 |
| Tem Caroço | 44.000 (1) | 371 |

Nos canais que misturam formatos, o "E se" fica de 1,8 a 5 vezes acima da mediana do próprio canal. Nos que só fazem
"E se", não há com o que comparar, e a mediana é baixa.

### O que isso muda na recomendação

- **Inferência:** a busca que alimentou a análise de formato (adendo anterior) olhou o topo,
  e o topo é quase todo de canais grandes de história fazendo um "E se" de vez em quando. O tema rende como pico
  num canal que já tem público, não como identidade de um canal do zero.
- **Recomendação:** não abrir canal novo só de "E se" nem contratar roteirista dedicado agora. Testar de 3 a 4
  episódios no molde do relatório como série dentro de um canal que já existe. O Cena e Economia serve se o recorte
  for econômico ("E se o Brasil tivesse…" com consequência em dinheiro e poder). A régua de comparação é a mediana
  do próprio canal: o achado acima é que o "E se" deveria passar dela.

### Limites

- Views não são receita; busca personalizada pela região do IP; idade aproximada ("há 1 ano").
- Viés de sobrevivência: canal apagado não aparece, então o retrato dos dedicados é, se muito, otimista.
- O "E se" foi identificado pelo título, e o coletor só pega até 4 páginas por canal. Vídeo "E se" antigo pode
  ter ficado de fora (DGP Mundo, Nerdologia).
- Os números do grupo B medem o tamanho desses canais, não o formato.
