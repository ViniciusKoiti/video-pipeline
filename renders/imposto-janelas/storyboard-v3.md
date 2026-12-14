# Storyboard v3: TIJOLO NA JANELA (final seco)

Continua em `data/episodes/3d/imposto-janelas-pt/storyboard.md`, com a decisão do dono e a montagem da v2 (14/12).

Revisão de outro agente colada pelo dono em 2026-12-14, sobre o v1 (`short-v1/saida/v1.mp4`, 27 s, não agendado).
Ideia da revisão: tirar a pergunta do áudio, terminar na frase de impacto e cortar o vídeo na última palavra. A
pergunta "Você taparia a sua? Tijolo ou janela?" passa para o comentário fixado. Especificações, elementos fixos
e o que já existe na cena continuam em `storyboard-validacao.md` e em `short-v1/cena.js`.

## Conferência do texto colado

- **Duração.** O texto colado tem 96 palavras, com os anos por extenso. No ritmo do v1 (2,6 palavras/s, com o
  atempo de 1,10) dá uns 37 s, e mesmo no teto da faixa do canal (3,3/s, `docs/forma-do-short.md` item 3) ficam
  29 s. Para caber em 22 s, a fala precisaria de 4,4 palavras/s, fora da faixa.
- **"você zera a cobrança"**: havia uma taxa fixa por casa, separada da cobrança por janela (nota da busca de
  30/11). Com seis janelas, a pessoa saía da cobrança por janela, mas não pagava zero. Na versão B, ficou "você
  sai da conta", que retoma o "te joga na conta" da cena 2.
- **"o país inteiro fez igual"** contradiz o "quase dois terços" da mesma frase. Na versão B, ficou "muita gente".
- **"gente preferindo viver no escuro"** é uma interpretação, não um dado. Saiu da versão B para caber no tempo.
- **"as janelas de tijolo continuam de pé"** soa como se todas continuassem. Na versão B, ficou "tem janela de
  tijolo de pé até hoje".
- **"o imposto sai, a marca fica"** é o tipo de frase de efeito que o `humanizer-narracao` corta. Aqui ela é o
  próprio final seco, então ficou.
- 1766, sétima janela, "quase dois terços" e 1851 continuam vindo só dos resumos da busca de 30/11 (Short sem
  fichamento por decisão do dono). O risco do parecer de 30/11 continua valendo: abrir as páginas antes de
  tornar o vídeo público.

## Versão A (texto colado, 96 palavras, ~29 a 37 s)

1. "Sua casa tem sete janelas — e uma delas precisa sumir hoje."
2. "Na Inglaterra de 1766, o governo cobrava imposto por janela — e a sétima já te jogava na conta."
3. "Pagar? Que nada: tijolo nela. Com seis janelas, você zera a cobrança na hora."
4. "E o país inteiro fez igual: as casas com sete janelas caíram quase dois terços — gente preferindo viver no
   escuro a pagar."
5. "Em 1851 o imposto acabou, mas as janelas de tijolo continuam de pé até hoje — o imposto sai, a marca fica."

## Versão B (recomendada: 67 palavras, ~22 s a 3,0 palavras/s, ~26 s no ritmo do v1)

Para chegar a 22 s, as emendas entre as cenas ficam curtas. Se a voz sair no ritmo do v1, o vídeo fica com uns
26 s.

| Cena | Tempo | Fala | Ação (o que já existe no v1 entre parênteses) | Efeitos | Contador |
|---|---|---|---|---|---|
| 1 | 0–3,3 | "Sua casa tem sete janelas, e uma delas precisa sumir hoje." | Casa iluminada no quadro 0, sem pausa no meio da frase; a janela-alvo já em amarelo (casa, janelas, morador) | impacto seco | JANELAS: 7, branco |
| 2 | 3,3–9,3 | "Inglaterra, 1766: imposto por janela, e a sétima já te joga na conta." | Placa de 1766 (existe); cobrador entra rápido com o pergaminho (existe); em "sétima", placa vermelha com X | papel, alarme curto | JANELAS: 7, vermelho com X |
| 3 | 9,3–13,3 | "Pagar? Que nada: tijolo nela. Com seis janelas, você sai da conta." | Tijolos fecham a janela-alvo (existe); "−1"; cobrador reconta e sai | batida seca, poeira | 7 → 6, verde |
| 4 | 13,3–17,6 | "E muita gente fez igual: as casas com sete janelas caíram quase dois terços." | Câmera sobe sobre o bairro, outras casas tapando uma janela (existe); selo "QUASE 2/3 A MENOS" | quatro batidas rápidas | JANELAS: 6, verde |
| 5 | 17,6–22,3 | "Tem janela de tijolo de pé até hoje: o imposto sai, a marca fica." | Carimbo "1851 · FIM" na folha do imposto (existe) logo no começo da fala, depois corte rápido para a parede de tijolo com musgo (existe); o vídeo acaba em "fica" | carimbo; nada depois da última palavra | JANELAS: 6 |

O ano de 1851 sai da fala e aparece só no carimbo (como na versão B do `storyboard-v2.md`): poupa sete palavras, e "o imposto
sai" já diz que o imposto acabou.

## O que a `docs/forma-do-short.md` (03/12, posterior ao v1) pede na montagem

- **Item 8, pergunta final:** a versão sem pergunta no áudio é uma exceção a esse item e só vale com decisão do
  dono escrita aqui, com o motivo. Motivo da revisão: avisar que o vídeo acabou derruba a retenção no fim. Nesse
  caso a pergunta vai para o comentário fixado, feito à mão no Studio, porque o Postiz não fixa comentário.
  **Decisão do dono: pendente.**
- **Item 4, trilha baixa:** o v1 saiu sem música. Falta escolher uma faixa do `data/music/catalog.json` ou
  escrever aqui o motivo para não usar trilha.
- **Item 5, legenda:** o v1 usa uma palavra por vez. Passa a blocos de até 3 palavras, com a palavra falada em
  amarelo.
- **Item 6, área segura:** a legenda termina acima de y=1420. Conferir num quadro de teste antes do render.
- **Item 9, fim na última palavra:** no máximo 0,5 s de imagem depois de "fica".
- **Itens 2 e 9:** o vídeo segue os dois (conflito em 0–3 s, fim seco). Fica anotado para a leitura de 7 e 28 dias.

## Para fazer a v2 (nada feito ainda)

1. Voz do Caio no Azure (`short-v1/voz.py`), que pede autorização do dono na sessão.
2. `ritmo.py` com as emendas curtas, depois `render.py video` (~30 min no v1; render só com pedido do dono).
3. Saída em `short-v2/`. O `short-v1/` fica como está.
4. Texto do post: tirar "Você taparia a sua?" da descrição ou mantê-lo. A pergunta vai no comentário fixado.
