# Série da ilha, capítulo 1 inteiro (falas 1.1 a 1.4) e fecho do Short · versão final (03/12)

Texto: o de `../storyboard-v2.md`, sem mudança. Cena 1 (1.1 e 1.2) vem de `../cena1/`; aqui entram 1.3 (as cem
conchas), 1.4 (a troca e a ilha que gira) e 1.F (fecho do Pescador, só no Short).

## Saídas (em `saida/`)

- `cap1-completo.mp4`: 54 s, 1920x1080, 30 fps. Longo (até 45,9 s) seguido do fecho do Short (1.F, 46,2 a 54 s).
- `cap1-longo.mp4`: o mesmo vídeo cortado em 45,9 s, sem o fecho.

## Como refazer (na raiz do auto-play, com o `.venv`)

1. `renders/serie-ilha/cap1/vozes.py`: Azure Speech F0 (Caio narra; Antonio é o Pescador), nivelamento (ADR 054) e
   tempo de cada palavra pelo Whisper local. Idempotente; as falas ficam em `voz/`.
2. `renders/serie-ilha/cap1/mix.py`: linha do tempo (`tempo.json`), boca do Pescador e mixagem (`saida/mix.wav`).
3. `renders/serie-ilha/cap1/render.py quadros nome t1,t2,...` confere parado; `render.py video nome` renderiza
   (recusa se a sonda de CPU passar de 0,3 s e retoma de onde parou).

## Fontes e licenças

- Elenco: Kenney Mini Characters 2.0 e cenário Kenney Pirate Kit 2.1 (CC0; links e hashes em `../arte-3d/FONTES.md`).
  Olhos, sobrancelhas, boca, chapéus, aventais, lenha, mesa, conchas, fogueira e sandálias: feitos aqui (`Generated`).
- Vozes: Azure Speech, camada F0 (custo zero): Caio (MAI-Voice-2.1) na narração e `pt-BR-AntonioNeural` no Pescador.
  **Voz sintética: avisar na descrição e no Studio ao publicar.**
- Efeitos: SFX Kit (`data/sfx/kit`, CC0). Mar: ruído filtrado gerado em `mix.py`, contínuo e baixo.

## Pedidos do dono incorporados

- Sem a etiqueta "C · Kenney" no canto (ela só existia nos testes de `../arte-3d/`).
- Mar e ondas bem baixinhos por baixo da narração, o tempo todo.

## O que não foi conferido

- Ninguém ouviu as vozes: a pronúncia de "Cena e Economia" e de "Segue" (o Whisper reconheceu "Sena" e "Sede") precisa
  de escuta antes de publicar. Se uma fala mudar, o tempo muda e a imagem precisa ser renderizada de novo.
- 16:9. O Short vertical (9:16) ainda precisa de enquadramento próprio.
