# Coleta de 2026-12-03: a dor "se sentir inferior aos outros" (I52)

Pedido do dono na sessão: achar uma dor de quem assiste para um vídeo no estilo motion (forma de referência: ZeroN,
"É Ridículo, Mas Essas 4 Coisas Me Deram 350 Inscritos", `JwvMu0F56kY`, 4:29, lista de 4 itens com prova na tela) e
validar a demanda pelo MCP do vidIQ (autorizado pelo dono nesta sessão; 25 créditos). Duas dores medidas: "não tenho
vontade de fazer nada" e "como parar de se sentir inferior aos outros".

Arquivos desta pasta:
- `sugestoes-youtube-2026-12-03.json`: autocompletar do YouTube (`suggestqueries`, `ds=yt`, `hl=pt-BR`, `gl=BR`)
  para 16 começos de frase.
- `busca-youtube-2026-12-03.tsv`: os 25 primeiros resultados da busca do YouTube (`yt-dlp ytsearch25`) para 11
  frases, com views e duração. **Os títulos vieram traduzidos para o inglês pelo YouTube**; o título original
  precisa ser conferido (oEmbed) antes de citar.

## 1. Autocompletar do YouTube

- "como parar de" → 1º "procrastinar", 2º "fumar", **3º "se sentir inferior aos outros"**, …, 10º "pensar demais".
- "eu não tenho vontade de" → 1º "fazer nada".
- "sei o que preciso fazer" → "sei o que preciso fazer e não consigo".

## 2. Volume de busca (vidIQ `keyword_research`, país BR, 2026-12-03)

`estimatedMonthlySearch` é estimativa do vidIQ, não dado do Google. Concorrência de 0 a 100 (menor é mais fácil).

| Frase | Buscas por mês (estimativa) | Concorrência | Variação |
|---|---|---|---|
| como parar de se sentir inferior | 16.496 | 39 | sem variação registrada (menos de ±30%) |
| como parar de se sentir inferior aos outros | 13.802 | 37 | idem |
| se sentir inferior aos outros | menos de 750 | 27 | idem |
| como parar de se comparar | menos de 750 | 51 | idem |
| parar de se comparar com os outros | menos de 750 | 46 | idem |
| não tenho vontade de fazer nada | menos de 750 | 39 | idem |
| sem vontade de fazer nada | menos de 750 | 39 | idem |
| perder a vontade de tudo | 4.786 | 41 | idem |

Na consulta `matching_terms` de "sem vontade", as frases com volume prendem a falta de vontade a uma atividade ("sem
vontade de jogar", 6.545, +107,7%; "como ter disciplina mesmo sem vontade…", 4.086).

## 3. Vídeos que furam a média do canal (vidIQ `outliers`, português, vídeos longos, últimos 6 meses)

Busca "se sentir inferior aos outros, se comparar com os outros" (28 resultados; metade fora do tema: relacionamento,
religião, academia). No tema:

| Vídeo | Canal (inscritos) | Views | Vezes a média do canal | Duração | Publicado |
|---|---|---|---|---|---|
| [O que fazer para não se sentir inferior aos outros (Mesmo quando eles têm mais coisas que você).](https://www.youtube.com/watch?v=5mOofcKAUx4) | Raquel Cristina Psicóloga (88,6 mil) | 64,6 mil | 4 | 30:59 | 2026-06-29 |
| [Por Que Você Se Sente Inferior - ACABE COM o COMPLEXO DE INFERIORIDADE](https://www.youtube.com/watch?v=yqSdE7oYpMM) | Alexia Munhoz (381 mil) | 33,2 mil | 1,7 | 17:47 | 2026-09-09 |
| [Sentimento de Inferioridade: Origem, Causas e Como Superar - PODPEOPLE INVERSO COM DRA. ANA BEATRIZ](https://www.youtube.com/watch?v=Q-WuGNGj23g) | PodPeople - Ana Beatriz Barbosa (4,8 mi) | 644,4 mil | 44 | 12:19 | 2026-08-22 |
| [🚨 PARE DE COMPARAR SUA VIDA COM A DOS OUTROS! …](https://www.youtube.com/watch?v=pi2LMwkkx6I) | Achados por Deus (61,4 mil) | 20,1 mil | 1,5 | 44:20 | 2026-11-09 |
| [O erro invisível que faz você depender da aprovação dos outros](https://www.youtube.com/watch?v=fmmWoCitlvc) | Narrativa Exposta (6 mil) | 1,2 mil | 3,1 | 13:10 | 2026-06-09 |

Perto (outra promessa, mesma família; em lista):
- [4 atitudes que fazem as pessoas perderem o respeito por você](https://www.youtube.com/watch?v=LY0QzYcvbF8), Psicóloga
  Sandra Bueno (420 mil), 391,2 mil, 14 vezes, 10:19, 2026-10-21.
- [8 Atitudes para ter com uma pessoa que não te valoriza.](https://www.youtube.com/watch?v=_FJC8erSSWM), Raquel
  Cristina Psicóloga, 62,9 mil, 6,2 vezes, 30:58.
- [Como Lidar com Pessoas que te HUMILHAM (cientificamente)](https://www.youtube.com/watch?v=sOczpFYGAW4), Duo (117
  mil), 645,7 mil, 8,2 vezes, 8:33.

Canais de estoicismo no mesmo assunto ("os outros") ficaram entre 1,1 mil e 6,1 mil views, salvo um vídeo com rótulo
de IA de vingança ("faça quem não te valorizou se arrepender", 112 mil), fora do tom do canal.

Busca "sem vontade de fazer nada, perder a vontade de tudo, desânimo" (30 resultados; muito ruído). No tema, em canal
pequeno: [porque você quer fazer tudo e não faz nada (e como mudar)](https://www.youtube.com/watch?v=dQQZfoCIEIs), Leni
de Aragão (4,9 mil), 111,8 mil, 5,6 vezes, 19:19 (é a origem "perto" da I36); ["não sinto vontade de
estudar"](https://www.youtube.com/watch?v=juySztOv7As), Thierry Tiago (11,2 mil), 24,3 mil, 32 vezes, 11:02.

## 4. Busca do YouTube (yt-dlp, 2026-12-03)

"como parar de se sentir inferior aos outros": mediana de 27.797 views nos 25 primeiros; o maior, Paulo Vieira (4:46),
889 mil; psicólogos em quase todos (Nós da Questão, Sandra Bueno, Raquel Cristina, Saúde da Mente). De filosofia, só dois
canais de estoicismo, pequenos: Hábito Estoico (1.748 views, 37 min) e Conversa com Sêneca (62 views) (correção do
parecer do lote 6).

"não tenho vontade de fazer nada": mediana de 190.806 views nos 25 primeiros (Ludoviajante, 3,26 mi e 2,63 mi), mas a
frase quase não é buscada (seção 2): as views vêm de recomendação e de vídeos antigos.

## 5. Forma pretendida pelo dono

Vídeo no estilo motion: tipografia que entra com a fala, números, páginas de livro com o trecho citado, gráficos, com
peças do motion-kit; lista de 4 itens (crença comum → virada → prova na tela → regra de bolso), 6 a 8 min. A forma é
do canal de referência só como pista (CLAUDE.md §2.2).
