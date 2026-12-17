# Resultado do piloto riggado (2026-12-17)

Saídas (fora do Git, em `short-v1/saida/` e `onca-v1/saida/`):
- `short-v1/saida/v2.mp4`: 8 s, 1080x1920, 30 fps, fala a −14,2 LUFS e pico −1,5 dBFS (humano pronto);
- `short-v1/saida/v1-kenney.mp4`: a mesma cena com o boneco Kenney do rodízio, sem boca (base da comparação);
- `short-v1/saida/comparacao-kenney-x-mpfb.jpg`: três quadros iguais (andando, gesto em "fixo", falando), Kenney em
  cima e o humano embaixo;
- `onca-v1/saida/onca-v1.mp4`: 2,5 s da onça correndo.

## Tempo por quadro (Chromium sem GPU, 1080x1920, sombra PCFSoft)

A máquina estava ocupada por outros processos (carga média de 9 a 18; a sonda de CPU ficou entre 0,06 e 0,12 s,
abaixo do limite de 0,3 s). Por isso a medida alternou os dois atores, com os mesmos 30 quadros espalhados pelos 8 s:

| Medida | Humano (mpfb) | Kenney | Razão |
| :--- | ---: | ---: | ---: |
| 30 quadros, rodada 1 | 0,905 s | 0,720 s | 1,26× |
| 30 quadros, rodada 2 | 1,284 s | 0,813 s | 1,58× |
| vídeo inteiro (240 quadros) | 1,383 s (v1) / 1,113 s (v2) | 0,690 s | ~1,6–2,0× |
| humano sem sombra dos atores | 1,174 s | — | — |

Referências: teste-3d 1,05 s (cena simples), vila dos pães 0,79 s, pagar à vista 1,59 s, rodízio 1,71 s
(`rodizio-short-pt/short-v1/saida/render-v2.log`). O humano custa ~1,5× o Kenney na mesma cena, e a cena com ele
(1,1–1,3 s) fica dentro da faixa dos Shorts atuais. A sombra dos atores pesa pouco; o custo está na passada principal
(PBR e pele de ~83 mil triângulos por ator, dois atores). A onça (984 triângulos) sai a 0,25 s por quadro.

## O que funcionou

- **Licenças:** `mpfb.glb` CC0 (README do TalkingHead), UAL Standard CC0 (zip, itch e site), e a pantera **não**: o Poly Pizza
  a rotula como CC-BY 3.0, mas a licença do autor é CC BY-NC-SA 3.0 (github.com/dataarts/3-dreams-of-black,
  `deploy/files/models/LICENSE.txt`). O vídeo da onça é só teste interno e não pode ir para o canal (correção de 2026-12-17).
  Tudo baixado sem login (o itch dá o zip grátis com um POST anônimo). Registro em `FONTES.md`.
- **O que o mpfb traz:** esqueleto com nomes Mixamo sem prefixo (67 ossos, inclusive mandíbula, olhos e rabo de
  cavalo), 52 formas ARKit e 14 visemas Oculus (`viseme_PP`…`viseme_U`; não há `viseme_sil`, que é o neutro). As formas
  vêm repartidas em seis malhas (corpo, sobrancelha, cílios, dentes, língua, olhos): o rosto aplica cada peso em todas.
- **Retarget:** os nomes não batem (UAL usa `pelvis`, `spine_01`, `upperarm_l`) e as poses de repouso diferem (UAL em
  T, mpfb em A). Saiu num script de Blender de 260 linhas (`short-v1/converter_blender.py`) que funcionou na
  primeira execução e roda em 24 s, sem ajuste à mão por clipe: mapa de 52 ossos, alinhamento de direção dos membros
  e cópia da rotação no mundo. O retarget em si levou pouco; o trabalho veio depois, corrigindo a pose de jogo dos
  clipes no navegador (dedos e pernas).
- **Pé no chão andando:** o tempo do clipe segue a distância (1,35 m por ciclo, medido na versão com root motion).
  Medido no osso do dedo: o pé de apoio desliza a 0,07 m/s de mediana com o corpo a 1,01 m/s; os picos são só o
  instante do toque.
- **Boca pt-BR:** os visemas saem do módulo do TalkingHead a partir dos tempos de palavra. Conferido quadro a quadro:
  boca fecha no P de "paga" e "preço" e no M de "come", lábio de baixo nos dentes no F de "fixo", "O" arredondado,
  boca neutra na pausa. Precisou de dois ajustes: o Whisper cola a pausa depois de "fixo," no "e" (corrigido pela
  energia da voz em `preparar.py`) e o "a" abria pouco (reforço de `jawOpen`).
- **Rosto vivo por t:** piscar, sobrancelha em "fixo", olhos e cabeça rumo à câmera, aceno em "aguenta", sorriso no fim.
- **Clone ao fundo:** `SkeletonUtils.clone` com os mesmos clipes e outra roupa, sem custo de carga extra.
- **Determinismo:** o mesmo quadro renderizado duas vezes, com o GLB regenerado, dá SSIM 1,0.

## O que não funcionou ou ficou pela metade

- **Parada:** na mistura andar → parado (0,8 s), o pé escorrega de 0,1 a 0,3 m/s. Resolver pede IK de pé ou um
  clipe de parada (a versão Standard da UAL não tem).
- **Clipes da UAL são de jogo:** o idle tem punho fechado e pernas abertas, o `interact` é "apertar botão". Corrigi
  por cima (dedos relaxados, pernas fechadas 8°), mas o gesto ainda parece mais "alcançar" que "explicar". Para
  atuação de verdade faltam clipes de conversa (Mixamo, que exige conta e ADR, ou captura).
- **Personagem errado para a voz:** o `mpfb.glb` é uma mulher jovem e a fala reaproveitada é do Caio.
- **Roupa:** a camiseta traz o logo do MakeHuman (coberto no shader), a pele furava a gola (resolvido inflando a roupa
  8 mm; sobra um ponto de poucos pixels num quadro) e ela é descalça (sapato pintado por altura).
- **Onça:** os dois felinos do Poly Pizza são a mesma malha e só têm corrida (0,46 s, 12 formas, sem esqueleto). Não
  há andar nem ataque. Pintada de onça no shader, a corrida ficou boa; para andar, esse ativo não serve.

## Achados de ambiente (valem para todos os Shorts 3D)

- O `render.py` antigo só mostrava `console.error`; mostrar os warnings revelou o defeito abaixo.
- **O `/tmp` está 100% cheio** (3,4 GB em `/tmp/claude-1000` e pacotes do Remotion, de outras sessões; não apaguei
  nada que não fosse meu). Como o Playwright passa `--disable-dev-shm-usage`, o Chrome põe a memória compartilhada no
  `/tmp`; com ele cheio, depois de ~4 MB de textura nenhum shader compila mais ("VALIDATE_STATUS false", log vazio).
  Os Shorts com texturas pequenas passam por sorte. O `render.py` do piloto contorna com
  `ignore_default_args=["--disable-dev-shm-usage"]` (usa o `/dev/shm`, com 5,9 GB livres) e quadros temporários em
  `saida/`. Os outros `render.py` (rodízio e cópias) guardam os quadros num `TemporaryDirectory()` do `/tmp` e podem
  falhar do mesmo jeito.

## Para virar formato de produção

1. Personagem certo: gerar no MPFB (homem, mulher, idades, roupas CC0) exige instalar a extensão MPFB no Blender;
   ou Rocketbox (MIT, re-rig). Os dois pedem ADR de licença (MIT) ou só registro (CC0).
2. Clipes de atuação: Mixamo (conta Adobe + ADR) ou captura; a UAL serve para locomoção.
3. Pé: IK de dois ossos para travar o pé na parada (a onça procedural já tem `ik2`).
4. Levar `ator.js` (carga, mistura por t, passada, clone, rosto, visemas) para um módulo comum e o conversor para um
   comando, e corrigir o `/tmp` nos `render.py` de todos os Shorts.
