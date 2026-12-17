# Storyboard: rodizio-adulto-pt (o Short do rodízio com gente adulta no lugar do boneco Kenney)

Pedido do dono em 2026-12-17, depois do piloto do humano riggado: "Faça isso para o vídeo do rodízio por favor". É o
mesmo Short do `rodizio-loop-pt` (v2, 28,6 s) com outro elenco, outros objetos, outro cenário e atuação de rosto e corpo.

**Não mudou:** voz, palavras, tempos, os 16 cortes, legendas, selos (texto, cor, tamanho e instante), medidor LUCRO,
48 efeitos (arquivo, instante e ganho) e o corte seco do último quadro para o quadro 0. O código do HUD, do som e dos
marcos é o do v2, copiado. Valem as exceções que o dono deu ao `rodizio-loop-pt` em `docs/forma-do-short.md`.

**Mudou de lugar:** três selos que, presos ao objeto, cobririam um rosto. PICANHA fica na altura da mão que segura o
espeto; BEBIDA e SOBREMESA ficam 110 px mais para dentro, para não cortar a palavra.

## Elenco

| Quem | Como é | Peças |
| :--- | :--- | :--- |
| Garçom | uns 42 anos, moreno, forte, barba curta, cabelo preto penteado para trás | camisa branca, colete escuro, avental vinho de cintura, calça preta, sapato preto |
| Cliente ("você") | uns 29 anos, rosto mais fino, pele clara, sem barba, franja castanha | camisa azul (a cor do v2), jeans, sapato marrom |
| Figurantes (só na vista de cima) | uma moça, um senhor grisalho e uma mulher negra | malha leve, sem formas do rosto |

## Atuação por plano

| # | tempo | fala | garçom | cliente |
| :--- | :--- | :--- | :--- | :--- |
| f1 | 0:00–0:01,3 | "que o garçom NUNCA traz a" | inclinado, sorri com a picanha sobre o prato; no NUNCA levanta o espeto | encantado; no NUNCA arregala os olhos e segue a carne com a cabeça |
| f1 | 0:01,3–0:02,9 | "picanha primeiro no rodízio" | sai andando com o espeto em pé e meio sorriso esperto para a câmera | no fundo, ombros caídos e boca para baixo |
| f2 | 0:02,9–0:05,7 | "Se a casa liberasse carne nobre logo de cara" | serve sem parar; no NOBRE olha o medidor e se assusta | garfo e faca em punho, sorrindo para o prato e para ele |
| f2 | 0:05,7–0:07,6 | "o lucro zerava em minutos" | só a mão e o espeto | o prato transborda, ele encara a câmera radiante |
| f3 | 0:07,6–0:09,9 | "Por isso existe a engenharia de cardápio:" | — | prato vazio, procura o garçom, bate os talheres |
| f3 | 0:09,9–0:12 | "primeiro passam os cortes mais baratos" | cruza o salão com o espeto de linguiça e frango | numa das quatro mesas |
| f3 | 0:12–0:13,6 | "pra encher o seu prato" | — | mastiga sorrindo e vai pesando até o CHEIO! |
| f4 | 0:13,6–0:14,6 | "Quando a picanha finalmente" | chega andando com o espeto em pé e para de lado, com a carne à frente do corpo | bochecha cheia, olha para cima querendo |
| f4 | 0:14,6–0:16,5 | "chega, você já tá quase" | fora do quadro; só o espeto entra, e uma fatia escorrega dele para o prato | vê a fatia cair no monte e sofre |
| f4 | 0:16,5–0:18,9 | "sem espaço e come muito menos" | — | close: não com a cabeça e com a mão aberta, depois o suspiro |
| f5 | 0:18,9–0:21,1 | "E o golpe final vem fora do preço fixo:" | — | recostado, estufado, desconfiado |
| f5 | 0:21,1–0:22,9 | "bebida e sobremesa" | — | dois sustos: boca aberta, mãos para cima, corpo para trás |
| f5 | 0:22,9–0:24,6 | "fecham a conta com folga" | — | olha um, olha o outro, dá de ombros |
| f6 | 0:24,6–0:28,6 | "No rodízio o preço é fixo mas o seu apetite não, é por isso" | volta com a picanha em pé ao lado do rosto e fala com a câmera; no "isso" vira para o cliente e desce o espeto até a pose do quadro 0 | cheio, resiste, e termina com a cara e a pose do quadro 0 |

Narração em off em todos os planos. O garçom falando para a câmera na f6 foi testado em dez quadros parados e ficou de
fora; o motivo está no `RESULTADO.md`.

## Como foi feito

- `short-v1/arte/`: scripts que rodam antes (Blender 4.5 com MPFB e numpy). `gerar_elenco.py` cria os cinco
  personagens; `retarget.py` leva os clipes da Quaternius; `avental.py` modela o avental; `peles.py` faz pele, olhos e
  roupa; `comidas.py` calcula as texturas das comidas; `baixar_polyhaven.py` baixa o cenário CC0.
- `ator.js`: pose por t, coluna, cabeça e olhar com limite, braço e perna com IK, dedos por pose e rosto.
- `atuacao.js`: a atuação acima, presa às palavras. `palco.js` e `objetos.js`: mesa, comida e quedas. `luz.js`: o salão
  desfocado e a luz. `cena.js`: marcos, 16 planos, HUD e som.
- `render.py`: continua de onde parou. `remendar.py`: junta os planos refeitos com o vídeo do v1. `conferir_movimento.py`:
  mede os 859 quadros sem desenhar e acusa tranco (posição, cabeça e olhar), carne ou ponta do espeto perto de um rosto,
  mão no peito, mão abaixo do tampo e espeto fora da mão. `estudio.js` e `fotos-*.js`: fotos paradas para conferir de perto.
