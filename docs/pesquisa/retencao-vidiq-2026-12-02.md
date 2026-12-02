# Retenção dos longos do Cena e Conceito lida pelo vidIQ (2026-12-02)

Pedido do dono: explorar os vídeos longos com o vidIQ para achar padrões e saber se a retenção baixa é regra. Leitura
só de consulta; nada foi alterado nos vídeos. Amostra pequena e sem controle: aponta onde olhar, não prova causa.

## Como foi lido

- **Optimize Studio** (`scripts/provisorio/vidiq_otimizar.py`): abas Title, Thumbnail, Review e Retention de 15
  longos, pelo Chromium já logado, sem clicar em nada que gaste crédito. O Review do vidIQ é opinião de IA gerada a
  partir da curva e do vídeo, não medida. Saída em `data/cache/vidiq/` (fora do Git).
- **Curva real de retenção** (YouTube Analytics via `vidiq_channel_analytics`, `audience_retention`): 8 vídeos, 40
  créditos. Cada vídeo tem de 41 a 107 espectadores, com passos de 1 a 2 pontos percentuais.
- **Tabela e correlações** (`scripts/provisorio/vidiq_padroes.py`): Spearman, com `n` entre 7 e 14.
- **Checagem local** dos primeiros ~75 s de 11 episódios (`episode.json` e `scenes.json`), casados com o vídeo pela
  duração.

## O que se confirmou

- **Retenção baixa é regra.** Mediana de 19,7% assistido em 18 longos (de 1,2% a 40,7%).
- **A perda vem no começo.** Retenção aos 30 s: mediana 54% (47% a 63%). Aos 2 min: mediana ~32% (22% a 42%). De 48%
  a 80% de toda a perda (mediana ~63%) cai nos primeiros 10% do vídeo (~40 a 75 s); de 85% a 97% antes do meio. De 9%
  a 17% chegam ao fim.
- **O vidIQ acerta onde, não por quê.** Em 10 dos 12 Reviews ele marca queda entre 0:04 e 1:05 e manda abrir direto
  na pergunta central. A curva confirma o trecho, mas não a causa.
- **Nota do Review não prevê o resultado.** Nota × % assistido: rho +0,19 (n=12). Nota de título × CTR: rho −0,67
  (n=14, CTR ruidoso com poucas impressões). Duração × % assistido: rho −0,30 (n=14).

## O que não se confirmou

- **A promessa até 0:30 não separa bom de ruim.** Ela já saía até 30 s em 7 de 11 episódios, e o momento dela não
  prevê a retenção aos 30 s (Kira, promessa aos 21 s, tem a pior: 47%; Montaigne, aos 45 s, tem a melhor: 63%).
- **Ritmo de corte:** sem padrão.
- **Contexto e recap antes da tese:** só aparece como problema em dois casos (Ayanokoji e Gênio).

## Sinais fracos (n pequeno)

- **Bloco de roteiro ou spoiler** ("vou passar por três partes") nos primeiros 45 a 105 s em 7 de 11. Perda entre 30 e
  75 s: Pausa −27, Kira −21, Gênio −19, Adulto −18, Montaigne −17, Ayanokoji −15, Vazio −14. Idade Média rico, que
  abre numa cena imersiva e sem roteiro, perdeu −9. Oito vídeos, margem de ±5 a 7 p.p.
- **Parcela de stock genérico** × perda nos primeiros 75 s: rho +0,64 (n=7).
- **Abertura concreta** (Montaigne, Idade Média rico) segura melhor: dois casos.

## Hipótese que ficou sem teste

A queda já aos 10 a 15 s pode vir da embalagem (título e capa prometendo algo diferente de quem clica) e não do
roteiro. Testar pede a retenção por origem de tráfego e por inscritos (~10 créditos) ou um A/B real em 4 a 5 vídeos.

## Decisão do dono (2026-12-02)

Três regras entram nos roteiros de ensaio longo, como teste e como ponto de `atenção`, não como erro (emenda da ADR
061):

1. roteiro e spoiler do vídeo em uma frase só, até ~1:45;
2. nos primeiros 75 s, a imagem ilustra o que a fala diz;
3. promessa fechada até 0:30 (já era regra).

Ficam só como sugestão do editor, por episódio: abrir com cena concreta de ~15 s, cortar recap e contexto, evitar
definição abstrata antes de 2:00 e atalho no comentário fixado. Ritmo de corte não é recomendação.

## Como medir

No próximo longo, comparar a perda entre 30 e 75 s e a retenção aos 30 s e aos 2 min com as medianas acima (54% e
~32%). Reavaliar as regras depois de 4 a 5 vídeos.
