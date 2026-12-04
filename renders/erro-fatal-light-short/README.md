# Piloto: bonecos do Short `erro-fatal-light-short-pt`

Camada de bonecos vetoriais desenhados em código para ficar por cima do vídeo do kit: 1080×1920, 30 fps, 978 quadros (32,6 s), fundo transparente. Os bonecos são de *Death Note* por decisão de risco do dono (`data/episodes/erro-fatal-light-short-pt/decisoes.md`, 2026-11-18): formas próprias, sem decalque e sem a letra "L" gótica. O dono aprovou os 8 quadros em 2026-11-18, pediu dois ajustes (L maior na cena 3; braço da caneta mais curto na pose confiante) e autorizou o render da camada. Isso não é aprovação de gate e não autoriza publicação. A direção cena a cena está em `data/episodes/erro-fatal-light-short-pt/direcao-animacao.md`.

## Versões e deixas

As cenas e as deixas (balão, raiva, rabisco, dedo em Kanto, choque, pá, afundar, sorriso, seta) vêm de `video/src/previews/erro-fatal-light-short/deixas.json`. Esse arquivo é gerado por `deixas.mjs` a partir de `content.voz.json` (duração das cenas) e `palavras.words.json` (Whisper) da pasta do episódio. Quando a voz mudar, basta rodar o gerador de novo, sem mexer no código. O `check.mjs` acusa se o `deixas.json` estiver velho. O apelido da pasta (`caio`) separa as saídas: os quadros vão para `caio/`, e o vídeo é `camada-bonecos-caio-4444.mov`.

| Versão | Duração | Pasta do episódio | Quadros | Camada |
|---|---|---|---|---|
| Voz clonada (v1–v3) | 32,6 s, 978 quadros | `erro-fatal-light-short-pt` | raiz desta pasta | `camada-bonecos-4444.mov` |
| Voz do Caio (Azure) | 38,7 s, 1161 quadros | `erro-fatal-light-short-caio-pt` | `caio/` | `camada-bonecos-caio-4444.mov` |

Render da versão Caio (2026-11-18), depois que o vídeo do kit terminou (`kit-pronto.txt`), com sonda de CPU de 0,068 s: `camada-bonecos-caio-4444.mov`, ProRes 4444, 1080×1920, 30 fps, 1161 quadros, 38,7 s, 417 MB, feito em 8 min 33 s. O ffprobe lê `yuva444p12le`. Conferi o alfa em 6 quadros: o canto fica em 0, e de 73% a 93% da tela é transparente.

Separação genérico × Death Note: o esqueleto, o rosto paramétrico, os membros, o ciclo de cavar, o buraco, a pá, a escada, o risco de giz e o leitor de deixas estão em `video/src/previews/erro-fatal-light-short/rig/`. Cabelo, roupa, cores, olheiras, caderno, lupa e as expressões de cada personagem ficam na pele (`puppets.tsx`, `face.tsx`). Os 8 quadros da versão Caio, refeitos depois da separação, são idênticos pixel a pixel aos de antes.

Mudanças da versão Caio, além dos tempos:
- TV a 0,86, ocupando y 625–1206, centrada em x 561, abaixo do título de duas linhas.
- L da cena 3 30 px mais alto, acima da lista SUSPEITOS (y 1250–1520).
- Cena 5: o Light fica parado no buraco, com a pá fincada, até "cava"; só então cava e afunda até sumir em "fundo".

## Arquivos (versão de 32,6 s; a do Caio repete a mesma estrutura em `caio/`)

- `quadro-01-tv-ao-vivo.png` (3,2 s), `quadro-02-light-confiante.png` (5,5 s), `quadro-03-light-raiva-riscando.png` (7,3 s), `quadro-04-l-aponta-kanto.png` (14,6 s), `quadro-05-close-raiva.png` (18,6 s), `quadro-06-close-choque.png` (20,3 s), `quadro-07-buraco.png` (23,3 s) e `quadro-08-l-lupa-seta.png` (31,8 s): os quadros com o fundo da prévia (escuro e, no 4, o mapa do kit com o mesmo push_in). As linhas tracejadas marcam as faixas do kit: cinza para título e listas, âmbar para a barra RAIVA e a lista de erros, que saíram do centro.
- `folha-8-quadros.jpg`: os 8 quadros juntos, numerados. Os quadros 2, 3 e 4 foram refeitos depois dos ajustes; o 3 também, porque o braço da caneta mudou.
- `camada-bonecos-4444.mov`: a camada inteira, ProRes 4444 com alfa (`yuva444p10le`). O arquivo não está no `.gitignore` e é grande demais para o pre-commit (limite de 50 MB): não versionar.
- `alfa/alfa-*.png`: os mesmos quadros, transparentes (como a camada sai).
- `verificacao.json`: a caixa real do que foi desenhado em cada quadro (alfa > 16, pelo `bbox` do ffmpeg) e o confronto com as faixas do kit e a área segura do Shorts.

## Gerar os quadros

Na pasta `video/`, sem instalar nada. Antes, na raiz, rode `uv run --no-sync python -c "from app.pipeline.bench import cpu_probe; print(cpu_probe())"` (acima de 0,3 s, não renderize).

```sh
node src/previews/erro-fatal-light-short/deixas.mjs ../data/episodes/erro-fatal-light-short-caio-pt   # deixas da voz
node src/previews/erro-fatal-light-short/check.mjs                 # confere tempos, poses, alcance, faixas e contraste
node src/previews/erro-fatal-light-short/render.mjs --stills       # 8 quadros + folha + alfa + verificacao.json (~45 s)
node src/previews/erro-fatal-light-short/render.mjs --frames 300,594 --out /tmp/x   # quadros soltos de conferência
```

O script usa um único processo e o Chromium que já está em cache em `data/episodes/banco-digital-dinheiro-pt/kit/.remotion/`. Ele não baixa nada.

## Exportar a camada com alfa (feito com `--prores` em 2026-11-18, com autorização do dono)

```sh
node src/previews/erro-fatal-light-short/render.mjs --prores   # camada-bonecos-4444.mov: ProRes 4444, yuva444p10le
node src/previews/erro-fatal-light-short/render.mjs --webm     # camada-bonecos-alfa.webm: VP9, yuva420p
```

Os dois saem com quadros em PNG, `concurrency: 1` e sem áudio.

Render de 2026-11-18 (sonda de CPU 0,055 s, nenhum outro render ativo): `camada-bonecos-4444.mov`, ProRes 4444, 1080×1920, 30 fps, 978 quadros, 32,6 s, 372 MB, sem áudio, feito em 4 min 29 s. O ffprobe lê `yuva444p12le`, porque o decodificador ProRes sobe a profundidade; o arquivo foi gravado em `yuva444p10le`. O alfa foi conferido em 5 quadros (0,5; 7,3; 14,6; 23,3 e 31,8 s): canto com alfa 0, de 82% a 93% da tela transparente e só o boneco opaco. Para montar sobre o Short (o quadro 0 da camada é o 0,0 s do Short):

```sh
ffmpeg -i short-light-v2.mp4 -i camada-bonecos-4444.mov \
  -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p" -map 0:a -c:a copy -c:v libx264 -crf 18 composto.mp4
# WebM: ponha -c:v libvpx-vp9 antes de -i camada-bonecos-alfa.webm, senão o ffmpeg descarta o alfa.
```

## Conferência dos traços (tabela do dono)

| Item | Quadros |
|---|---|
| Light: tronco oval de terno escuro e gravata vermelha em bloco | 2, 3, 5, 6, 7 |
| Light: braços em traço preto fino; pernas em traço preto com a calça do terno por dentro | 2, 3 (só braços em 7) |
| Light: cabelo castanho espetado, franja caindo na testa | 2, 3, 5, 6, 7 |
| Light: caderno preto e caneta na mão | 2 (caneta erguida, caderno aberto), 3 (riscando) |
| Light confiante (meio sorriso) | 2 |
| Light com raiva (sobrancelha baixa e olho cerrado) | 3, 5, 7 |
| Light em choque (olho arregalado) | 6 |
| L: tronco oval de camiseta branca larga e calça azul | 4, 8 |
| L: postura curvada ou agachado | 4 (agachado, inclinado), 8 (de pé, inclinado) |
| L: cabelo preto bagunçado | 4, 8 |
| L: olheiras escuras sob olhos grandes e neutros | 4, 8 |
| L analítico (olhar fixo) | 4 (olhando Kanto, polegar no lábio) |
| L vitorioso discreto (canto da boca erguido) | 8 |
| L aponta / L com lupa | 4 / 8 |
| Apresentador: busto oval na TV, terno cinza e gravata | 1 |
| Apresentador: microfone de lapela e selo "AO VIVO" no canto da tela | 1 |
| Apresentador sério e desafiador, boca aberta falando, com onda sonora | 1 |
| Balão "KIRA SERÁ PRESO" (a partir de 2,2 s) e estática | 1 (estática cheia só até 0,33 s; depois fica leve) |
| Seta pulsando para baixo (a partir de 31,2 s) | 8 |
| Sem a letra "L" gótica | todos |

## Faixas da tela (px; caixa real do alfa)

| Cena | Boneco | Faixa |
|---|---|---|
| 1 | TV com o balão | x 182–940, y 530–1206 |
| 2 | Light de corpo inteiro | x 323–758, y 493–1181 |
| 3 | L agachado à esquerda, sobre o Mar do Japão, apontando para dentro de Kanto | x 116–722, y 715–1270 |
| 4 | Close do Light (degradê a partir de y 1150) | x 139–944, y 364–1259 |
| 5 | Buraco, Light e monte de terra | x 141–940, y 670–1234 |
| 6 | L com lupa (x 170–793, y 593–1250) e a seta (y 1270–1471) | x 170–793, y 593–1471 |

Faixas do kit combinadas: título no topo (até y 520) nas cenas 1, 3, 5 e 6; lista SUSPEITOS no rodapé (y 1250–1420) nas cenas 1 e 2 e logo abaixo do título (y 520–700) na cena 3; barra RAIVA em y 300–420 na cena 2; lista de erros em y 1300–1460 nas cenas 4 e 5. Nenhuma caixa entra nessas faixas.

## Limites observados

- Cena 3: para crescer (escala 1,0, antes 0,62), o L mudou de lado. À direita, Kanto e os botões do Shorts (x > 930) só deixam cerca de 170 px de largura. Agora ele entra pela esquerda, fica sobre o Mar do Japão e cobre parte do oeste de Honshu, mas não toca Kanto. Aponta com o braço quase esticado, e a ponta do dedo entra em Kanto.
- A boca do apresentador abre e fecha num ciclo próprio, sem sincronia com a voz.
- Cena 2: os braços do Light ficaram mais curtos (104 + 100 px locais). Por isso o caderno passou um pouco para a esquerda do corpo (o lado da caneta), sem cobrir a gravata.
- A seta é genérica, como foi pedido; não mira o "vídeo relacionado".
- `check.mjs` e `verificacao.json` conferem geometria e tempo, não a qualidade do desenho; isso depende do olhar do dono nos 8 quadros.
