# Série da ilha, capítulo 2 "Todo mundo rico" (falas 2.1 a 2.4) e fecho do Short (2.F) · 03/12

Texto: o de `../storyboard-v2.md`, sem mudança. Base de cena: `../cap1/cena.js`.

## Saídas (em `saida/`)

- `cap2-completo.mp4`: 50,4 s, 1920x1080, 30 fps, −15,7 LUFS. Longo (até 42,2 s) seguido do fecho do Short.
- `cap2-longo.mp4`: o mesmo vídeo cortado em 42,2 s, sem o fecho.
- `folha-final.jpg`: um quadro a cada 4,2 s.

## Como refazer (na raiz do auto-play, com o `.venv`)

1. `renders/serie-ilha/cap2/vozes.py`: Azure Speech F0, nivelamento (ADR 054) e tempo das palavras (Whisper local).
2. `renders/serie-ilha/cap2/mix.py`: linha do tempo (`tempo.json`), boca da Cozinheira e mixagem (`saida/mix.wav`).
3. `renders/serie-ilha/cap2/render.py quadros nome t1,t2,...` confere parado; `render.py video nome` renderiza
   (o completo levou 61 min).

## Vozes e licenças

- Caio narra; a Cozinheira é a `pt-BR-FranciscaNeural` (escolha do Claude, a confirmar pelo dono).
  **Voz sintética: avisar na descrição e no Studio ao publicar.**
- Elenco e cenário Kenney (CC0, `../arte-3d/FONTES.md`); efeitos do SFX Kit (CC0); conchas, cesto, vara, placa,
  boca da Cozinheira e mar: feitos aqui (`Generated`).

## O que não foi conferido

- Ninguém ouviu as vozes nem os efeitos. O Whisper local deixou de casar 2 palavras na fala 2.1b, 2 na 2.4 e 1 no fecho.
- A imagem foi conferida por quadros parados, sem assistir ao vídeo em movimento.
- 16:9. O Short 9:16 (`docs/forma-do-short.md`) ainda precisa de enquadramento, legenda em blocos e trilha próprios.
