# Série da ilha: abertura, capítulos 3 a 6 e fecho (04/12)

Texto: o de `../storyboard-v2.md`, sem mudança. O capítulo 6, o fecho do longo e os fechos 6.F são rascunho do Claude
(marcados com ✎ no storyboard) e **o dono ainda não os confirmou**.

## Como refazer (na raiz do auto-play, com o `.venv`)

1. `comum/vozes.py <bloco...>`: Azure Speech F0 (idempotente), nivelamento e tempo das palavras (Whisper local).
2. `comum/mix.py <bloco...>`: linha do tempo, boca de quem fala e mixagem (efeitos em `comum/sons.py`).
3. `python3 comum/montar.py <bloco...>`: junta `base.js` + `pecas.js` + `<bloco>.js` + `fim.js` em `../<bloco>/cena.js`.
4. `../<bloco>/render.py quadros nome t1,t2,...` confere parado.
5. `comum/fila.py`: renderiza um bloco por vez, corta os longos e junta `../longo/saida/ilha-longo.mp4`.

Textos, marcas e vozes ficam em `comum/roteiro.py`; a cena de cada bloco, em `comum/<bloco>.js`.

## Vozes (Azure, sintéticas: avisar na descrição e no Studio)

| Quem | Voz |
|---|---|
| Narração | Caio (MAI-Voice-2.1) |
| Pescador (cap. 1) | pt-BR-AntonioNeural |
| Cozinheira (cap. 2) | pt-BR-FranciscaNeural |
| Lenhador (cap. 3) | pt-BR-HumbertoNeural |
| Construtor (cap. 4) | pt-BR-FabioNeural |
| Sapateiro (cap. 5) | pt-BR-DonatoNeural |
| Dono do Cofre (cap. 6) | pt-BR-JulioNeural |

Só o Caio e o Antonio foram escolhidos pelo dono; as outras cinco são escolha do Claude.

## Licenças

Elenco Kenney Mini Characters e cenário Kenney Pirate Kit (CC0, `../arte-3d/FONTES.md`); efeitos do SFX Kit
(`data/sfx/kit`, CC0). Cofre, caderneta, pena, pedra, bolha, sino, placas, conchas, cochicho, passos e mar: feitos aqui
(`Generated`). Dono do Cofre = `character-male-e`; Guardião = `character-male-c`.

## Saídas finais (04/12)

- **Longo:** `../longo/saida/ilha-longo-v2.mp4` (5:24, 1920x1080, −14,1 LUFS). O `ilha-longo.mp4` e o
  `fecho-completo.mp4` são a primeira versão, com a caderneta do fecho errada (360 em vez de 160): não usar.
- **Por capítulo** (`../capN/saida/`): `capN-longo.mp4` e `capN-completo.mp4` (com o fecho do Short). Duração
  completa: cap. 1 54 s, 2 50 s, 3 74 s, 4 51 s, 5 55 s, 6 48 s.

## O que não foi conferido

Ninguém ouviu as vozes nem os efeitos; a imagem foi conferida por quadros parados. O Whisper local não casou
"Segue"/"Cena" em vários fechos e no fim do longo. Tudo em 16:9: os Shorts 9:16 (`docs/forma-do-short.md`) não foram
feitos. Nada foi enviado ao Postiz.

## Correção do capítulo 6 (04/12, antes de postar)

No v2 o Pescador sacava 20 conchas na corrida e logo depois ficava "sem conchas". Agora sacam Sapateiro (60),
Lenhador (60) e Cozinheira (80); o Pescador chega por último e acha o cofre vazio; o Construtor, que deve, fica fora
da fila. Valem `../longo/saida/ilha-longo-v3.mp4`, `../cap6/saida/cap6-completo-v2.mp4` e `cap6-longo-v2.mp4`.
Só o trecho 6.3 foi renderizado de novo e emendado (o áudio não mudou).

## Publicação (04/12, Cena e Economia, tudo privado)

| Vídeo | Arquivo | Horário (Brasília) | postId |
|---|---|---|---|
| Cap. 1 | `cap1-completo.mp4` | 00h20 (PUBLISHED na fila às 16h) | `cmx8dyb1h004fn16tysypju4u` |
| Longo | `ilha-longo-v3.mp4` | 16h45 | `cmx9d38xv004on16t62y1s2vb` |
| Cap. 2 | `cap2-completo.mp4` | 17h20 | `cmx9dmmzt004pn16tbicmthmh` |
| Cap. 3 | `cap3-completo.mp4` | 17h25 | `cmx9dn6p9004qn16tv0fp5azh` |
| Cap. 4 | `cap4-completo.mp4` | 17h30 | `cmx9duooa004rn16tkiliu4op` |
| Cap. 5 | `cap5-completo.mp4` | 17h35 | `cmx9dy6gg004sn16txv5wwhb3` |
| Cap. 6 | `cap6-completo-v2.mp4` | 17h40 | `cmx9dz201004tn16ttjdzjry7` |

Cada pasta tem `upload.json`, `post.json` e `parecer.json`. A abertura e o fecho sozinhos não foram enviados.
