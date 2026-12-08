# Pedido ao motion-kit: colagem sobre quadro-negro (série "E se", Cena e Economia)

Data: 2026-11-26. Quem pede: o video-pipeline (auto-play), por decisão do dono.
Referência visual: `~/projetos/auto-play/renders/serie-e-se/maquete-colagem/folha.jpg` (4 quadros parados feitos em
PIL, sem o kit) e `cena-1.jpg` a `cena-4.jpg`.

## O que é

Uma **cena genérica por camadas**, sem um tipo de cena por ideia: um fundo de quadro-negro onde peças entram,
ficam e saem no tempo, com a câmera deslizando devagar. O ritmo do nicho é lento: cerca de 3 cortes por minuto
no terço de mais views. Cada plano é uma colagem que vai ganhando peças, não animação de personagem.

A cena precisa funcionar no JSON (como o quadro livre do `cem-reais`), com tempo em segundos (`at`, `until`) em
cada peça, para o `montar.py` do episódio preencher a partir da voz.

## Peças

| # | Peça | O que faz | Props mínimas |
|---|---|---|---|
| 1 | **Fundo de quadro-negro** | verde-acinzentado escuro com manchas de giz apagado, grão e vinheta; fixo o vídeo inteiro | `seed` (manchas diferentes por cena), `tone` opcional |
| 2 | **Recorte** | papel com borda rasgada, sombra embaixo, inclinado e preso com 1–2 fitas; dentro vai uma imagem (foto de arquivo, mapa do `GeoMap`, documento) ou texto | `src` ou `children`, `w`, `h`, `x`, `y`, `angle`, `paper` (creme/branco/azulado), `tape` (0, 1, 2), `at`, `until`; entrada: cai girando de leve e assenta (~0,4 s); saída: sai deslizando |
| 3 | **Carimbo** | retângulo com texto, cor de tinta (vermelho por padrão), desgaste de tinta; **bate** sobre o que estiver embaixo: entra grande e transparente, desce em ~0,15 s, tranco leve na câmera | `text`, `color`, `size`, `angle`, `x`, `y`, `at`; variante sem borda pesada para selo de lugar ("SERRA DO CACHIMBO · PA") |
| 4 | **Lupa** | anel dourado com cabo marrom e vidro levemente claro; desliza até um ponto e, opcionalmente, amplia o que está embaixo (zoom 1,6× dentro do círculo) | `from`, `to`, `at`, `travel`, `zoom` (liga/desliga) |
| 5 | **Texto a giz** | texto branco ou amarelo com falhas de giz; entra **escrevendo** da esquerda para a direita, na velocidade da fala (~0,05 s por letra), ou aparece de uma vez | `text`, `size`, `color`, `x`, `y`, `angle`, `at`, `mode` (`write`/`show`) |
| 6 | **Traço a giz** | linha, seta e linha tracejada a giz que se desenham; uma linha que **se divide** em duas (cinza contínua = o que aconteceu; vermelha tracejada = o "e se") | `points`, `dash`, `color`, `width`, `arrow`, `at`, `duration` |
| 7 | **Documento recriado** | papel com título em máquina de escrever, linhas e **tarjas pretas** que entram uma a uma | `title`, `lines[]`, `redact[]` (índices das linhas com tarja), `at` |

O kit já tem e deve entrar dentro do recorte ou da colagem: `GeoMap` (o mapa recortado, com país aceso),
`ArchivalPhoto` (foto P&B com grão), `DateStamp` e `DocumentPage`. A capivara do `cem-reais` entra por cima
da colagem, com os gestos que já existem (apontar, pensativa), e segura a lupa na abertura.

## Prioridade

1. Fundo + recorte + carimbo: o carimbo "E SE?" é o sinal de especulação da série.
2. Texto e traço a giz, incluindo a linha que se divide.
3. Lupa.
4. Documento com tarjas.

## Primeiro uso

Um trecho curto (~30 s) com as 4 cenas da maquete, para o relatório do formato, depois do pedido de render do dono.
As fotos reais ainda não foram escolhidas: use espaço reservado cinza com rótulo. As fotos virão do Commons ou da
Agência Brasil, com licença registrada.

## Perguntas ao kit

- O recorte aceita `GeoMap` como filho, ou o mapa precisa sair como imagem?
- O tranco do carimbo pode ser uma propriedade da câmera da cena, em vez da peça?
