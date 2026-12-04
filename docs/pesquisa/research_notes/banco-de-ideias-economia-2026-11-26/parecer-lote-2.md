# Parecer do lote 2: série "E se…?" no Cena e Economia (E27 a E31)

Agente `validador-de-tema`, consulta de 2026-11-26. As origens foram conferidas no oEmbed e as fontes, na busca
pública. O agente leu só os trechos das fontes, não os documentos. Abaixo, o texto do agente, resumido nos pontos
que não mudam o veredito.

## Vale para os cinco temas

- **Régua:** nenhum episódio do Cena e Economia tem `metrics.json`, então não há mediana do canal para servir de
  régua do "E se". O dono fixa uma régua em número antes do episódio 1.
- **Demanda do formato:** os canais pequenos que fazem "E se o Brasil…" ficam entre dezenas e 1,5 mil views. Os
  "E se o Brasil" grandes são do tipo "cenário ideal" ("super potência", "história perfeita"). Isso reforça o
  adendo de demanda: o "E se" funciona como episódio, não como canal.
- **Pré-requisito:** o schema não marca especulação. Sem a ADR do `mode: real | especulacao`, o `vp check` pede
  `claims` também nas cenas que são só leitura.
- **Imagem:** o kit não tem mapa histórico. Quadro, número e gráfico ele já tem; trem, caminhão, porto e poço
  são peças novas.

## Vereditos

| Tema | Veredito | Divergência datada | Caso comparável | Título de prova |
|---|---|---|---|---|
| E29 dólar | segue com ressalvas (o mais promissor) | janeiro de 1999 (dolarizar em vez de flutuar o câmbio) ou julho de 1994 | Equador (2000), El Salvador (2001), Panamá (1904); estudo de 2025: a inflação caiu, mas sem diferença significativa frente a quem tem moeda própria | E se o Brasil tivesse trocado o real pelo dólar em 1999? |
| E27 trens | segue com ressalvas | frouxa: a escolha levou décadas; marco candidato é o Plano de Metas (1956), ainda sem ficha | países de ferrovia forte; o comparativo por país não tem fonte primária | E se o Brasil tivesse apostado nos trilhos em 1956? |
| E28 Plano Real | segue com ressalvas | a URV e o lançamento (1994), ou a âncora cambial em 1995–1999; precisa de ficha | dentro do próprio Brasil: Cruzado (1986), Bresser, Verão, Collor (1990) | E se o Plano Real tivesse falhado como o Cruzado? |
| E31 crescimento | segue com ressalvas só se for reescrito | não tem: "não parar de crescer" é um resultado; candidatos são 1979 e 1982 | nenhum caso achado (a Coreia do Sul não tem fonte) | provisório: E se o Brasil tivesse ajustado a economia em 1979? |
| E30 pré-sal 1950 | não segue | anacronismo: o Tupi é de 2006, em águas ultraprofundas | Noruega × doença holandesa, mas a premissa não se sustenta | nenhum |

### Demanda, por tema (estimativa, `busca.csv` e `mais-vistos.txt`)

- **E29:**
  - Brasil Hipotético: 141 mil em 7 dias (o "11,8×" é de um canal de 4 vídeos e não serve de régua).
  - Fatos Desconhecidos: 139,6 mil (1,0×, 4 anos).
  - Rob Correa (1,07 mi de inscritos) publicou um vídeo sobre o tema há 20 h. O tema está em alta e com concorrente
    forte agora.
- **E27:** a única origem igual (Prof. Cronos, 166 views) é ruído. A demanda vem das origens "perto", que prometem
  o porquê real: Ciência Todo Dia, 1,29 mi (1,8×); Tinocando, 853 mil (1,6×). Os dois duram 17–18 min.
- **E28:** Política e Afins, 10,4 mil (1,3×); a parte real é grande (Jovens de Negócios, 3,3 mi). É vizinho direto
  do `cem-reais-dinheiro-pt`, com risco de conteúdo repetitivo se sair em sequência.
- **E31:** a origem vira "perto" (o título promete 1960–2025; o canal faz gráficos de inscritos).
- **E30:** só vídeos curtos e minúsculos; o do Ucronix vira "perto".

### Fontes apontadas pelo agente (existem; o fichamento é do pesquisador)

- **E29:**
  - [UNL 2025](https://run.unl.pt/bitstream/10362/185381/1/2024_25_Fall_58222_MarcoMerimeche.pdf);
  - [Fraga, F&D/FMI](https://www.imf.org/external/pubs/ft/fandd/2000/03/fraga.htm);
  - [monografia da USP sobre o debate de 1999](https://bdta.abcd.usp.br/directbitstream/7eda47be-4ee9-493e-ad6c-3a535dc2edfc/Lucas_Peira_Monografia.pdf);
  - [IPEA, regimes cambiais](https://repositorio.ipea.gov.br/bitstream/11058/14363/1/Regimes_cambiais_e_monet%c3%a1rios.pdf).
  - Lacunas: quem propôs a dolarização em 1999; uma ficha de escala (o Brasil não é o Equador).
- **E27:**
  - [ANTF via governo, recorde de 2024](https://agenciagov.ebc.com.br/noticias/202503/transporte-de-carga-geral-por-estradas-de-ferro-no-brasil-bate-recorde-em-2024);
  - [dissertação da UFMG, era rodoviária](https://repositorio.ufmg.br/bitstream/1843/FACE-A7QHQX/1/disserta__o_lopes__miguel___estado__transportes_e_desenvolvimento_regional____a_era_rodovi_ria_em_minas_gerais__1940_1980.pdf).
  - A participação da ferrovia na carga muda de 15% a 21,5% conforme a fonte.
  - Falta fonte primária da comparação entre países e da erradicação de ramais da RFFSA.
- **E28:**
  - o `sources.json` do `cem-reais-dinheiro-pt` (BCB, IBGE, DIEESE);
  - [Senado, confisco de 1990](https://www2.senado.leg.br/jspui/bitstream/id/388393/1/noticia.htm).
  - Os números de 1990 (82,39% em março; 1.621% no ano) só entram com ficha.
- **E31:**
  - [Nota Informativa do Ministério da Economia, 2019](https://www.gov.br/economia/pt-br/centrais-de-conteudo/publicacoes/notas-informativas/2019/2019-02-28_ni-comparacao-do-pib-decadas-1980-x-2010.pdf);
  - [IPEA, retrospecto](https://repositorio.ipea.gov.br/bitstream/11058/12474/1/capitulo_2_breve_retrospecto_da_evolucao_recente_da_economia_brasileira.pdf).
- **E30:**
  - [InfoMoney](https://www.infomoney.com.br/mercados/o-anuncio-do-potencial-do-pre-sal-que-mudou-a-historia-da-petrobras-e-levou-as-acoes-as-alturas/) e [Fapesp](https://agencia.fapesp.br/index.php/prospeccao-e-producao/9017), sobre o Tupi de 2006.
  - Saída possível, sem demanda medida: o poço de Lobato (1939).

## Recomendação do agente

1. **E29 (dólar)**, primeiro. Tem a demanda mais quente, o caso comparado mais forte e o menor custo no kit. A
   janela fecha em semanas.
2. **E27 (trens)**, segundo. Fica entre os dois temas de moeda. Depende de fixar o marco de 1956 e de o kit ganhar
   mapa, trem e caminhão.
3. **E28 (Plano Real)**, terceiro, depois do `cem-reais-dinheiro-pt` sair, com a ponte pelo Cruzado e pelo Collor.
4. **E31**, opcional, só com o ponto de 1979 ou 1982 e um caso comparável fichado.

A E30 fica fora.

Só o dono decide:
- o contexto político (dolarização é bandeira de campanha em outro país; FHC, Lula e Collor);
- a data da E29 (1999 ou 1994);
- a régua do canal;
- o pedido de peças ao kit.
