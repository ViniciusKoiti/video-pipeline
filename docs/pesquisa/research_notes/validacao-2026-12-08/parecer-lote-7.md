# Parecer do lote 7 (I03, I07, I08, I20), 2026-12-08

Validador de tema (`validador-de-tema`), contexto limpo, pedido da sessão principal em 2026-12-08 com as quatro linhas do
banco, os caminhos das notas e o formato planejado pelo dono (ensaio de 8 a 9 min, voz do Caio, cerca de 12 clipes do
Muse com personagem fixo, banco e gráficos do template). Texto do parecer como chegou, com as tabelas da I07 e a
seção da I08 encurtadas pela sessão principal (vereditos, números e links mantidos).

O validador leu o banco, as notas de 20/11, 22/11 e 27/11, os pareceres dos lotes 1, 3 e 6, `data/benchmarks/termos-muse.md`,
`docs/pesquisa/retencao-vidiq-2026-12-02.md` e as pautas vizinhas. Conferiu os títulos das cinco origens pelo oEmbed do
YouTube e leu os feeds RSS públicos de Filosofatos, A Odisseia Interior e A Psique em 08/12. Nenhum vídeo foi assistido.
Todas as fontes acadêmicas foram lidas só em resumo ou página de busca. Os trechos de Sêneca e Agostinho vieram de
leitura por ferramenta de resumo, então o `pesquisador` precisa conferir a citação literal. Nada aqui escolhe tema: quem
decide é o dono.

**Nichos vizinhos:** a lista segue "a confirmar" e nada mudou desde o lote 1.

**Ordem:** I03 (segue com ressalvas), I20 (segue com ressalvas), I07 (segue com ressalvas, a mais fraca das que seguem),
I08 (não segue como escrita). A ordem entre I03 e I20 é inferência do validador. A I03 tem origem que casa e demanda
medida. A I20 tem a melhor evidência e é a que mais fala com o desânimo, mas a demanda da promessa exata não foi medida.

## Achados que valem para o lote inteiro

1. **Dados do canal (fato, vidIQ de 27/11 em `vidiq-canal-2026-11-27.md`).** Nenhum longo passou de 300 views. A
   mediana do CTR é 1,59%, nos 13 longos com 500 impressões ou mais. Vídeos sugeridos são 93% a 97% das impressões dos
   dois longos mais exibidos, e a busca é 3,1% das views com tempo. Nenhum dos quatro temas foi medido no canal. A
   demanda de fora é interesse associado, não previsão.
2. **Idade das origens do Ludoviajante (fato, `canais.txt` e `rss-datas.txt`).** I07, 13/02/2023; I03, 09/10/2022; I08,
   "há 6 anos". O "vezes a mediana" delas mede o que acumulou, não a procura de hoje.
3. **Origens por oEmbed, 08/12 (fato).**

   | Tema | Origem | Título original | Casa com a pergunta? |
   |---|---|---|---|
   | I03 | Filosofatos `tF77QLsI75o` | "A psicologia de quem se odeia (mas é gentil com os outros)" | Sim, por aproximação |
   | I03 | Ludoviajante `HiU-JYxAmuQ` | "Como ser mais gentil consigo mesmo? [desabafo de alguém com TDAH]" | Não: é how-to. Vira "perto" |
   | I07 | Ludoviajante `czfbY18UPqU` | "Toda escolha é a escolha certa \| A Filosofia de Kierkegaard" | Não (já corrigido no lote 3) |
   | I08 | Ludoviajante `rrXFBSD0nRw` | "Como a vida moderna esgota a sua mente \| Teoria do Superestímulo" | Sim |
   | I20 | NeuroVox `c82Tmq3nSvg` | "A cura da PROCRASTINAÇÃO (que você não quer ouvir)" | Não: promete cura. Vira "perto" |

4. **Formato do dono (Muse, Caio, 8 a 9 min, cerca de 12 clipes, personagem fixo).**
   - Direitos (fato, `termos-muse.md`, leitura de 05/12): os termos não liberam nem proíbem o uso comercial; a
     recodificação no ffmpeg perde o C2PA; a Meta pode remover o conteúdo ou passar a cobrar; quem envia mídia declara
     ter o consentimento das pessoas retratadas (nada de foto real de pessoa como referência). Risco do dono, avisado em
     05/12.
   - Cada clipe entra como `Generated`, `media: clip`, `provider: original`, com `origin`.
   - O teto editorial é de 12 imagens geradas por episódio (CLAUDE.md §6); 12 clipes batem no teto, e o teto não diz se
     vale para clipe. Decisão do dono.
   - Peso do Muse nos primeiros 75 s (inferência): clipes de ~10 s dão ~2 min dos 8 a 9 min; a emenda de 02/12 da ADR 061
     pede que, nos primeiros 75 s, cada plano ilustre a fala, e no vidIQ a parcela de stock genérico nesse trecho
     correlacionou com a perda (rho +0,64, n=7, sinal fraco). A maioria dos clipes tem de cair no começo.
   - Consistência do personagem: o Short do Sono já refez um clipe porque rosto e cabelo mudaram.
   - Voz do Caio: aviso de voz sintética na descrição e no Studio.

## I03. Por que a gente é gentil com todo mundo, menos com a gente?

Veredito: **segue com ressalvas**

| Critério | Leitura | Evidência | Tipo |
|---|---|---|---|
| Público | Direto, entrada acolhedora. Risco de virar "você é seu pior inimigo", que culpa. CVV só se o texto encostar em ódio de si grave. | CLAUDE.md §1; lote 1 | inferência |
| Demanda | Filosofatos, 556 mil, 24:16 (29/07/2026): 4,6× a mediana de 121 mil (20/11) ou 3,7× a de 152 mil (longos, 27/11). O Filosofatos voltou ao tema em 18/11 ("Por que se odiar não conserta nada (e você continua fazendo)"): 168,3 mil em 08/12, ~1,1× a mediana. Ludoviajante (1,5 mi, 2022) é "perto". No canal, nada medido. | `mais-vistos.txt`; feed do Filosofatos de 08/12; `canais.txt` | estimativa |
| Saturação | Fora da lista a evitar. O nicho direto fez o tema duas vezes em 4 meses; em 22/11 o relatório de mercado mandou evitar; o segundo vídeo rendeu perto da mediana. No canal, `inferior-aos-outros` e a I14 tocam "como a gente se julga". Ângulo livre: a distância de si (lote 1). | `mercado-cena-e-conceito-2026-11-22.md` §6; lote 6 | fato; inferência |
| Evidência | Neff 2003 (https://pmc.ncbi.nlm.nih.gov/articles/PMC2790748) e Grossmann e Kross 2014 (https://pubmed.ncbi.nlm.nih.gov/24916084/). Falta fonte para "ser duro consigo mesmo faz crescer". | consulta 20/11 | fato (resumos) |
| Promessa | Resultado: entender a assimetria e um jeito de olhar o problema "de fora". Confiança: Kross e Neff, ditos como estudo de laboratório. | `promessa-e-titulo.md` | inferência |
| Imagem e direitos | Boa para o formato: o mesmo personagem com o amigo e sozinho diante do espelho ou do erro. Sem obra citada. | ADR 007; `termos-muse.md` | inferência |
| Originalidade | Kross (autodistanciamento) e um texto de Sêneca, sem a espinha do Filosofatos. Risco: parecer derivado do vídeo de 24 min. | ficha `tF77QLsI75o.md` | inferência |

Ressalvas: não repetir exemplos, frases nem a ordem do Filosofatos; dizer que o estudo é de laboratório; sem rótulo
"você se odeia"; decidir se vale tratar a I03 três semanas depois do "evitar agora" de 22/11.
Título de prova: "Por que a gente perdoa todo mundo, menos a si mesmo?" [resultado].
Só o dono decide: tom em primeira pessoa ou em hipótese; mais um eixo estoico; seguir a I03 depois da I52.

## I20. Por que a gente adia justo o que importa?

Veredito: **segue com ressalvas** (melhor evidência; demanda da promessa exata não medida)

| Critério | Leitura | Evidência | Tipo |
|---|---|---|---|
| Público | Parcial a direto. Adiar o que importa por dor, e não por preguiça, é acolhedor. Risco de tom de coach. | CLAUDE.md §1; banco | inferência |
| Demanda | NeuroVox, 3,4 mi, 69:44: 4,7× a mediana de 717 mil, promete cura, ~8× o formato: "perto". A busca é how-to ("como parar de procrastinar"). Em 22/11 os mais vistos eram how-to (Eslen, 722 mil; Podcólogas, 298 mil). Ensaios sobre o tema renderam pouco em canais de ensaio (Minutos de Sanidade, 987 views; Espelho da Mente, 1,5 mil). A vizinha "saber e não mudar" rende: Odisseia Interior, Agostinho, 227 mil (9,5×); Filosofatos, "Você mudou. Então por que continua agindo igual?", 187 mil (~1,2×). | `canais.txt`; `busca-recente.txt`; `espelho.tsv`; feed do Filosofatos de 08/12; vidIQ 27/11 | estimativa |
| Saturação | How-to saturado; ensaio acolhedor quase ausente nas buscas lidas (ausência de amostra). A I36 (Agostinho) é irmã: a Odisseia fez Agostinho duas vezes (3 e 8/11). | feed da Odisseia de 08/12 | fato; inferência |
| Evidência | Steel 2007 (https://prism.ucalgary.ca/handle/1880/47914), meta-análise: aversão à tarefa, impulsividade e confiança pesam. Sirois e Pychyl 2013 (https://eprints.whiterose.ac.uk/91793/): procrastinar como reparo de humor. Wohl, Pychyl e Bennett 2010 (https://bps.org.uk/research-digest/cure-procrastination-forgive-yourself): perdoar-se por adiar previu menos adiamento depois, só em quem adiava muito (~119 estudantes, sem sorteio). | consulta 08/12 | fato (resumos) |
| Promessa | Entender por que o que importa dói mais e é adiado, e o que a pesquisa diz sobre sair disso, sem prometer cura. | `promessa-e-titulo.md` | inferência |
| Imagem e direitos | Boa: o personagem diante da tarefa (mesa, celular, mensagem que não se envia); miolo em gráfico do kit. | ADR 007 | inferência |
| Originalidade | O que se adia é o que dói, e a saída que a pesquisa mostra é se perdoar, não a disciplina. Une a I03 e a I20 pelo mecanismo. | CLAUDE.md §5 | inferência |

Ressalvas: pergunta ampla (pedir recorte "justo o que importa"); sem cura nem método; dizer o limite do estudo de Wohl;
pausa curta de aviso se encostar em desânimo grave.
Título de prova: "Por que a gente adia justo o que mais importa? (e não é preguiça)" [confiança].
Só o dono decide: Agostinho ou outro eixo; I03 e I20 num vídeo só ou em dois; a diferença entre "por que" e "como".

## I07. Por que escolher dá tanto medo?

Veredito: **segue com ressalvas** (a mais fraca das que seguem)

| Critério | Leitura | Evidência | Tipo |
|---|---|---|---|
| Público | Paralisia diante da escolha é comum na faixa. Risco: Kierkegaard religioso. | lote 3 | inferência |
| Demanda | Nenhuma origem casa; a "perto" é de 2023 (2,6 mi, 4,5× a mediana). Sem vídeo do tema nos feeds de Filosofatos, Odisseia e A Psique de 08/12 (ausência de amostra). | `canais.txt`; feeds de 08/12 | estimativa |
| Saturação | Perto de `reage-antes-de-escolher` (I25) e de "A pausa". | pauta I25 | fato; inferência |
| Evidência | Fraca para "medo". SEP Kierkegaard (https://plato.stanford.edu/entries/kierkegaard/); Anderson 2003 (https://pubmed.ncbi.nlm.nih.gov/12555797/); Schwartz et al. 2002; Scheibehenne 2010. Nenhuma mede "medo de escolher" na vida. | consulta 08/12 | fato (resumos) |
| Promessa | O medo de escolher tem causa nomeável e não é fraqueza; ponte "produto para vida" dita como leitura. | | inferência |
| Imagem e direitos | Boa (bifurcação, portas). Tradução de Kierkegaard: o SEP não lista tradução em domínio público. | SEP; ADR 007 | inferência |
| Originalidade | Medo como vertigem, com o dado de que opções demais nem sempre pesam. | lote 3 | inferência |

Ressalvas: medir a demanda antes da pauta; mover a origem do Ludoviajante para "perto"; evitar o Kierkegaard religioso;
cuidar da proximidade com a I25.
Título de prova: "Por que escolher dá tanto medo? O que Kierkegaard viu nisso".

## I08. Por que a vida de hoje cansa a mente antes do corpo?

Veredito: **não segue como escrita** (vira "segue com ressalvas" se a pergunta for reescrita). Faltam duas fontes
independentes para a promessa central. Simmel 1903 é ensaio sociológico, não prova; Wiehler et al. 2022 é trabalho
cognitivo, não estímulo, e é contestado. Para "antes do corpo", nenhuma fonte. Stock de cidade e telas traz marca e
rosto. Tradução inglesa de Simmel tem copyright (1971); o alemão é domínio público.
Título de prova (só com a pergunta reescrita): "Por que a cabeça cansa mais do que o corpo? O que um sociólogo de 1903
já via".

## Pensador como eixo

| Tema | Pensador | Fonte | O que foi lido |
|---|---|---|---|
| I03 | Sêneca, *De Ira*, III.36 | https://standardebooks.org/ebooks/seneca/dialogues/aubrey-stewart/text/on-anger ; https://www.gutenberg.org/cache/epub/64576/pg64576-images.html | Resumo localizou o exame noturno de Sextius e Sêneca dizendo a si mesmo "I pardon you this time". Capítulo não lido inteiro: o `pesquisador` confere. |
| I20 | Agostinho, *Confissões*, VIII, ou Sêneca, *De Brevitate Vitae*, IX | https://gutenberg.org/cache/epub/3296/pg3296-images.html ; https://standardebooks.org/ebooks/seneca/dialogues/aubrey-stewart/text/on-the-shortness-of-life | "Give me chastity and continency, only not yet" (VIII.7) por resumo; Sêneca IX, "There is no such obstacle to true living as waiting..." por resumo; tom mais moralizante. A Odisseia usou Agostinho duas vezes. |
| I07 | Kierkegaard, *O conceito de angústia* e *Ou-Ou* | SEP | Só o SEP, por resumo; conferir a frase na tradução antes de aspear. |
| I08 | Georg Simmel, "A metrópole e a vida mental" (1903) | Projekt Gutenberg-DE; Georg-Simmel-Zentrum (HU Berlin); GHDI (tradução com copyright) | Dois trechos da tradução inglesa. |

## Correções sugeridas ao banco (aplicadas em 2026-12-08)

- I03: Ludoviajante `HiU-JYxAmuQ` vira "perto"; segundo vídeo do Filosofatos (18/11, 168,3 mil em 08/12, ~1,1× a mediana).
- I07: `czfbY18UPqU` para "Perto:".
- I08: origem com ~6 anos; sem fonte para a promessa central.
- I20: NeuroVox `c82Tmq3nSvg` vira "perto" (promete cura, 69:44).

## Limites

Views na data de cada nota ou feed, arredondadas pelo YouTube. A busca filtrada por data não rodou: a ausência de vídeo
recente vale só para os três feeds lidos em 08/12. A relação stock × perda nos primeiros 75 s tem n=7. Dados do canal
de 27/11, sem leitura D7 ou D28 nova.
