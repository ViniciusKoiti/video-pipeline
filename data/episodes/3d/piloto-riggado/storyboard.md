# Piloto riggado: humano adulto pronto × boneco Kenney (validação, sem ADR)

Objetivo: mostrar ao dono, lado a lado, quanto um humano adulto pronto e expressivo melhora sobre o Kenney atual, e
quanto custa no render. Não é episódio: não passa pelos gates e não vai ao Postiz.

## Plano 1: `short-v1/` (8 s, 9:16, 30 fps)

| t (s) | Imagem | Como |
| :--- | :--- | :--- |
| 0,0–2,2 | ela entra andando pela praça (cerca, lampião, carroça, árvores Kenney), a câmera acompanha de longe | clipe `walk`; a posição anda numa curva e o tempo do clipe segue a distância andada (passada medida na versão com root motion: 1,35 m por ciclo de 1,33 s) |
| 2,2–2,8 | desacelera, para e vira um pouco para a câmera | mistura andar → parado calculada por t; giro de 34° para 16° |
| 2,8–3,4 | parada, olha para a câmera; ao fundo, a amiga (clone) em idle | `idle` + cabeça e olhos rumo à câmera por cima do clipe; clone com `SkeletonUtils.clone`, outra roupa |
| 3,41–6,85 | fala "O cliente paga um preço fixo, e come o quanto aguenta." enquanto a câmera aproxima até o peito | fala recortada do Short do rodízio (cena 2, voz do Caio); boca pelos visemas pt-BR; clipe `talk` |
| 3,8–5,8 | gesto: estende a mão aberta, pico em "fixo" (4,47 s); sobrancelhas sobem em "fixo" | clipe `interact` com o pico (0,6–1,0 s do clipe) preso à palavra |
| 6,25 | leve aceno de cabeça em "aguenta" | rotação da cabeça por t |
| 6,9–8,0 | sorri e segura o olhar; câmera encosta mais um pouco | `mouthSmile` por t |

Por cima de tudo: piscar a cada 2–6 s (sorteio fixo por hash), sacadas pequenas do olhar, dedos relaxados (o idle da
Quaternius fecha o punho) e pernas um pouco mais fechadas no parado (o idle dela é pose de jogo).

`?ator=kenney` troca os dois atores pelo `character-male-d` com o tratamento do rodízio (roupa por cor e proporção),
na mesma escala de altura, mesma marca e mesma câmera: é a base da comparação e da medida de tempo.

## Plano 2: `onca-v1/` (2,5 s, 9:16, sem som)

A onça corre da esquerda para a direita numa clareira (capim seco, árvores e pedras Kenney), câmera baixa ao lado,
acompanhando e aproximando. Modelo "Black Panther" (Google Data Arts Team, CC BY-NC-SA 3.0: só teste interno, não pode ir para o canal), pintado de onça no shader.
O modelo só tem corrida: não há plano de andar.
