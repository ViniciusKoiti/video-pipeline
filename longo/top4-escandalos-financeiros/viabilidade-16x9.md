# Viabilidade: refazer os episódios em 16:9 (1920×1080)

Avaliação só de leitura (2026-12-21). Nada foi renderizado, alterado, publicado ou agendado. Números marcados com "estimativa" não foram medidos.

## 1. 123 Milhas (ep. 3), referência

| Item | Achado |
| :--- | :--- |
| Resolução aceita | Sim, já existe. `final-16x9.mp4` é 1920×1080, 152 s, com áudio. |
| Pontos fixos para 9:16 | Poucos e isolados em arquivos de quadro: `quadro916.py` (W,H=1080×1920, `SAFE`, `CAPTION_TOP=1230`) e `renderizar916.py` (`Studio(..., fit_height=False, zoom=0.8)`). `cenas.py` não tem câmera fixa (0 chamadas `cam(s`) e é compartilhado entre os dois formatos. |
| Script para 16:9 | `renderizar169.py` + `quadro169.py`. Uso: `python renderizar169.py saida.mp4 [--fps 24 --start --end]`. O áudio vem do `mixar.py`, que é igual nos dois formatos. A ordem foi 16:9 primeiro, 9:16 depois (os arquivos `…916` são a adaptação). |
| Tempo de render | Registro: ~17 min para 152 s em 1080×1920 (`entrega/ENTREGA.md`). 1920×1080 tem os mesmos 2,07 MP, então espera-se o mesmo. Não há log do render 16:9. |
| Risco | O `final-16x9.mp4` é de 21/12 00:30, anterior às mudanças de `letreiros.py` e `quadro916.py` (11:53). Pode não ter os ajustes de letreiro. Conferir antes de reaproveitar. |

## 2. Banco Panamericano (ep. 5)

| Item | Achado |
| :--- | :--- |
| Resolução aceita | O motor sim: `Studio(w, h, fit_height=True)` é o padrão e mantém a altura de 16:9 (`estudio.py:116-119`). O `renderizar5.py` fixa 9:16: `Studio(W, H, fit_height=False, zoom=1.12)`, `shift=(-45,-120)` e `safe=(40,395,XR,1900)`. |
| Pontos fixos para 9:16 | ~12 em `quadro5.py`: `W,H=1080,1920`, `XR=907`, HUD `y 270–383`, `CAP_Y0/1`, dois blocos HUD em x=40/468/478, selo em y=398, legenda em 860 px de largura. Mais `renderizar5.py` (3 valores) e `estudio.py` (`shift`/`safe`). Em `cenas5.py` (534 linhas): 18 chamadas `cam(s, alvo, raio)` com raio escolhido para portrait, mais posições de prédios, fila e figurantes pensadas para o corte estreito. |
| Script para 16:9 | Não existe. Dá para copiar o molde do 123 Milhas: criar `quadro5_169.py` e `renderizar5_169.py` com `fit_height=True`, zoom 1.0, sem `shift`. `cenas5.py` roda sem mudança, mas as 18 câmeras precisam de revisão. |
| Tempo de render | Medido em `/tmp/ep5-render*.log`, 126 s de vídeo em 1080×1920: 360 s, 376 s e 336 s (máquina livre), e 1007 s com a máquina carregada. 16:9 deve ficar igual: 6 a 17 min por render. |
| Risco | Médio. A ação do ep. 5 foi enquadrada na zona segura do Reels, então em 16:9 sobra espaço lateral. Os 18 planos e o HUD (ROMBO REAL, FGC NO MASTER) precisam de quadro de prova e de olho humano. Um selo 'COMPARAÇÃO 2010 × 2025' e os letreiros 3D passam pelo ajuste de `letreiros.py`, que usa `safe`. |

## 3. Banco Master (ep. 1), pasta `short-v1/`

| Item | Achado |
| :--- | :--- |
| Resolução aceita | Não por parâmetro. `cena.js:10` `const L = 1080, A = 1920`; `setSize(L, A)` (l. 113); `PerspectiveCamera(44, L/A)` (l. 122); canvas 2D e de blur com `L`×`A` (l. 183, 185). Trocar as constantes funciona, mas muda o enquadramento (ver risco). |
| Pontos fixos para 9:16 | ~30. 23 usos de `L`/`A` em `cena.js` e coordenadas soltas de HUD e legenda: y=1372/1355 (selo), 1454/1478 (rodapé), 1215, 420, 600, 760 (◀◀), vinheta em `A*0.46`. Os cenários (`cenas-hook/meio/fim.js`, 1 281 linhas, 53 `placa(`) são montados com largura de portrait. Há 33 planos de câmera (`plano(...)`, l. 148-179), todos com FOV vertical 44°. |
| Script para 16:9 | Não existe. O `render.py` (Chrome do Windows pela GPU, quadros por loopback) lê a resolução da página; não há flag. |
| Tempo de render | Medido em `saida/render-v1.log`: 3 883 quadros a 30 fps em 7 partes, soma 596 s (~10 min), 129,4 s de vídeo. |
| Risco | Alto. Com o FOV vertical de 44° mantido, a largura vista cresce ~3,2×: aparecem as bordas dos cenários (cofre, rua, aeroporto, caixa-forte etc.), que não foram construídos para isso. Manter o FOV horizontal faria cortar topo e base. Os 33 planos e os cenários precisam de refazer, não só de ajuste. |

## 4. Americanas

Vídeo final: `/home/viniciusk/projetos/auto-play/renders/americanas-3d-122s/americanas-v6-cortes.mp4` (1080×1920, 106,8 s). Pipeline em `americanas-3d-122s/data/episodes/3d/americanas-122s/`.

| Item | Achado |
| :--- | :--- |
| Resolução aceita | Não por parâmetro. `cena.js:5-6` `W=1080, H=1920`; `finalizar.py:67` falha se o MP4 não for 1080×1920. A câmera é ortográfica pela largura (`view()`, l. 186-199): `top = (width/2)*H/W`, então o aspecto sai do `W`/`H`. |
| Pontos fixos para 9:16 | ~25. Título e textos em canvas 2D com coordenadas absolutas (ex.: `xx=85, yy=324` em `title()`), ~12 chamadas de `fillText`/`fillRect`/`roundRect`, fundo radial em 278/600/570/990, `shadow.camera` -8..8/9..-8. Cada plano passa `width` próprio em `view([x,y,z,width,yaw,pitch])`. Cenários: `cenarios.js` (572 linhas), `objetos.js` (407). |
| Script para 16:9 | Não existe. `render_gpu.py` (Chrome do Windows) e `render.py` (Playwright) usam o `W`/`H` do `cena.js`. |
| Tempo de render | Registro na v4: ~7 min úteis para 2 787 quadros a 24 fps, mais ~8 min perdidos em falhas da GPU do Chrome (memória livre baixa). Os logs `saida/render-0*.log` mostram ~0,12 s por quadro em partes de 456. |
| Risco | Médio a alto. A ortográfica facilita (trocar para `width` maior e `H=1080`), mas cada plano foi composto para uma coluna estreita; em 16:9 sobra largura vazia ou o corte passa a mostrar partes que não existem. Os textos de rodapé também mudam de área segura. |

## Conclusão

- **Renders finais:** 3 novos (Panamericano, Master, Americanas); o 123 Milhas já tem versão 16:9, a conferir. Contando 2 a 3 rodadas de prova por episódio, ~8 a 12 renders no total, entre prova curta e completa.
- **Horas (estimativa):** máquina, 6 a 17 min por render completo; ~1,5 a 2 h só de render com provas. Trabalho de revisão e ajuste: Panamericano 1,5 a 2 h, Americanas 2 a 4 h, Master 3 a 5 h, mais 0,5 h para conferir o 123 Milhas. **Total: cerca de 7 a 11 h.**
- **Dá para fazer sem reescrever o layout?** Só o Panamericano e o 123 Milhas, porque o motor (`fit_height`) já aceita 16:9 e o que muda é o arquivo de quadro/HUD. Master e Americanas não: precisam de novo enquadramento dos planos (e, no Master, dos cenários), o que é reescrever o layout, não só trocar uma constante.
- **Atenção:** os quatro são Shorts de ~2 min (107 a 152 s). Em 16:9 o conteúdo continua com 2 min cada; um longo de 4 episódios fecha em ~8 a 9 min. Cada versão 16:9 nova precisa de revisão humana de imagem e texto (gate 4 e conferência de letreiros) e de nova decisão do dono; a voz e o áudio podem ser reaproveitados, sem refazer a trilha.

## Não consegui verificar

- Nenhum quadro 16:9 foi renderizado: o risco de borda vazia (Master) e de corte (Americanas) é leitura de código, não prova visual.
- Não achei log do render 16:9 do 123 Milhas nem o comando exato que gerou `final-16x9.mp4`; o `renderizar169.py` é o candidato pela data e pelo conteúdo.
- Como `americanas-v6-cortes.mp4` foi cortado (a pasta `saida/v6` não está no workspace) e quantos planos a Americanas tem.
- Tempos de render 16:9 são estimativas por equivalência de pixels (2,07 MP nos dois formatos); a GPU do Chrome no Windows falhou algumas vezes na Americanas.
- As horas de trabalho humano/agente são estimativa minha, sem medição.
