# Coleta do banco de ideias, 2026-11-27

Pedido do dono: que temas seguir nos próximos vídeos, com o YouTube lido pelo Playwright, logo depois da leitura
do próprio canal no vidIQ ([vidiq-canal-2026-11-27.md](vidiq-canal-2026-11-27.md)). Passo 1 da skill
`vp-validacao-de-tema`.

## Como foi lido

- **Ferramenta:** Playwright 1.65.1 (o Python do projeto) abrindo um Chromium sem interface, em português e
  Brasil, sem login. O Playwright pedia o Chromium 1254, que não está instalado; usei o 1243 do cache
  (`YT_CHROMIUM`), sem baixar nada.
- **Aba Vídeos de 31 canais:** até 3 páginas de "Mais recentes" (90 vídeos) e a primeira página de "Em alta".
- **44 buscas**, duas páginas cada (1.758 resultados), com o filtro de data do YouTube (enviados neste mês ou
  neste ano), na ordem de relevância.
- **127 sementes** na caixa de busca: o que o YouTube completa.
- Foram três passadas: a principal, uma para testar as ideias que apareceram (consultas c01 a c17) e uma depois
  do parecer, para o que ele pediu que fosse conferido (d01 a d03 e cinco canais).
- Pausa de 2 a 3,5 s entre pedidos. Nenhuma resposta 429.
- **Título original** de 28 vídeos de 19 canais conferido pelo oEmbed, porque a interface em português traduz
  títulos (um 29º vídeo não respondeu).

Scripts da sessão em `data/cache/banco-de-ideias/scripts-2026-11-27/` e bruto em
`data/cache/banco-de-ideias/bruto-2026-11-27/`, `bruto-2026-11-27-b/` e `bruto-2026-11-27-c/`, todos fora do Git.

## O que tem aqui

- **`canais.txt`:** por canal, "Em alta" e os longos dos últimos 62 dias, cada vídeo com as vezes que passou da
  mediana do canal.
- **`busca.txt`** e **`busca.csv`:** por consulta, quantos resultados em cada faixa de views e os 12 mais vistos;
  no fim, os canais que mais aparecem.
- **`sugestoes.txt`:** uma linha por semente.
- **`vidiq-canal-2026-11-27.md`:** impressões, CTR, retenção, testes A/B e vizinhos do próprio canal.
- **`parecer-lote-4.md`:** o parecer do `validador-de-tema`.
- **`outliers-2026-11-27.md`:** os vídeos que fugiram do normal, nos canais lidos e em duas buscas do vidIQ, com a
  leitura por tema.
- **`trends/`:** o Google Trends de 12 consultas ([LEIA](trends/LEIA.md)).

**A mediana desta coleta** é a dos longos (5 min ou mais) com 14 dias ou mais entre os lidos em "Mais recentes".
Nas coletas de 20/11 e 22/11 era a do canal inteiro, pelo `yt-dlp`. Os dois métodos deram o mesmo no
Ludoviajante (574 mil) e perto disso no Filosofatos (152 mil aqui, 151 mil nos últimos 6 meses em 22/11).

## Canais lidos

| Canal | ID | Inscritos | Vídeos | Mediana (longos contados) | Lidos |
|---|---|---|---|---|---|
| A Odisseia Interior | `UC_OeX47D8gD8Ma82gd-lpXA` | 231 mil | 329 | 24.000 (n=85) | 90 |
| A Psique | `UCD9y0Ek291a7GXC8YmJa1pQ` | 417 mil | 134 | 28.000 (n=85) | 90 |
| Atila Iamarino | `UCSTlOTcyUmzvhQi6F8lFi5w` | 1,74 mi | 490 | 170.000 (n=87) | 90 |
| Ampulheta | `UCuxZX3lVzWZPOAbLi5N8ufQ` | 37,2 mil | 78 | 412.000 (n=7) | 11 |
| Avesso | `UC2Ed8YFfFjJ8O693J4kfBZw` | 1,59 mil | 17 | 2.400 (n=12) | 17 |
| Before 2000s (canal em inglês) | `UCtvi1WblOFbniFE9OCgN_GA` | 10,4 mil | 156 | 2.100 (n=80) | 90 |
| Canal Top10 | `UC9A70zHWT__VE5oWmTg2-xA` | 10 mi | 687 | 127.000 (n=52) | 90 |
| Coelho negro | `UCPGAbgM-il6BuBzx_Ud9CFw` | 2,42 mil | 9 | 37.000 (n=8) | 9 |
| Coisas que o Tempo Guardou | `UCQC75nldC0TD_yttsCiNikw` | 442 | 10 | 2.700 (n=4) | 10 |
| Crônicas de Ferro | `UCKx1OcYY6zFNl8v05ujzjsA` | 32,5 mil | 9 | 52.000 (n=9) | 9 |
| Durma no Passado | `UClaS3ZlziA22_bwGiMHrBxA` | 20,4 mil | 6 | 332.000 (n=2) | 6 |
| E Se Fosse Você? | `UCfPTsEI-IQCKER5BnRjcOkQ` | 2,97 mil | 16 | 2.400 (n=6) | 16 |
| ElHistorian | `UCKg3Gl33YTC5m8PvRVLDqmg` | 2,94 mil | 22 | 16.000 (n=7) | 22 |
| Era Esquecida do Brasil | `UCIOawG5h_mpoOGYf8q3HnUg` | 7,31 mil | 57 | 650 (n=55) | 57 |
| ESCURIDÃO MEDIEVAL | `UCdZXDlfwZP1NBk8URS7a2JQ` | 6,62 mil | 58 | 992 (n=57) | 58 |
| Espelho da Mente | `UCZcVv4p2qgyvXCLh7HbY2Xg` | 293 mil | 331 | 31.000 (n=80) | 90 |
| Filosofatos | `UCJTwI-poPqq46asRTpdbXWQ` | 484 mil | 268 | 152.000 (n=77) | 90 |
| Godelino | `UC2anG0FQjQyhif82El_sS9g` | 1,74 mil | 21 | 36.000 (n=4) | 10 |
| Histórias Atemporais | `UC8Q97bRXTh0y-h4TDBDctrA` | 267 | 16 | 4.800 (n=6) | 11 |
| Histórias da Antiguidade | `UCYQHlva_Jq_zmSVfcvZiU3Q` | 84 | 16 | 155 (n=10) | 13 |
| Imagina Só | `UCHXFqJ7MiB6gRQUU0p-JpRQ` | 22,4 mil | 38 | 41.000 (n=17) | 22 |
| Ludoviajante | `UCFzODWkN1gXm4ryOgLK8Deg` | 1,75 mi | 92 | 574.000 (n=82) | 90 |
| Medievalismo | `UCqlKk8y_7EtIzHBAqyWbifg` | 148 | 43 | 277 (n=41) | 43 |
| Memória Desbloqueada | `UC5YQ52VqREna8ivc8acsKeQ` | 24,2 mil | 23 | 81.000 (n=19) | 23 |
| Memória do Brasil | `UC7-UbWbTBHSnUmC2F2srsvg` | 15,5 mil | 52 | 11.000 (n=37) | 44 |
| MenteWise | `UC_AEwZmYRW2KaBH1S_hs5IQ` | 1,61 mil | 11 | 3.900 (n=6) | 11 |
| Minutos de Sanidade | `UCSgjZJ7tDvZ_0d56-Vsaf0g` | 155 mil | 407 | 4.200 (n=83) | 90 |
| Nathan M.B.C | `UCMZGiqyW-3MjHhXfrwD-kQQ` | 533 mil | 474 | 114.000 (n=83) | 90 |
| Noites do Passado | `UCO1t37yNPhRmmDa66lVXnGw` | 1,24 mil | 26 | 12.000 (n=25) | 26 |
| Reconstrução Histórica | `UCUVUfcIsKhA5DwE1DWFop-Q` | 71,2 mil | 284 | 8.100 (n=77) | 90 |
| Xadrez do Poder | `UCVP7HCOMeLk7aQo-X-dVmLw` | 43 | 13 | 185 (n=7) | 11 |

Medievalismo, Xadrez do Poder, Nathan M.B.C e MenteWise entraram porque o vidIQ os mostrou mandando gente para os
nossos vídeos em "Vídeos sugeridos". "Vídeos" é o total que o cabeçalho do canal mostra, com Shorts.

## O que a coleta mostra

Cada item diz se é **fato** (está nos arquivos desta pasta) ou **inferência** (raciocínio sobre os fatos).

1. **"Como era" na Idade Média está lotado de canais pequenos, e a maioria não sai do zero.** Na busca dos
   enviados neste mês por "como era ser na idade média", 26 dos 37 longos têm menos de mil views; em "como era a
   vida na idade média", 30 de 36. O nosso "Como era ter 20 anos na Idade Média?" aparece ali com 8 views. (fato,
   `busca.txt`, a01 e a02)
2. **O que fura é inverno e noite, com lugar ou ano no título.**
   - Avesso (1,59 mil inscritos, 17 vídeos, o mais antigo de dois meses): a vida num castelo medieval no inverno,
     313 mil em três semanas, 130 vezes a mediana; aldeias no inverno sem aquecimento, 42 mil em 9 dias.
   - Histórias da Antiguidade (84 inscritos): a noite na Idade Média, 7,3 mil (47 vezes); o inverno medieval, 7,0
     mil (45 vezes). Os outros 11 vídeos do canal têm 327 views ou menos.
   - Reconstrução Histórica, últimos 62 dias: inverno em Versalhes em 1709, 150 mil (18,5 vezes); uma noite a
     −40 °C num castelo, 88 mil; camponeses no inverno sem aquecimento (1408), 63 mil.
   - Busca do ano por "como era dormir na idade média": 40 longos, mediana de 36 mil, 30 deles com 10 mil ou
     mais, a maior proporção entre as consultas de Idade Média. Sete dos 12 mais vistos têm 2 h ou mais ("história
     para dormir").
   - Noites do Passado (1,24 mil inscritos, 26 vídeos de cerca de 27 min, todos sobre dormir na Idade Média):
     mediana de 12 mil; dormir podia matar, 203 mil (16,9 vezes); dormir no inverno, 89 mil em um mês.
   - O título seco não basta: "Como era DORMIR na IDADE MÉDIA?" (SUBTEXTO, 9:45) tem 122 views, e "Como era dormir
     na Idade Média" (História para Dormir), 33. (fatos, `canais.txt` e `busca.txt`, c09)
3. **Na Idade Média, vídeo curto não está pegando.** Entre os 53 vídeos sobre Idade Média enviados neste mês que a
   busca mostrou (a01 e a02): os 24 com até 12 min têm mediana de 32 views e nenhum chegou a 10 mil; os 12 de 12 a
   25 min, mediana de 156; os 5 de 25 a 45 min, 2,5 mil; os 12 com 45 min ou mais, 5,6 mil, e 5 passaram de 10
   mil. No ano (a08, 38 vídeos): até 12 min, mediana de 55 e nenhum com 10 mil; de 12 a 25 min, mediana de 58 mil.
   (fato, calculado aqui sobre o `busca.csv`) É correlação: canal que faz vídeo longo pode ter mais coisas
   diferentes. Os nossos dois têm 8:00 e 8:40. (inferência)
4. **"Rico" casava com uma busca; "20 anos", não.** A caixa de busca completa "como era ser rico" com "como era
   ser rico na idade media". Para "como era ter 20 anos" ela não completa nada, e para "como era ter", nada sobre
   idade. (fato, `sugestoes.txt`) Pode ser parte do motivo de o segundo vídeo não ter sido distribuído.
   (inferência)
5. **O "como era" que mais rende em português é o Brasil por ano.**
   - Memória Desbloqueada (24,2 mil inscritos, mediana de 81 mil): 1999, 795 mil; 1991, 526 mil em um mês; 1994,
     444 mil; anos 60, 210 mil em três semanas; 1971, 175 mil em 13 dias. O de 1975 aparece na busca com 1,0 mi em
     um mês. O de 1990 ficou em 23 mil.
   - Memória do Brasil (15,5 mil, mediana de 11 mil): 1988, 653 mil; 1989, 542 mil.
   - Canais minúsculos furaram com vídeo curto: Coisas que o Tempo Guardou (442 inscritos), ser criança nos anos
     80 e 90, 184 mil em duas semanas (20:20); Histórias Atemporais (267 inscritos), viver no Brasil na ditadura,
     35 mil (9:18). O mesmo tema da ditadura deu 1,27 mi no Era Esquecida do Brasil (15:34), canal de um sucesso
     só (mediana de 650; os outros vídeos de período têm de 1,2 mil a 1,5 mil), e 292, 130 e 24 views em três
     outros canais pequenos.
   - Busca do ano por "como era a vida": mediana de 137 mil, 23 de 40 com 100 mil ou mais. (fatos)
6. **Geração, trabalho e casa estão em alta agora, em canais de todo tamanho.** "A geração que não vai ter carro,
   casa e não vai se aposentar" (O Primo Rico), 1,34 mi; "Por que a vida adulta ficou inacessível para a Geração
   Z?" (Canal Top10), 1,08 mi; "Porque estamos pior que nossos pais" (Atila Iamarino), 570 mil em quatro semanas;
   "Por que a Geração Z não quer trabalhar?" (Nerds de Negócios), 277 mil em 9 dias; "A Geração Z sobreviveria aos
   anos 2.000?" (Maurício Meirelles), 268 mil em 10 dias; o "tang ping" chinês (UOL Prime), 1,21 mi em duas
   semanas; "Trabalho, rotina e o vazio da vida adulta" (Cortes do Castrinho), 93 mil. No Filosofatos, a Geração
   Z sem sentido tem 656 mil, 4,3 vezes a mediana. (fatos, c04, c05, c16, c17 e `canais.txt`)
7. **"E se você acordasse…" é a onda do mês.** Imagina Só (22,4 mil inscritos, mediana de 41 mil): nascer em
   1340 com as memórias de 2026, 748 mil (18 vezes); voltar para a 5ª série, 1,1 mi em 7 dias. E Se Fosse Você?
   (2,97 mil inscritos, mediana de 2,4 mil): acordar no Brasil de 1500, 356 mil (148 vezes), com 8:41. Metade
   dos longos dessas buscas fica abaixo de 3 a 4 mil. (fatos, a14, c14 e `canais.txt`)
8. **No ensaio, o que passou do normal nos canais de referência (últimos 62 dias):**
   - A Odisseia Interior (mediana de 24 mil): *O idiota* e as pessoas boas humilhadas, 276 mil (11,5 vezes); por
     que mudar é tão difícil, 227 mil (9,5 vezes); a falha moral de admirar quem tem dinheiro, 119 mil (5 vezes).
   - Espelho da Mente (mediana de 31 mil): sobreviver num mundo que não joga limpo, com Maquiavel, 368 mil (11,9
     vezes).
   - Minutos de Sanidade (mediana de 4,2 mil): "Se eu soubesse disso, teria parado de beber antes", 255 mil em 4
     dias (60 vezes).
   - A Psique (mediana de 28 mil): o melhor dos 62 dias tem 75 mil (2,7 vezes).
   - "Não tenho amigos" (busca do ano): mediana de 55 mil, 13 de 35 com 100 mil ou mais; Espelho da Mente, 620
     mil.
   - "Me sinto vazio" (busca do mês): 20 dos 26 longos com menos de mil views; os canais pequenos com Schopenhauer
     ou Tolstói no título têm de 263 a 460. (fatos)
9. **O que as pessoas digitam** (`sugestoes.txt`): "tenho 30 anos e me sinto um fracasso", "…e não tenho nada",
   "…e moro com meus pais", "…e não tenho amigos"; "tenho 25 anos e não tenho nada"; "morar com os pais depois
   dos 30"; "porque a geração z não quer trabalhar"; "odeio meu trabalho mas preciso do dinheiro"; "porque é tão
   difícil mudar"; "como era ser criança nos anos 2000", "como era ser adolescente nos anos 2000"; "como era a
   vida antes das redes sociais", "…antes do celular"; "como era dormir na idade media", "como era ser pobre na
   idade media", "como era ser mulher na idade media", "inverno na idade média". Sugestão não traz volume. (fato)

## Canais estrangeiros com título traduzido

Pelo oEmbed: **Before 2000s** é em inglês ("What It Was Really Like to Get Married in Medieval Times (1415)");
**Te lo Pinto**, **Te lo Cuento | Roma** e **Estrictamente** são em espanhol. As views deles são do mundo todo: valem
como pista de forma, fora da conta de demanda em português. Os outros 15 canais conferidos têm título original em
português; os demais canais da coleta não foram conferidos.

## Correções durante a coleta

- A primeira leitura contava errado os vídeos com mais de 1 milhão de views (o YouTube escreve "milhões" por
  extenso no rótulo). As notas foram refeitas relendo o texto guardado no bruto.
- A segunda passada falhou antes de abrir o navegador: o `uv run` tentou conferir uma dependência no GitHub e a
  rede deu timeout. Rodou de novo com `.venv/bin/python`, sem tocar no ambiente.
- A primeira versão deste arquivo dizia que a busca por "como era dormir na idade média" era a mais saudável das
  41, e o parecer repetiu a frase. O certo: é a de maior proporção de vídeos com 10 mil ou mais entre as consultas
  de Idade Média; "como era a vida" (ano) tem mediana maior.
- A busca exata da I39 ("como era ser criança nos anos 2000") só foi feita depois do parecer, que apontou a
  falta: 30 longos, mediana de 347, e dois vídeos com a mesma promessa (289 mil e 23 mil).
- "Em alta" não veio no Filosofatos, na A Odisseia Interior, no Espelho da Mente e no Durma no Passado: nesses
  canais as fichas da aba são "Só para membros" e "Público".

## Limites

- Views da aba Vídeos são arredondadas pelo YouTube; as da busca são exatas. Idade é a que o YouTube escreve ("há
  2 meses").
- A busca mostra duas páginas na ordem de relevância: é amostra, e pende para o que já deu certo.
- Views de terceiros mostram interesse associado, não preveem as views do canal. Canal grande leva views pelo
  tamanho: por isso a medida é "vezes a mediana".
- Nenhum vídeo foi assistido. O formato vem do título e da duração.
- Os números do próprio canal são poucos: todo longo tem menos de 300 views.
