# Série da ilha: seis Shorts 9:16 (04/12)

Pedido do dono: verticais, mais animados, acelerados e com menos silêncio.

## Saídas (1080x1920, 30 fps, perto de −15,5 LUFS)

| Short | Arquivo | Duração (16:9 → 9:16) | Voz | Palavras/s |
|---|---|---|---|---|
| 1. O sapato | `cap1/saida/cap1-short.mp4` | 54,0 → 37,2 s | 1,22x | 3,12 |
| 2. Todo mundo rico | `cap2/saida/cap2-short.mp4` | 50,4 → 36,3 s | 1,19x | 3,20 |
| 3. A caderneta | `cap3/saida/cap3-short.mp4` | 73,6 → 49,7 s | 1,22x | 2,68 |
| 4. A pedra brilhante | `cap4/saida/cap4-short.mp4` | 50,9 → 36,1 s | 1,22x | 3,05 |
| 5. Os juros | `cap5/saida/cap5-short.mp4` | 55,4 → 38,6 s | 1,22x | 3,03 |
| 6. A corrida ao cofre | `cap6/saida/cap6-short.mp4` | 48,4 → 31,8 s | 1,22x | 3,18 |

## Como refazer (na raiz do auto-play, com o `.venv`)

1. `shorts/fazer.py 1 2 3 4 5 6`: cena vertical (`vertical.js` + `enquadres.py` sobre `../capN/cena.js`), pausas
   encurtadas, voz acelerada (`atempo`), mapa de tempo (`capN/mapa.json`) e som.
2. `shorts/render.py quadros N nome [t1,t2,...]` confere parado.
3. `shorts/fila.py` renderiza os seis (cerca de 3 h).

## Som e licenças

Trilha "Happy Tails" (`ytal-happy-tails`, Biblioteca de Áudio do YouTube: **só no YouTube**), 19 dB abaixo da voz;
**falta a aprovação do dono**. Vozes sintéticas do Azure: avisar na descrição e no Studio. Kenney e SFX Kit (CC0).

## Não conferido

Ninguém assistiu em movimento nem ouviu. Quadros parados mostram selos de conchas encostados em alguns instantes
(ofertas no cap. 2, vendas no cap. 4).

## Publicação (Cena e Economia, **privados**, PUBLISHED na fila do Postiz às 22h34 de 04/12)

| Short | Horário | postId |
|---|---|---|
| 1 | 22:05 | `cmx9ot79x0051n16tww5jodvp` |
| 2 | 22:10 | `cmx9pdcd80052n16t2hjc02r9` |
| 3 | 22:15 | `cmx9popa50053n16t1ohnqm2u` |
| 4 | 22:20 | `cmx9pptwz0054n16t3s8gssed` |
| 5 | 22:25 | `cmx9pqnk50055n16ti5g2owdp` |
| 6 | 22:30 | `cmx9ps3dx0056n16tcnkvst6n` |

Cada `capN/` tem upload.json, post.json e parecer.json (dúvida cega: "segue" nos seis). Antes de tornar públicos:
link do longo na descrição (e longo público), marcar conteúdo sintético, confirmar "não é para crianças", decidir se
os capítulos 16:9 saem do canal (mesmo conteúdo três vezes).
