# Teste 3D lado a lado — 2026-11-26

Mesma cena (`cena.json`, 10 s, 1080x1920, 30 fps, modelos CC0 da Kenney em `assets/`) por dois caminhos:

| | three.js | Blender Cycles |
|---|---|---|
| Onde | máquina do dono, CPU (Chromium sem GPU, SwiftShader) | Modal, GPU L4 |
| Render de 300 quadros | 316 s (1,05 s/quadro) | 1.270 s (4,2 s/quadro), 32 amostras + denoise |
| Custo | US$ 0 | ~US$ 0,28 de GPU (o mês subiu de 5,14 para 5,62 com prévias e montagem da imagem); cobrado US$ 0, coberto pelos créditos |
| Visual | cores vivas, céu azul, fogo forte; sombra mais dura | sombra suave e luz mais "de render"; cores lavadas pelo AgX (céu cinza, fogo pálido), faixa escura na quina da casa |

Arquivos: `saida/three.mp4`, `saida/blender.mp4`, `saida/lado-a-lado.mp4`; tempos em `saida/*-tempo.json`.
Código: `three/cena.js` + `three/render.py`; `blender/cena_blender.py` + `blender/modal_blender.py`.

Leitura: o ajuste de cor do Blender ficou ruim nesta rodada (AgX); dá para corrigir (Standard + sol e céu mais fortes)
com uma prévia de 4 quadros (~US$ 0,01). Mesmo assim o three.js já entrega o estilo low-poly da referência, de graça e
4x mais rápido por quadro. Ressalvas do teste: personagem com roupa moderna (Mini Characters), corte de animação sem
transição, câmera deixa o personagem na borda no início.

## Rodada 2 do Blender (cor corrigida, prévia de 2 quadros, ~US$ 0,003)

Causa do visual lavado: configuração (AgX dessatura e estoura o fogo; o mesmo céu iluminava e aparecia ao fundo;
ambiente forte demais para o sol). Correção: Standard, céu visível separado da luz do céu (Light Path "Is Camera Ray"),
sol ×1,9, ambiente 0,45, emissão do fogo 1,6. Resultado em `saida/comparacao-quadro-261-cor-corrigida.jpg`: céu azul,
cores vivas, sombra suave e o fogo iluminando o telhado. Ainda sobram: mancha de luz na terra (círculo em n-gon), quina
escura entre telhado e parede, chão um pouco estourado. O vídeo completo não foi refeito com a cor nova.

## Rodada de acabamento no three.js (prévias de quadros soltos, CPU local)

Efeitos na camada `acabamento` do `cena.json`: sombra macia (VSM), brilho no fogo (bloom com o fogo em HDR), luz do fogo
×2,5, tom "neutro" (Khronos PBR Neutral, preserva o azul do céu), exposição 1,15 e oclusão de ambiente (GTAO, meia
resolução). Comparação em `saida/acabamento-comparacao.jpg` (da esquerda: three.js original; com tudo; sem a oclusão;
Blender corrigido).

Custo por quadro (média dos quadros 230 e 261, SwiftShader): original ~1,05 s; tudo ligado ~5,7 s; sem oclusão ~2,4 s;
só sombra macia ~1,2 s. A oclusão sozinha soma ~3,3 s por quadro. Configuração adotada: tudo menos a oclusão
(`ao_desligado` guarda os parâmetros). 1ª tentativa descartada: bloom forte + ACES lavaram céu e fogo.
