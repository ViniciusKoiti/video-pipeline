# Teste de personagem a partir de imagem (03/12)

Entrada principal: `renders/causo-onca-teste/modelos3d/conceitos-v3/peao-s1002.png` (SDXL base, gerado em 03/12; se
entrar num vídeo, registrar como `Generated` com modelo, prompt e seed). Tudo no CPU, sem custo.

## 1. Recorte em cena 3D (2,5D)

- `saida/v1.mp4` (5,3 s, 1080x1920) e `saida/close.png`. Render: 160 quadros em 194 s (1,2 s/quadro).
- Praia em three.js; o desenho é deformado em malha (cabeça, sobrancelhas, respiração); pálpebra e queixo são
  desenhados na textura. Braços parados.
- Completado por mim: copa do chapéu (cortada no original), um trecho da calça e a fresta entre o braço e o macacão.
- Voz de rascunho: Kokoro local (`pm_alex`), não é o Caio.
- Refazer: `preparar.py` (venv do teste) → `falar.py` → `render.py video v2`.
- Os pontos de olho, boca e cabeça são marcados à mão para esta imagem: cada personagem novo precisa dos seus.

## 2. TripoSR (imagem → malha)

- `saida/triposr/s1002.glb` e `s1000.glb` (corpo inteiro, `conceitos-v1`); `folha-2.jpg` e `giro-2.mp4`.
  (`folha.jpg` e `giro.mp4` são a primeira passada, com os modelos virados de costas.)
- CPU: carga do modelo 510 s na primeira vez (com o download); cada personagem 74 a 89 s; pico de 3,5 GB.
- Resultado: rosto destruído nos dois; no `s1002`, costas lisas e marrons e base cortada. O corpo do `s1000` se lê de
  longe. Sem esqueleto.
- Ambiente em `data/cache/teste-personagem/` (fora do Git): `venv`, `venv-triposr`, `triposr-repo` (MIT), pesos em
  `hf/`. `torchmcubes` trocado por PyMCubes (`calco/torchmcubes.py`).
