# Parecer do lote 1 do Cena e Economia (E01, E02, E03, E10, E12)

Agente `validador-de-tema` (sonnet, sem a conversa), 2026-11-20. Recebeu as 5 linhas do banco, o caminho do banco
e o das notas desta coleta, e o aviso de que o canal é o Cena e Economia, com as regras descritas no topo do
banco. O texto do agente está inteiro a partir de "Texto do agente". Mudou só a forma: o título dele virou linha
em negrito, os outros títulos desceram um nível, os caminhos absolutos viraram relativos à raiz do repositório e
os parágrafos foram quebrados em linhas. Nada aqui aprova tema: quem decide é o dono.

## Depois do parecer (sessão principal, 2026-11-20)

1. **Origens corrigidas no banco**, como o agente pediu: na E02, as quatro viraram "perto"; na E03, só o Assaí
   conta; na E10, só o Sobreviva ao Brasil conta; na E12, o vídeo do Primo Pobre virou "perto". Na E01 o agente
   contou o vídeo do Economia Oculta com ressalva e, na E03, pôs o mesmo tipo de vídeo ("quanto ganha o dono")
   como "perto". O banco ficou com "perto" nas duas linhas.
2. **Três buscas que faltavam**, acrescentadas ao `busca.csv`:
   - "como o posto de gasolina ganha dinheiro": os vídeos grandes prometem quanto ganha o dono (366 mil, 199 mil,
     36 mil). Com a promessa "como o posto ganha dinheiro", dois vídeos recentes de canais pequenos têm 1,6 mil e
     681 views, e os dois repetem a fórmula de título do Lucro Disfarçado.
   - "amortizar financiamento imobiliário": 12 de 19 vídeos passam de 100 mil, de canais e anos diferentes
     (658 mil, 638 mil, 552 mil, 379 mil, 279 mil). A demanda da E12 não repousa num vídeo só. Daí saiu a E26.
   - "como a administradora de consórcio ganha dinheiro": nenhum dos 18 vídeos promete "quem lucra". São de
     "vale a pena?", de como ganhar dinheiro com consórcio e de carreira de vendedor.
3. **Idade dos vídeos maiores**, lida na página de cada um: Primo Pobre, financiamento, 24/11/2020; Jovens de
   Negócios, história do real, 25/05/2021, e gasolina, 21/10/2021; Nerds de Negócios, carro elétrico, 12/04/2026;
   Economia Oculta, posto, 04/06/2026, e McDonald's, 10/06/2026; Investidor Sardinha, consórcio, 19/08/2026.
4. **E25** entrou no banco pela sugestão do agente para o lugar da E10 (o preço do tomate, elo por elo).

## Texto do agente

**Parecer do lote 1: Cena e Economia (E01, E02, E03, E10, E12), 2026-11-20**

Base: banco `docs/pesquisa/banco-de-ideias-cena-e-economia.md`, notas da coleta em
`docs/pesquisa/research_notes/banco-de-ideias-economia-2026-11-20/` (LEIA.md, mais-vistos.txt, busca.csv), pautas
`data/episodes/academia-dinheiro-pt/pauta.md` e `data/episodes/banco-digital-dinheiro-pt/pauta.md`. Não usei
vidIQ nem escrevi arquivos. Os títulos originais das origens foram conferidos no oEmbed do YouTube em 2026-11-20.
Todos coincidem com o `busca.csv` e o `mais-vistos.txt`. As vezes-a-mediana e as durações do banco batem com as
notas.

Duas leituras valem para todos os temas:
- **Dados do canal:** nenhum episódio do Cena e Economia tem `metrics.json` (banco, "Dados próprios"; não há
  arquivo em `data/episodes/*/metrics.json` para o canal). A demanda no canal é, portanto, **sem dado**. As
  hipóteses H-CAP e H-ANIM das duas pautas ainda não têm leitura.
- **Público:** vale o do canal. As duas pautas dizem "a definir pelo dono"; a hipótese de trabalho é o adulto que
  vive a situação. Marco como **inferência**.

### Nichos vizinhos propostos (a lista do banco está "a confirmar")

Em nenhum nicho há dado demográfico. "Público parecido" é inferência pelo tipo de pergunta e pela duração do que
se vê.

| Nicho | Canal grande de exemplo | O que valida (estimativa, 2026-11-20) | Veredito |
|---|---|---|---|
| "Quanto ganha o dono de X" / modelo de negócio (palpite do banco) | [Lucro Disfarçado](https://www.youtube.com/@LucroDisfarçado) (22,9 mil inscritos, mediana 43 mil), [Economia Oculta](https://www.youtube.com/@EconomiaOculta-b4k) (13,9 mil, mediana 5,9 mil) | Em 25 vídeos "Quanto ganha…" do Economia Oculta (contagem minha sobre o `mais-vistos.txt`), 6 passaram de 10× a mediana e 12 ficaram abaixo de 2×. O formato não é garantia, e o que pega é negócio que todo mundo conhece (posto 62×, McDonald's 54×, supermercado 18,6×). O Lucro Disfarçado tem 32 vídeos no total e a mediana dele é puxada por poucos acertos (carro usado, 2,2 mi). | **Confirmado**, como nicho direto. A leitura é de amostra pequena. |
| Economia explicada para o público geral (palpite) | [Jovens de Negócios](https://www.youtube.com/@jovensdenegocios) (2,62 mi, mediana 194 mil) | "Por que tudo está tão caro?", 4,2 mi, 21,6×, 16:54, mas **com 5 anos**. As leituras de vídeos novos do tema são bem menores (ver E10). Vídeos de 17 a 27 min. | **Confirmado com ressalva**: o formato é bom, mas o topo do ranking é antigo e a faixa de política fica de fora. |
| Educação financeira popular (palpite) | [Primo Pobre](https://www.youtube.com/@PrimoPobre) (4,33 mi, mediana 93 mil) | Aulas e dicas de 8 a 36 min. Vários vídeos passam de 1 mi com "Aula sobre…". O tom é de conselho e de promessa de resultado, que o canal evita (explicar a conta, sem recomendar). | **Confirmado só como fonte de tema e de demanda**, não de tom. |
| **Novo:** curiosidade e ciência do cotidiano ("como funciona", "por que é caro") | [Manual do Mundo](https://www.youtube.com/@manualdomundo) (~21 mi, estimativa de rastreadores, SpeakRJ/Social Blade), [Ciência Todo Dia](https://www.youtube.com/@CienciaTodoDia) (~7 a 7,9 mi, vidIQ, estimativa) | "Como é feito um cartão de crédito", 1,9 mi, 9:29; "Por que a gasolina é TÃO CARA no Brasil?", 556 mil, 14:26, há 2 anos. Respondem a pergunta cotidiana em 6 a 15 min, a faixa do formato do canal. | **Proposto.** É o vizinho que mais se parece com a duração e o tom do canal. |
| Notícia e opinião de economia e política (Investidor Sardinha 2,03 mi, Nerds de Negócios 4,37 mi, Samuel Baum, Sobreviva ao Brasil) | os quatro estão no banco | Os mais vistos são de eleição, governo, Bolsa e escala 6×1, em 15 a 40 min, com opinião. | **Descartado** como modelo: fica fora do objetivo `explicar` e cai em contexto político. Serve só como medida de demanda de tema. |
| Renda extra / "como ganhar dinheiro" (Nerds de Negócios, Primo Pobre 63 min) | idem | Alta demanda, mas é promessa de resultado e lista de ideias, fora do `explicar`. | **Descartado.** |

Só o dono decide quais nichos entram.

---

#### E01. De onde vem o lucro de um posto de gasolina?

Veredito: **segue com ressalvas**

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | O banco marca "amplo". Quem abastece é a maior parte, mas não todos; a pergunta é de quem vive o posto como cliente. Cabe na hipótese do canal. | Pautas das duas capivaras. | inferência |
| Demanda | Uma origem direta: [Economia Oculta, "Quanto Ganha o Dono de um Posto de Gasolina?"](https://www.youtube.com/watch?v=B6CV07jrc1Q), 366 mil, 62,0× a mediana de 5,9 mil, 11:35 (a duração cabe no formato). O título promete a renda do dono, **não** a origem do lucro: é a mesma matéria com promessa vizinha, e conta com essa ressalva. Perto: [Ciência Todo Dia](https://www.youtube.com/watch?v=uEv4cblBaC0), 556 mil, 14:26, há 2 anos, e [Jovens de Negócios](https://www.youtube.com/watch?v=4O1foY1e_Yk), 1,0 mi, 5,2×, 17:10, ambos sobre o preço da gasolina. A coleta **não rodou busca** sobre posto: a demanda repousa num só vídeo. No canal de origem, 6 de 25 "Quanto ganha…" passaram de 10×. | `mais-vistos.txt`; `busca.csv` linhas 98 e 149; oEmbed 2026-11-20 | estimativa |
| Saturação | Não está na lista a evitar do CLAUDE.md §1. O nicho direto já fez o tema (Economia Oculta). O Lucro Disfarçado, que publica quase todo dia, não fez posto até a coleta. Preço da gasolina é muito coberto (Ciência Todo Dia, Jovens de Negócios). O que o canal acrescenta é a conta "o que fica com o posto" por litro, com a capivara. | `mais-vistos.txt`; pauta da academia, "Alternativas" | fato / inferência |
| Evidência | **Parcial.** Há fonte oficial para a parte do preço: a [Síntese Semanal da ANP](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/arq-sintese-semanal/2026/sintese-precos-12.pdf) (a edição 12/2026 abre o preço da gasolina C em parcelas, com "margens estimadas de distribuição + revenda") e a [Nota Técnica SDC 66/2024](https://www.gov.br/anp/pt-br/centrais-de-conteudo/notas-e-estudos-tecnicos/notas-tecnicas/arquivos/2024/nota-tecnica-sdc-66-2024.pdf) sobre a margem **bruta** de revenda. As duas são da ANP, então contam como uma fonte. Margem bruta não é lucro do posto. A fatia da loja de conveniência e a margem líquida só apareceram em imprensa e material antigo: [anuário do Sindicom 2012](https://www.brasilpostos.com.br/wp-content/uploads/2013/11/sindicom_anuario_2012_final.pdf) (conveniência com R$ 4 bi e ~7 mil lojas, dado de 2012) e [texto de divulgação](https://clickpetroleoegas.com.br/quanto-ganha-um-dono-de-posto-de-gasolina-negocio-que-parece-uma-maquina-de-dinheiro-pode-faturar-r-15-milhao-por-mes-e-ainda-lucrar-so-r-40-mil-enquanto-o-verdadeiro-ganho-ctl01/) sem metodologia. A segunda fonte independente para "de onde vem o lucro" **não foi achada**. | consulta 2026-11-20 | fato (ANP existe) / lacuna |
| Promessa | Dá para responder às quatro perguntas **se** a segunda fonte aparecer. Sem ela, a pauta cai para o neutro "De onde vem o preço da gasolina que o posto cobra?". O critério de parada precisa de (a) composição do preço por litro, (b) a fatia que fica com o revenda e (c) a receita não combustível de um posto, com trecho literal. | — | inferência |
| Imagem e direitos | 100% animação com peças do kit (decisão de 2026-11-15). O kit **não tem** bomba, posto, loja de conveniência nem caminhão-tanque (catálogo na pauta do banco digital: porta, janela, banco, árvore, planta, mesa, chão, recepção). É pedido novo ao kit, uns 3 ou 4 cenários. Sem logo nem bandeira de rede, ativo `Original`. Não cita obra. | pauta do banco digital, "Produção" | inferência |
| Originalidade | Há ângulo próprio: a conta por litro com a capivara na tela e o que sobra ao posto. Cuidado com repetir a estrutura da academia (YPP: conteúdo repetitivo); o fio condutor e o elenco devem mudar. Risco: empresa ativa citada pelo nome (Petrobras, bandeiras) exige ficha; combustível e preço têm contexto político (decisão do dono). | pautas | inferência |

Ressalvas: a demanda vem de um vídeo só e de um canal pequeno; a segunda fonte do lucro precisa aparecer antes do
roteiro (candidatos a conferir, sem tê-los lido: formulários de referência de distribuidoras com ações na B3,
Sindicom e Fecombustíveis atuais). O número do banco não tem erro.
Título de prova: **De onde vem o dinheiro do posto de gasolina?** (43). Só com ficha de conveniência: "O posto
ganha com a gasolina ou com a loja ao lado?" (50).
Só o dono decide: aceitar o risco do tema com preço de combustível (contexto político); empresa nomeada ou posto
genérico; pedir ao kit as peças de posto.

---

#### E12. Por que adiantar parcelas encurta tanto um financiamento de casa?

Veredito: **segue com ressalvas**

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | O banco marca "parcial": quem financia ou quer financiar. Não é "de onde vem o dinheiro de algo do dia a dia", o formato das duas pautas: é matemática de uma dívida. | pautas | inferência |
| Demanda | Uma só origem: [Primo Pobre, "Como Quitar um Financiamento de 30 anos em 3 Anos, Mesmo Sendo Pobre!"](https://www.youtube.com/watch?v=2kfNsNFOK6U), 11,0 mi, 118,3× a mediana de 93 mil, 7:59. O título promete **um resultado** ("30 em 3 anos"); a pergunta do banco pede o mecanismo e "sem prometer resultado". Pela regra da skill, é origem **vizinha**, não igual. É o maior número de toda a coleta e um único ponto. A idade do vídeo **não foi medida** (não está no `busca.csv`), então os 118× podem ser acúmulo de anos. A duração cabe no formato (8 min). | `mais-vistos.txt`; oEmbed 2026-11-20 | estimativa |
| Saturação | Fora da lista a evitar. O dono do tema é um canal de 4,33 mi de inscritos. O que o canal acrescentaria é a conta animada e a explicação de por que as primeiras parcelas são sobretudo juros, em vez da dica. | `mais-vistos.txt` | inferência |
| Evidência | **Existem 2 fontes reais e independentes para o direito.** [Resolução CMN 2.878/2001](https://www.bcb.gov.br/pre/normativos/res/2001/pdf/res_2878_v4_l.pdf) (liquidação antecipada, total ou parcial, com redução proporcional de juros) e [Resolução CMN 3.516/2007](https://www.bcb.gov.br/pre/normativos/res/2007/pdf/res_3516_v2_l.pdf) (sem tarifa de liquidação antecipada para pessoa física). A segunda perspectiva é do consumidor: [Idec](https://idec.org.br/em-acao/artigo/vantagens-em-quitar-antecipadamente-um-emprestimo), mais o CDC, art. 52 §2º (li só fontes secundárias; falta o texto do Planalto). Não confirmei se as resoluções continuam em vigor nem a regra específica do financiamento habitacional (SFH, SAC e Price, e se o banco abate "de trás para frente"). A conta de tela entra pela ADR 020, com os insumos ditos na narração. | consulta 2026-11-20 | fato (as resoluções existem) / lacuna (regra habitacional) |
| Promessa | Dá para responder. Título de prova abaixo. O "tanto" da pergunta é a promessa: ele só vale se a conta mostrar a diferença com taxa e sistema de amortização declarados como exemplo. Prometer "3 anos" repete a promessa de resultado do Primo Pobre. | — | inferência |
| Imagem e direitos | O mais barato do lote: mesa da economista, quadro, gráfico e linha do tempo, que o kit já tem (peças de número, comparação e gráfico). Cenário de casa é só um fundo. Sem terceiros. | pauta do banco digital, "Números na tela" | inferência |
| Originalidade | Há ângulo próprio na conta de "para onde vai o dinheiro de cada parcela". Os insumos do Banco Central (juros por modalidade) podem aproveitar o trabalho do banco digital. Risco: soa a conselho financeiro. O CLAUDE.md pede explicar o mecanismo, não recomendar. | pauta do banco digital | inferência |

Ressalvas: mudar o ângulo da promessa de "dica" para "para onde vai o dinheiro de cada parcela"; fixar taxa,
prazo e sistema como exemplo declarado, nunca como regra do banco; achar a regra do financiamento habitacional;
medir a idade do vídeo do Primo Pobre. Para o gate 1 sem conselho, o vídeo também precisa mostrar o custo de
**não** adiantar (e que o dinheiro adiantado não rende em outra coisa), sem recomendar.
Título de prova: **Para onde vai o dinheiro das primeiras parcelas da casa?** (53). Só com ficha de que o início
é majoritariamente juros no sistema usado no exemplo.
Só o dono decide: se o canal faz um episódio de mecanismo financeiro fora do "de onde vem o dinheiro de X";
produto financeiro e tom (conselho × explicação).

---

#### E02. Quem lucra com o consórcio, e o que sobra para quem entra?

Veredito: **segue com ressalvas**

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | O banco marca "parcial". Quem pensa em comprar carro, casa ou moto a prazo. Inferência, sem dado do canal. | pautas | inferência |
| Demanda | **Nenhuma das 4 origens promete "quem lucra".** Os títulos originais: [Investidor Sardinha](https://www.youtube.com/watch?v=2x56TTArFHk) "Consórcio para enriquecer: O golpe que mais cresce no Brasil?" (denúncia, 22:47); [Primo Pobre](https://www.youtube.com/watch?v=d0QTlWcRGoI) "Aula sobre CONSÓRCIO" (36:24); [Primo Rico](https://www.youtube.com/watch?v=Zx70hRZ4I3c) e [Gêmeos Investem](https://www.youtube.com/watch?v=IJJpgsd7KEc) "VALE A PENA FAZER CONSÓRCIO EM 2026?" (17 e 17 min). Pela regra da skill, as quatro são "perto" e saem da conta. Nota: os dois "2026" são de vídeos de "há 2 e 3 anos": o título foi atualizado, então as views são de anos. O tema tem demanda real: a busca "como funciona o consórcio" trouxe 17 vídeos; o recente "VALE A PENA… (análise completa)", de [Gêmeos Investem](https://www.youtube.com/watch?v=Oi-JxoC06g0), tem 413 mil em 1 mês. As multiplicações do banco batem (8,4× e 20,4×). O formato rende em 17 a 36 min, contra 8 a 12 do canal. | `busca.csv` linhas 103 a 118; oEmbed 2026-11-20 | estimativa |
| Saturação | Fora da lista. Muito coberto por canais de milhões. O que o canal acrescentaria é a conta de quem recebe o quê (taxa de administração, fundo de reserva, lance, contemplação) em 8 a 12 min, com a capivara. Não é o nicho direto. | `busca.csv` | inferência |
| Evidência | **Existem fontes oficiais.** [Lei 11.795/2008](https://planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11795.htm) (a taxa de administração remunera a administradora; o contrato informa taxa e fundo de reserva) e a [Resolução BCB 285/2023](https://www.normasbrasil.com.br/norma/resolucao-285-2023_441693.html) (cópia secundária; o BCB supervisiona, e a cobrança antecipada da taxa é regulada). A Súmula 538 do STJ (taxa livre, sem teto de 10%) apareceu só em resumo. **Lacuna:** a receita total de uma administradora (rendimento do fundo, comissão de seguro) não apareceu. Falta uma fonte independente do setor para "quem lucra". | consulta 2026-11-20 | fato / lacuna |
| Promessa | Dá para as quatro perguntas, mas "o que sobra para quem entra" é decisão do consumidor e raia no conselho. A ADR do banco ("explicar a conta, sem recomendar") ajuda. | — | inferência |
| Imagem e direitos | Sem objeto concreto: o consórcio é uma abstração (fundo comum, grupo, assembleia). Dá para animar com peças de número, comparação e pessoas no traço, mas pede cenário e metáfora de grupo ao kit (custo médio). Sem terceiros. | pauta do banco digital | inferência |
| Originalidade | O ângulo "conta de quem recebe o quê" é próprio, mas o tom de denúncia do Investidor Sardinha tem de ficar fora. Risco: empresa e produto financeiro citados exigem ficha; "golpe" não se afirma. | pautas | inferência |

Ressalvas: corrigir as origens no banco (todas "perto"); achar uma fonte setorial independente sobre receita de
administradora; segurar o escopo para caber em 8 a 12 min; texto sem "enriquecer" nem recomendação.
Título de prova: **De onde vem o dinheiro de quem administra o seu consórcio?** (56).
Só o dono decide: tema de produto financeiro e o tom (explicação × denúncia); aceitar abstração sem objeto
físico.

---

#### E03. De onde vem o dinheiro do supermercado?

Veredito: **segue com ressalvas**, o menos recomendável deste grupo para o formato do canal

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | Amplo pelo uso, mas a pergunta é a mais batida do nicho. | — | inferência |
| Demanda | Origem direta: só [Lucro Disfarçado, "Como o Assaí Ganha Dinheiro Lucrando Só R$1 a Cada R$100"](https://www.youtube.com/watch?v=WCBJXngS0aE), 43 mil, **1,0× a mediana** (nada acima do normal), 20:36, sobre uma rede específica. [Economia Oculta](https://www.youtube.com/watch?v=Z6aG4Ca0sxY) (110 mil, 18,6×, 11:11) promete a renda do dono, e o [Cortes do Zaken](https://www.youtube.com/watch?v=7zdr7P0gUfY) (22 mil) promete "como o mercado ganha dinheiro **de você sem perceber**" e é corte de outro canal. Ambos são "perto". Na busca "como os supermercados ganham dinheiro" (16 vídeos), só 3 passam de 20 mil; vários vídeos recentes, de canais pequenos com a mesma pergunta, têm de 4 a 500 views. | `busca.csv` linhas 62 a 77; `mais-vistos.txt` | estimativa |
| Saturação | Fora da lista a evitar. **Saturado**: clones do formato do Lucro Disfarçado com a mesma pergunta, nas últimas semanas, com views quase nulas (ex.: ["…(Com o Dinheiro dos Outros)"](https://www.youtube.com/watch?v=0EV6MKzmbTc), 4 views, há 3 dias; "(Não é com a Comida)", 10 views). O ângulo do "dinheiro dos outros" (prazo de pagamento a fornecedor) já foi usado por clones. O que o canal acrescentaria é a conta animada, que não é diferencial forte. | `busca.csv` linhas 65 e 71 | fato / inferência |
| Evidência | As fontes existem, mas são todas de empresa: o [Ranking ABRAS](https://static.abras.com.br/pdf/pesquisas-sazonais/pesquisa-de-redes-2025.pdf) mede **faturamento, não lucro**. Margem só em resultado de rede com ações (a imprensa citou margem bruta de 23,2% e EBITDA ajustado de 8,0% do Grupo Mateus; não li o documento). Dá para ter 2 fontes independentes (dois formulários de rede diferentes), mas é conferência nova do `pesquisador`. | consulta 2026-11-20 | fato (ranking) / lacuna |
| Promessa | Dá, mas a promessa "de onde vem o dinheiro" já foi entregue por vários vídeos. | — | inferência |
| Imagem e direitos | O mais caro de animar do lote entre os de negócio físico: corredor, caixa, depósito e caminhão. Todos são peças novas do kit. Nome de rede pede ficha e dispensa logo. | pauta do banco digital | inferência |
| Originalidade | Sem ângulo próprio visível. Pode ser achado no prazo de pagamento × recebimento (float), que aparece nos balanços, mas o nicho já o tocou. | `busca.csv` | inferência |

Ressalvas: preferir E01, que cobre o mesmo formato sem o saturamento. Se o dono quiser supermercado, escolher um
recorte que os clones não usam.
Título de prova: **De onde vem o dinheiro do supermercado?** (39).
Só o dono decide: aceitar um tema saturado por ser conhecido de todos.

---

#### E10. De onde vem a alta de preços que a gente sente no mercado?

Veredito: **não segue** como está escrita

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | Amplo, mas o tema é macro e não o formato do canal (a capivara investiga o dinheiro de um lugar). | pautas | inferência |
| Demanda | Das 6 origens, **só 1 promete o mesmo**: [Sobreviva ao Brasil, "Por que tá tudo tão caro no mercado?"](https://www.youtube.com/watch?v=WHn_J9Jo_6U), 68 mil, ~1,9× a mediana de 36 mil, 23:35, há 2 meses. As demais prometem "tudo" ([Jovens de Negócios](https://www.youtube.com/watch?v=1ulzj3dJ4EA), 4,2 mi, 21,6×, **há 5 anos**; [Samuel Baum](https://www.youtube.com/watch?v=MDGaZ3nkIjw), 250 mil, 1,7×), "gasolina à comida" ([BBC](https://www.youtube.com/watch?v=R39K5Ddv06Q), 1,1 mi, 4:54, há 5 anos) ou "alimentos" (Nerds de Negócios, Elementar). O maior número é de 2021. Na busca, vídeos novos com o mesmo título de canais pequenos têm de 1 a 521 views. | `busca.csv` linhas 14 a 28 | estimativa |
| Saturação | Fora da lista a evitar. **Muito saturado**: pelo menos 15 vídeos na primeira página da busca "por que tudo está tão caro", vários de 2026 com poucas views. Os que passam de 100 mil são de canais de milhões. | `busca.csv` | fato |
| Evidência | Há fonte oficial abundante: o [caderno do IPCA de outubro/2026 do IBGE](https://ftp.ibge.gov.br/Precos_Indices_de_Precos_ao_Consumidor/INPC/Fasciculo_Indicadores_IBGE/ipca-inpc_202610caderno.pdf) (publicado em 12/11/2026). Os números que li na imprensa (alimentação e bebidas 1,04% no mês, tomate 19,57%) **não conferi** no documento e um texto da [CNA](https://cnabrasil.org.br/publicacoes/alimentacao-no-domicilio-recua-0-16-em-outubro) traz outros valores. **O problema não é falta de fonte, é a promessa**: "de onde vem a alta" tem várias causas (câmbio, clima, juros, transporte), nenhuma fonte responde sozinha. | consulta 2026-11-20 | fato / inferência |
| Promessa | **Não passa.** Não dá para propor um título que o vídeo entregue em 8 a 12 min sem virar aula de inflação. O que se promete ("de onde vem") tem resposta múltipla; o que se entrega seria um resumo de vídeos que já existem. | — | inferência |
| Imagem e direitos | Sem objeto único: pede muitos cenários (campo, indústria, transporte, mercado). O mais caro do lote. Sem terceiros. | pauta do banco digital | inferência |
| Originalidade | Sem ângulo próprio. Tema de notícia, com contexto político (eleição recente) e número que envelhece em semanas, o que conflita com vídeo evergreen. | `mais-vistos.txt` (títulos de política) | inferência |

Ressalvas: como está escrita, a ideia fere o critério de promessa (inferência minha; os critérios de "não segue"
da skill falam de fonte e de ADR 007, e aqui a falha é de promessa). Uma ideia estreita ("do preço de um quilo de
tomate, quanto fica com cada elo?") seria outra linha do banco.
Título de prova: **não achei título que o vídeo entregue.** O mais perto, "Por que o preço da comida sobe?", só
repete as origens.
Só o dono decide: se quer macroeconomia no canal.

---

### Achados e correções para o banco

- **E01:** origem promete "quanto ganha o dono" (renda), não "de onde vem o lucro". Anotar na situação.
- **E02:** as 4 origens prometem "vale a pena", "aula" ou "golpe", nenhuma "quem lucra". Passam todas a "perto".
  Os "2026" nos títulos de Primo Rico e Gêmeos são de vídeos de 2 e 3 anos.
- **E03:** Economia Oculta e Cortes do Zaken passam a "perto"; só o Assaí (1,0×) conta.
- **E10:** só o Sobreviva ao Brasil promete "no mercado"; as outras 5 origens viram "perto". Cortar "o maior
  vídeo tem 5 anos" para "os dois maiores (4,2 mi e 1,1 mi) têm 5 anos".
- **E12:** origem promete um resultado ("30 em 3 anos"), não o mecanismo. Falta a idade do vídeo.
- **Coleta:** a pesquisa não rodou busca para posto de gasolina, consórcio específico de "quem lucra" nem
  financiamento. Sugiro rodar três consultas antes da pauta.

### Ordem sugerida

E01 (mesmo formato do canal e dono já ofereceu como alternativa; falta a segunda fonte de lucro), E12 (mais
barato e com fonte oficial; muda o formato), E02, E03, E10. Recomendo E01 ou E12; escolha é do dono.
