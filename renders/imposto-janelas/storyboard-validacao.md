# Storyboard para validação: TIJOLO NA JANELA

Documento completo por si só. Quem avalia não precisa de outra conversa.

## 1. O pedido a quem avalia

Avalie o roteiro e a animação abaixo antes de qualquer produção. Responda, por cena, `ok` ou `ajustar` (com a mudança
proposta) e termine com um veredito geral: `segue` ou `não segue`. Veja as perguntas da seção 8. Não invente fatos:
se um ponto depender de fonte que você não abriu, diga que não conferiu.

## 2. O que é

- Short vertical de entretenimento sobre o imposto por janela na Inglaterra, cerca de 30 s, em pt-BR, para um canal
  de finanças e economia.
- Referência de **formato** (não copiar personagem, cores nem texto): `youtube.com/shorts/HHCNYMkcPvI`. Um mundo 3D
  low-poly, construção peça por peça, contador fixo no topo, uma palavra de legenda por vez, balões, problema em cena
  cinza com X vermelho, solução em amarelo, fecho pedindo comentário.

## 3. Especificações

- 1080x1920, 30 fps, H.264. Cerca de 900 quadros.
- 3D feito em código (three.js), renderizado em CPU, sem serviço pago. No protótipo: 0,7 a 1,1 s por quadro.
- Tempos abaixo são **estimados** a 2,7 palavras por segundo (anos contados por extenso). A voz gravada define os
  tempos finais; cada ação fica presa à palavra, não ao segundo.

## 4. Elementos fixos

- **Cenário:** um só, sem trocar de mundo. Gramado, caminho de terra até a porta, pinheiros, arbustos, morros ao fundo.
- **Casa:** dois andares, parede creme, telhado azul, duas chaminés, porta e **sete janelas** (quatro em cima, três
  embaixo). A janela-alvo é a de baixo, à direita.
- **Morador:** mascote ruivo, roupa de aldeão (modelo CC0 da Kenney, Mini Characters).
- **Cobrador:** segundo boneco CC0 do mesmo pacote, casaco escuro por troca de cor, chapéu de formas simples e uma
  lista de papel comprida. Nenhum rosto desenhado à mão.
- **Contador:** pílula no topo (altura 200 px), "JANELAS: N". Verde; vermelha enquanto há cobrança. Ele conta só as
  janelas da casa do morador.
- **Título amarelo:** uma ou poucas palavras grandes na altura de 560 px.
- **Legenda:** uma palavra por vez na altura de 1300 px, igual ao texto narrado.
- **Área livre:** nada importante nos 150 px de cima, nos 400 px de baixo nem nos 150 px da direita.
- **Som:** narração, trilha baixa (a escolher) e efeitos de acervo CC0 presos às ações.

## 5. Cena a cena

### Cena 1 (0,0 a 3,7 s) · contador 7
**Fala:** "Sua casa tem sete janelas. E uma delas precisa sumir."

| Palavra | Animação | Câmera | Som |
|---|---|---|---|
| "Sua casa" | Já no primeiro quadro, base, paredes e telhado caem e encaixam, com poeira (0,0 a 0,8 s) | Vista alta, de três quartos | peças caindo |
| "sete janelas" | As sete janelas saltam uma a uma, a última em "janelas"; o contador já mostra 7 desde o início | Aproxima devagar | sete estalos |
| "uma delas" | Morador entra andando; a janela-alvo pisca com borda amarela duas vezes | Fecha na janela-alvo | dois toques |
| "precisa sumir" | Pausa curta antes; a janela treme | Parada | tensão curta |

### Cena 2 (3,7 a 10,7 s) · contador 7
**Fala:** "Inglaterra, 1766. O governo cobra imposto por janela, e sete já entram na conta."

| Palavra | Animação | Câmera | Som |
|---|---|---|---|
| "Inglaterra, 1766" | Placa de madeira "INGLATERRA · 1766" cai e balança; o cobrador começa a vir pelo caminho | Afasta | madeira |
| "O governo cobra" | Cobrador chega e desenrola a lista até o chão | Segue o cobrador | papel |
| "imposto" | A cena inteira fica cinza; surge um X vermelho | Zoom curto de impacto | alerta grave |
| "por janela" | Balão "IMPOSTO POR JANELA" | Parada | estalo |
| "sete já entram na conta" | Etiquetas de 1 a 7 aparecem nas janelas, uma a uma; em "conta" todas acendem em vermelho e o contador fica vermelho e treme | Enquadra a fachada | sete marcações |

### Cena 3 (10,7 a 12,6 s) · contador 7
**Fala:** "Pagar? Que nada. Tijolo nela."

| Palavra | Animação | Câmera | Som |
|---|---|---|---|
| "Pagar?" | Morador olha a lista | Corte para perto do rosto | silêncio breve |
| "Que nada" | Morador balança a cabeça dizendo não e sorri | Parada | negativa cômica |
| "Tijolo" | A cor volta em onda, o X quebra, o morador ergue um tijolo; "TIJOLO" em amarelo; os primeiros tijolos começam a cair na janela-alvo | Zoom rápido na janela | impacto |
| "nela" | Morador aponta a janela | Segue o gesto | batidas |

### Cena 4 (12,6 a 15,6 s) · contador 7 → 6
**Fala:** "Pronto. Com seis janelas, você escapa dessa cobrança."

| Palavra | Animação | Câmera | Som |
|---|---|---|---|
| "Pronto" | Últimos tijolos fecham a janela (15 no total), poeira | Tremida curta | batida final |
| "seis janelas" | Em "seis", o contador vai a 6, volta a verde e sobe um "−1" | Parada | moeda |
| "você escapa" | Cobrador reconta com o dedo, olha a lista e dá de ombros | Abre para mostrar os dois | queda de tom |
| "dessa cobrança" | Lista se enrola; cobrador vai embora | Acompanha a saída | passos |

### Cena 5 (15,6 a 21,5 s) · contador 6
**Fala:** "E não foi só você: o número de casas com sete janelas caiu quase dois terços."

| Palavra | Animação | Câmera | Som |
|---|---|---|---|
| "E não foi só você" | A vista revela uma rua com oito casas no total (a do morador e sete vizinhas) | Sobe e afasta em arco | subida |
| "casas com sete janelas" | Etiqueta "7" sobre as vizinhas; a do morador mostra "6" | Estabiliza | estalos |
| "caiu" | Tijolos caem em cascata em quatro vizinhas; as etiquetas viram "6" (cinco de oito casas mudaram) | Leve giro | batidas em sequência |
| "quase dois terços" | "QUASE 2/3 A MENOS" em amarelo e balão "CASAS COM 7 JANELAS" | Parada | acento |

A proporção de cinco em oito ilustra a frase; não é dado novo.

### Cena 6 (21,5 a 27,1 s) · contador 6
**Fala:** "O imposto só acabou em 1851. Alguns tijolos continuam lá."

| Palavra | Animação | Câmera | Som |
|---|---|---|---|
| "O imposto só acabou" | Passagem de tempo: sol atravessa o céu, sombras giram | Desce em direção à casa do morador | transição |
| "1851" | Placa "1851" cai; o balão "IMPOSTO POR JANELA" volta e leva um carimbo "FIM" | Parada | sino curto |
| "Alguns tijolos" | A janela tapada envelhece: tijolo mais escuro e um pouco de musgo | Aproxima | textura suave |
| "continuam lá" | Balão "AINDA TAPADA" | Para na janela | silêncio breve |

Não mostrar janelas sendo reabertas: o roteiro não afirma isso.

### Cena 7 (27,1 a 30,1 s) · contador 6
**Fala:** "Você taparia a sua? Comente tijolo ou janela."

| Palavra | Animação | Câmera | Som |
|---|---|---|---|
| "Você taparia a sua?" | Morador vira para a câmera e aponta; outra janela pisca | Volta ao enquadramento da casa | toque |
| "tijolo" | Cartão "TIJOLO" salta à esquerda, com ícone de tijolo | Parada | batida |
| "janela" | Cartão "JANELA" salta à direita; confete; morador acena | Parada | fecho |

Um pedido só: comentar.

## 6. O que já existe e o que falta

- **Existe** (protótipo mudo de 8 s, `renders/imposto-janelas/saida/prototipo-v2.mp4`): cenário, casa de sete janelas,
  queda das peças, morador andando, tijolos, contador, "−1", título amarelo, balão, poeira, câmera.
- **Falta:** cobrador, legenda por palavra, cena cinza com X, etiquetas nas janelas, placas de ano, rua de vizinhas,
  passagem de tempo, cartões finais, confete, áudio.

## 7. Estado dos fatos

Por decisão do dono do canal, este Short não tem fichamento. Os dados vêm de **resumos de busca**, sem leitura das
páginas:

- imposto por número de janelas na Inglaterra, de 1696 a 1851;
- em 1766, o limite passou de dez para sete janelas, e o número de casas com sete caiu quase dois terços
  (Inglaterra e País de Gales);
- moradores tapavam janelas com tijolo; nem toda janela tapada tem essa origem.

Páginas para conferir: `en.wikipedia.org/wiki/Window_tax` e o estudo de Oates e Schwab,
`lincolninst.edu/app/uploads/2024/04/2380_1720_Schwab_WP14RS1.pdf`.

**Não conferido:** se a casa com seis janelas ainda pagava alguma taxa fixa, o que mudaria "você escapa dessa
cobrança".

## 8. Perguntas para a avaliação

1. Alguma fala ou imagem afirma mais do que a seção 7 sustenta? Confira em especial "sete já entram na conta",
   "você escapa dessa cobrança" e "Alguns tijolos continuam lá".
2. Os primeiros 3 s mostram o conflito com clareza, sem áudio?
3. A cena 2, com 7 s e o ano por extenso, segura a atenção?
4. Há momentos com texto demais ao mesmo tempo (contador, placa, balão e legenda)?
5. Na cena 5, fica claro que o contador é só da casa do morador e que a queda é de casas com sete janelas?
6. O mascote com roupa de aldeão medieval atrapalha uma história de 1766?
7. Alguma ação é cara demais de animar para o ganho que traz? Proponha a versão simples.
