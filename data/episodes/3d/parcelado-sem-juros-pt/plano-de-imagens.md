# Plano de imagens: parcelado sem juros (v1, 2026-12-08)

Pedido do dono: câmera contínua, foco no plano de imagens; o roteiro fica o do `storyboard.md`.
Referência de forma: Short do bate-estacas (um cenário, a peça cresce no mesmo lugar, a câmera nunca corta).
Nada baixado nem montado: este plano espera a validação do dono.

## A ideia visual em uma frase

Uma loja só, uma geladeira só, e **a etiqueta de preço como máquina**: ela se parte em fichas, as fichas viajam por um trilho até a
maquininha, voltam como um maço menor, e no fim a etiqueta se abre como um corte de bolo para mostrar o que tem dentro do preço.

## O cenário (montado uma vez)

- **Rua de comércio ao entardecer**, luz quente de lado, sombras longas. Calçada, poste, toldo listrado, duas lojas vizinhas só de fachada.
- **A loja:** vitrine larga de vidro, interior claro. Dentro, da esquerda para a direita, na ordem em que a câmera passa:
  1. a **geladeira** em cima de um tablado baixo, com a etiqueta pendurada na porta;
  2. a **parede do calendário**: um quadro grande com dez casas (os dez meses);
  3. o **balcão** com a **maquininha** grande, de visor aceso;
  4. um **trilho de esteira** fino que liga as três coisas, como numa fábrica: é por ele que as fichas andam.
- **Materiais com textura**, não cor chapada: aço escovado na geladeira, madeira com veio no balcão, piso de cerâmica com rejunte,
  papel levemente amassado na etiqueta, plástico fosco na maquininha.
- **Gente:** só mãos e silhuetas. Uma mão de cliente entra pela direita (f1 e f6); o dono é quem assiste, então não aparece.

## O trajeto da câmera (um plano só, ~65 s)

A câmera anda sempre para a direita e para dentro, e volta ao ponto de partida no fim (fecha o laço).

| Parada | Fala | Onde a câmera está | O que se vê no quadro 9:16 | O que se move | Rótulo e painel |
|---|---|---|---|---|---|
| A | f1 | fora, na calçada, de frente para a vitrine; avança devagar e atravessa o vidro | terço de cima: toldo e letreiro; meio: a geladeira inteira, iluminada; embaixo: calçada | a etiqueta balança na porta; a mão do cliente abre uma carteira com pouca nota | etiqueta "R$ 3.000" grande e legível no primeiro quadro |
| B | f2 | dentro, close na etiqueta, depois desliza para a direita acompanhando as fichas | a etiqueta ocupa o meio; ao fundo, desfocada, a parede do calendário | a etiqueta se rasga em dez fichas de R$ 300; elas sobem no trilho e encaixam nas dez casas do calendário, uma por mês | "10 × R$ 300"; nome "PARCELADO SEM JUROS" colado no calendário |
| C | f3 | recua um pouco e gira para o balcão: calendário à esquerda, maquininha à direita | meio: o trilho ligando os dois; em cima: um relógio de dez meses | a primeira ficha cai sozinha (só R$ 300 chega ao caixa); então a maquininha **suga as dez fichas** de uma vez e cospe um maço único, visivelmente menor; uma fatia fica presa dentro dela, atrás do visor | relógio "10 MESES" girando até zerar; nome "ANTECIPAÇÃO DE RECEBÍVEIS" na boca da maquininha |
| D | f4 | sobe e entra por cima da maquininha, em corte: vê-se o interior | a maquininha aberta ao meio, com dois compartimentos | uma segunda fatia cai no outro compartimento a cada venda; as duas fatias ficam visíveis lado a lado, em cores diferentes | nome "TAXA DE DESCONTO" no segundo compartimento |
| E | f5 | sai da maquininha e volta em arco até a geladeira, terminando em close na etiqueta | a etiqueta de frente, grande | as duas fatias voam da maquininha de volta e **entram na etiqueta**, que se abre em corte como um bolo: uma faixa larga (a geladeira) e duas faixas finas coloridas (as duas fatias) | as três faixas com nome, sem número nas finas |
| F | f6 | abre o quadro para caber a mão do cliente à direita | etiqueta em corte à esquerda; mão com um maço de notas à direita | as duas faixas finas se soltam e caem; a etiqueta fecha menor; as notas passam direto da mão para o caixa, sem tocar no trilho nem na maquininha | nome "DESCONTO À VISTA"; a etiqueta menor, sem número novo |
| G | f7 | recua até atravessar o vidro de novo e parar onde começou, na calçada | a vitrine com as duas versões lado a lado: geladeira com a etiqueta cheia e o calendário aceso; geladeira com a etiqueta menor e as notas | as duas piscam alternadas | a pergunta em duas linhas, uma sobre cada lado |

## Código de cor (fixo no vídeo todo)

- **Dourado:** o dinheiro do cliente (fichas, notas, a faixa larga do preço).
- **Vermelho-coral:** a fatia da antecipação.
- **Azul-petróleo:** a fatia da taxa de desconto.
- **Fundo:** tons quentes escuros (madeira, entardecer), para as três cores saltarem.

Quem vê só a imagem, sem som, precisa entender: dourado entra, duas fatias coloridas ficam na maquininha, e as mesmas fatias reaparecem dentro do preço.

## O que precisa ser feito ou baixado

| Peça | De onde vem | Licença |
|---|---|---|
| Geladeira, etiqueta, fichas, calendário, trilho, maquininha (com interior em corte), maço de notas | modelados por nós, com formas simples e textura gerada por código | Original |
| Rua, fachadas, toldo, poste, calçada | pacote de cidade da Kenney (a baixar) ou modelado por nós se o pacote não servir | CC0, a conferir no arquivo de licença do pacote antes de usar |
| Mão do cliente | modelada por nós (luva simples, sem rosto) | Original |
| Texturas (aço, madeira, cerâmica, papel) | geradas por código, como o veio de madeira do teste | Original |

Nenhuma foto, marca, logotipo de bandeira de cartão nem nome de loja real. A maquininha não imita modelo de nenhuma empresa.

## Riscos de imagem que eu já vejo

- **A maquininha por dentro (parada D)** é a imagem mais difícil e a mais importante; se ficar confusa, troco por duas gavetas na frente dela.
- **Câmera contínua em CPU:** atravessar o vidro e entrar na maquininha pede cuidado para o quadro não ficar vazio no meio do caminho.
- **Texto pequeno:** os nomes técnicos são longos ("ANTECIPAÇÃO DE RECEBÍVEIS"); entram em duas linhas, colados na peça.
- **Motor:** three.js em CPU dá conta do traço; se a luz ficar chapada, o caminho é o Blender local, mais lento (horas, não minutos).

## Próximo passo, depois do "pode"

Uma folha com as sete paradas em quadro parado (sem vídeo), para validar composição, cor e leitura antes de animar.
