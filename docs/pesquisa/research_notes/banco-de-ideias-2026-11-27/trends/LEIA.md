# Google Trends dos temas do Cena e Conceito (2026-11-27)

Pedido do dono: medir no Google Trends os temas que saíram da coleta de hoje ([LEIA](../LEIA.md)) e do parecer do
lote 4 ([parecer](../parecer-lote-4.md)). O Trends acrescenta o que a busca do YouTube e a caixa de sugestões não
dão: se o interesse sobe ou cai, se tem época do ano e quanto um termo pesa perto do outro.

## Coleta

- **Onde:** no Chromium do próprio dono (perfil `chrome-imagens`), aberto pela sessão a pedido dele em 27/11,
  depois de ele reconectar o snap. Sem login o Google não serviu (histórico no fim).
- **Quanto:** 12 consultas, uma a cada 20 s, entre 20h17 e 20h26 UTC. Todas com resposta 200. O navegador foi
  fechado no fim.
- **O quê:** Brasil; pesquisa no YouTube nos últimos 5 anos, salvo a C7 (12 meses) e a C8 (Web).
- **Arquivos:** `csv/` (12 séries no tempo e 120 listas de consultas relacionadas) e `resumo-bruto.txt` (a saída
  inteira do leitor). O bruto e as capturas de tela ficaram em
  `data/cache/banco-de-ideias/bruto-2026-11-27-trends/`, fora do Git.
- **Scripts:** `trends_playwright.py` e `trends_ler.py` em `data/cache/banco-de-ideias/scripts-2026-11-27/`.

**Como ler:** o índice vai de 0 a 100 e é relativo dentro de cada consulta; não é número de buscas. Por isso
"idade média" entra como âncora em quase todas: "vezes a âncora" é a média do termo dividida pela média de "idade
média" na mesma consulta. As médias por ano são calculadas aqui sobre os CSVs. "Fato" é o que está nos arquivos;
"inferência" é raciocínio sobre eles.

| Consulta | Termos |
|---|---|
| C1 | idade média, roma antiga, brasil colonial, ditadura militar, anos 90 |
| C2 | idade média, como era a vida, como era ser, como era viver, e se você |
| C3 | idade média, peste negra, castelo medieval, vida na idade média, inverno na idade média |
| C4 | idade média, geração z, vida adulta, não tenho amigos, crise dos 30 |
| C5 | idade média, anos 80, anos 90, anos 2000, nostalgia |
| C6 | idade média, jung, estoicismo, nietzsche, montaigne |
| C7 (12 meses) | idade média, geração z, anos 2000, como era a vida, e se você |
| C8 (Web) | os mesmos da C1 |
| C9 | idade média, roma antiga, egito antigo, brasil colonial, ditadura militar |
| C10 | idade média, carl jung, estoicismo, schopenhauer, dostoiévski |
| C11 | como era a vida na idade média, higiene, comida, dormir e inverno na idade média |
| C12 | não tenho amigos, me sinto sozinho, não tenho vontade de nada, me sinto vazio, crise dos 30 |

As consultas C9 a C12 corrigem as primeiras: na C1 e na C5, "anos 90" e "anos 80" são busca de música e
esmagaram a escala dos outros termos; na C6, "jung" sozinho pega nomes de artistas coreanos.

## Resultados (fatos)

### 1. Qual passado é mais buscado no YouTube (C9)

| Termo | Média em 5 anos | 2022 → 2026 | Vezes a âncora | O que a busca é |
|---|---:|---|---:|---|
| ditadura militar | 12,3 | 10,5 → 17,4 | 2,49 | pico de 100 na semana de 4 a 10/10/2026; nas quatro últimas semanas, 29, 30, 25 e 31 |
| egito antigo | 10,8 | 9,2 → 12,7 | 2,18 | "egito antigo documentario" é a principal relacionada |
| roma antiga | 6,2 | 4,7 → 6,9 | 1,26 | escola ("resumo roma antiga", "roma antiga 6 ano") |
| brasil colonial | 5,2 | 3,9 → 6,1 | 1,06 | escola e ENEM; em ascensão, "escravidão no brasil colonial" |
| idade média | 5,0 | 3,5 → 5,4 | 1,00 | escola ("alta idade média", "baixa idade média", "feudalismo") |

Todos os cinco seguem o calendário escolar. Na C3, onde "idade média" tem escala melhor, a média por mês é 15 em
janeiro, 25 em julho e 21 em dezembro, contra 26 em fevereiro e 30 a 35 nos outros meses.

### 2. A Idade Média por dentro (C3, C11, C2)

- **"idade média" deu um degrau em 2023 e parou:** 20,2 em 2022; 30,1 em 2023; 31,6; 33,8; 31,8 em 2026.
- "peste negra" pesa quase o mesmo (0,93 vez). "castelo medieval" pesa 0,40 vez e subiu de 4,0 para 17,7, mas a
  principal relacionada é "como fazer um castelo medieval": é busca de construção, não de história.
- **As frases do nosso formato quase não aparecem na busca.** "vida na idade média" tem média de 0,1 e "inverno na
  idade média", zero.
- Comparadas só entre si (C11):
  - "como era a vida na idade média" ficou em zero por anos e apareceu nas três últimas semanas: 11, 26 e 36. O
    ponto mais alto da série é a semana desta coleta.
  - "higiene na idade média" e "dormir na idade média" têm picos isolados (100 em 30/06 a 06/07/2024; 88 em 01 a
    07/06/2025) e zero no resto.
  - "comida na idade média" e "inverno na idade média": zero.
- Consultas relacionadas a "idade média": em ascensão, **"como era a higiene na idade média" (+450%)**; o resto é
  um filme ("loucuras na idade média") e termos de escola.
- Consultas relacionadas a "como era a vida": "como era a vida na idade media" (100, +250%), "como era a vida dos
  escravos" (53, +110%) e "como era a vida dos indios antes da chegada dos portugueses" (aumento repentino).

### 3. As frases do formato (C2, C7)

- **"e se você" está no ponto mais alto dos 5 anos:** média de 60,1 em 2022 e 77,7 em 2026; nas três últimas
  semanas, 92, 100 e 99. O termo é largo: a principal relacionada nos 12 meses é "e se fosse você".
- "como era a vida" sobe devagar (1,1 em 2022; 1,9 em 2026) e pesa 0,59 vez a âncora.
- "como era ser" está contaminado por letra de música ("volta a ser como era antes"). "como era viver" fica perto
  de zero.

### 4. Pensadores (C10, C6)

Média por ano, na escala da C10 ("idade média" = 6,3 em 2022 e 9,9 em 2026):

| Termo | 2022 | 2023 | 2024 | 2025 | 2026 | Leitura |
|---|---:|---:|---:|---:|---:|---|
| estoicismo | 14,3 | 51,2 | 59,3 | 66,6 | 56,2 | o maior; passou do pico |
| carl jung | 0,5 | 2,2 | 4,8 | 26,3 | 17,9 | explodiu em 2025; caiu 32% em 2026 |
| schopenhauer | 2,6 | 3,6 | 4,5 | 6,8 | 5,5 | pequeno; passou do pico |
| dostoiévski | 0,1 | 0,2 | 0,7 | 2,7 | 2,9 | pequeno e ainda subindo |

Na escala da C6: "nietzsche" vai de 13,5 a 20,9, subindo sem salto; "montaigne" fica entre 0,2 e 1,0, 0,07 vez a
âncora.

- A principal relacionada de "dostoiévski", e a que mais sobe, é **"o idiota dostoiévski" (+1.400%)**.
- Em "carl jung" sobem termos em inglês e espanhol ("individuation", "shadow work", "la sombra"); em português, as
  principais são "carl jung sombra" e "carl jung arquetipos".

### 5. Geração e sentimentos (C4, C7, C12)

- **"geração z" não cresce** (34,2 em 2022; 32,8 em 2026) e é busca de meme. Nos 12 meses aparece "geração z no
  mercado de trabalho" (36) entre as relacionadas.
- "vida adulta" triplicou (2,5 → 7,8), puxada por uma música e por "tdah na vida adulta" (+1.400%).
- **"não tenho amigos" cai devagar** (12,4 em 2022; 8,0 em 2026, na escala da C12) e é mais alta no fim do ano:
  12 em novembro, 13 em dezembro e 12 em janeiro, contra 7 a 10 nos outros meses. "porque não tenho amigos" sobe
  90%.
- "me sinto sozinho" pesa quase o dobro de "não tenho amigos" (19,2 contra 10,0) e é mais alta em junho e julho.
- "me sinto vazio" saltou em 2026 (1,2 → 21,4) por um pico de 100 na semana de 14 a 20/06/2026. Não achei a causa.
- "não tenho vontade de nada" e "crise dos 30" ficam perto de zero.

### 6. Décadas (C5) e Web (C8)

- "anos 80" e "anos 90" são busca de música ("musicas anos 90", "flashback"). "anos 2000" sobe (9,0 → 13,8),
  também por música; entre as relacionadas em ascensão está "desenho anos 2000" (+130%). "nostalgia" é o nome de
  um canal. O Trends não mede "como era a vida nos anos 90".
- Na Web, "idade média" cai (20,0 no primeiro terço; 11,6 nas 12 últimas semanas) e mistura a média aritmética de
  idades (problemas de matemática) com perguntas de escola. "ditadura militar" sobe em setembro, outubro e
  novembro de todo ano e teve o pico na semana da eleição de 2022.

## O que isso muda nos temas (inferência)

1. **Os nossos vídeos de Idade Média não vivem de busca.** As frases específicas (inverno, dormir, comida) não
   têm busca medível; quem leva gente a esses vídeos é a recomendação. Isso bate com o vidIQ (busca é 3% das
   views com tempo dos longos). O título não precisa perseguir a frase exata do recorte.
2. **A frase que vale pôr no título é "como era a vida na Idade Média".** É a relacionada número um de "como era
   a vida", sobe 250% e apareceu na busca nas três últimas semanas. Um título como "Como era a vida na Idade
   Média numa noite de inverno" carrega a frase buscada e o recorte.
3. **Higiene é o recorte medieval com busca que sobe** ("como era a higiene na idade média", +450%). Entrou no
   banco como I42.
4. **Dezembro e janeiro são os meses fracos de "idade média"** (a busca cai para dois terços em dezembro e para a
   metade em janeiro: é férias). Pesa pouco para um canal que vive de recomendação, mas não ajuda.
5. **Egito e Roma têm mais busca que a Idade Média** (2,2 e 1,3 vezes) e o formato "como era ser rico" já casou
   com busca uma vez. Entraram no banco como I43 e I44.
6. **Jung e estoicismo passaram do pico** (−32% e −16% em 2026). Reforça deixar o segundo Jung (I25) para depois.
7. **Montaigne não tem busca.** Os dois vídeos dele dependem só do sentimento no título e na miniatura.
8. **"O idiota" é a busca que sobe em Dostoiévski.** O vídeo "Ser bom custa caro?" já tem a tag; vale pôr "O
   idiota" na descrição e, se o dono quiser, no título.
9. **"Não tenho amigos" tem época:** novembro a janeiro. O `sozinho-faz-bem` (I13) rende mais se sair em
   dezembro. "Se sentir sozinho" é a frase maior.
10. **"Geração Z" não sobe na busca.** Os vídeos grandes do tema vêm da recomendação e do noticiário. Combina com
    o "não segue" da I37.
11. **"E se você…" está no pico agora.** Onda no ponto mais alto costuma estar perto de virar; a I35 segue como a
    mais fraca.
12. **A ditadura teve o pico na eleição** (semana de 4 a 10/10/2026) e ainda está em cerca de três vezes o nível
    de antes. A I38 perde força a cada semana.
13. **O Trends não confirma nem derruba a I34 e a I39:** a busca por décadas é de música. A evidência delas
    continua sendo a dos vídeos (`busca.txt`).

## Limites

- O índice é relativo: mostra proporção e tendência, não volume.
- Termo com pouca busca vira zero. Zero aqui quer dizer "abaixo do limiar do Trends", não "ninguém busca".
- Comparar consultas diferentes pela âncora é aproximado; a escala muda quando um termo grande entra.
- Termo amplo mistura assuntos: "anos 90" (música), "castelo medieval" (construção), "idade média" na Web (média
  aritmética), "e se você" (pega "e se fosse você"). As relacionadas de cada termo estão em `csv/`.
- Pico isolado de uma semana costuma ser um vídeo ou uma notícia, não procura estável.

## Histórico do acesso (2026-11-27)

- Sem login, com o Chromium do Playwright e sem disfarce: o link direto da consulta devolveu HTTP 429; entrando
  antes pela página inicial (que respondeu 200 e deu o cookie), a consulta ficou carregando até o tempo esgotar.
  É o mesmo bloqueio de 26/11.
- O Chromium do dono não abriu na primeira tentativa: o snap saía com "not connected to the gnome-46-2404 content
  interface" desde o reinício do WSL às 14h05. O dono reconectou
  (`snap connect chromium:gnome-46-2404 gnome-46-2404:gnome-46-2404`, como root) e pediu para tentar de novo.
