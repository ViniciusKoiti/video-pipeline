# Keynes x Hayek em anime

Short vertical com clipes do Google Flow. São duas versões: a **musical** (49,97 s, letra cantada, música do Suno), nesta
pasta, e a **primeira versão** (35 s, luta com barras de vida e quatro golpes), em `primeira-versao/`.

Aqui fica só o texto (ADR 068). Clipes, imagens, música, vozes e vídeos prontos ficam fora do Git, então a montagem só
roda em quem tem essa mídia nas pastas indicadas abaixo.

## Versão musical

| Arquivo | O que é |
| :--- | :--- |
| `roteiro-musical.md` | ideia, música, letra com tempos previstos e as 25 cenas |
| `suno/letra.md` | letra enviada ao Suno |
| `tempos-versao1.md` | tempos medidos na música escolhida |
| `decisoes.md` | decisões do dono |
| `fontes-descricao.md`, `textos-publicacao.md` | fontes lidas; título, descrição e comentário fixado |
| `des/prod/cortes.py` | o corte: clipe, trecho, velocidade, zoom e altura da letra |
| `des/prod/planos.py` | letra na tela com tempos e cores (`LETRA`) e os planos do rascunho |
| `des/prod/filme.py` | desenha os quadros e a letra |
| `des/prod/efeitos.py` | som dos próprios clipes, nos mesmos trechos do corte |
| `des/prod/picos.py`, `des/prod/clarao.py` | acham o instante de impacto de cada clipe; contam clarões por segundo |

Rodar dentro de `des/`, com os clipes em `prod/clip/p720/` ou `prod/clip/p360/` (o som vem sempre de `p360`) e a música em
`../suno/versao1-rock.wav`. Precisa de `ffmpeg`, Pillow, numpy e da fonte Inter Black (`FONTE_INTER` aponta outro caminho).

`rende.sh <nome>`: renderiza em quatro partes, junta, faz os efeitos e mistura com a música.

```bash
#!/bin/bash
# rende.sh <nome> : renderiza em 4 partes, junta, faz os efeitos e mistura com a musica -> prod/<nome>.mp4
n=$1; N=1199; mkdir -p prod/partes; rm -f prod/partes/$n.*
for k in 0 1 2 3; do a=$((N*k/4)); b=$((N*(k+1)/4)); nice -n 5 python3 prod/filme.py parte $a $b prod/partes/$n.$k.mp4 & done; python3 prod/efeitos.py & wait
for k in 0 1 2 3; do echo "file '$n.$k.mp4'"; done > prod/partes/$n.txt
ffmpeg -v error -y -f concat -safe 0 -i prod/partes/$n.txt -i ../suno/versao1-rock.wav -i prod/efeitos_filme.wav -filter_complex "[1:a]atrim=0:49.958,volume=0.93[m];[2:a]volume=0.38[e];[m][e]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart prod/$n.mp4 && echo RENDE_FIM
```

`entrega.sh <nome>`: versão leve para celular e cópia para a pasta de `SAIDA`.

```bash
#!/bin/bash
n=$1; O=${SAIDA:?defina SAIDA}
ffmpeg -v error -y -i prod/$n.mp4 -c:v libx264 -threads 4 -preset fast -b:v 1330k -maxrate 2200k -bufsize 3500k -profile:v high -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart $O/keynes-hayek-musical-celular.mp4
cp prod/$n.mp4 $O/keynes-hayek-musical-cheio.mp4; cp ../textos-publicacao.md $O/; echo ENTREGA_FIM
```

## Primeira versão

| Arquivo | O que é |
| :--- | :--- |
| `brainstorming-versus-economistas.md` | ideias da série, com o que a conferência cortou; há trechos marcados "de memória" |
| `roteiro-v2.md` | roteiro aprovado |
| `prod/plano.md` | plano de imagem na grade da música |
| `prod/motor.py`, `prod/cenas.py` | motor de montagem e as 19 cenas: **geraram o vídeo entregue** |
| `prod/motor_v3.py`, `prod/cenas_v3.py` | cópia da terceira montagem de **teste**, anterior ao vídeo entregue |
| `prod/textos-youtube.md` | título, descrição e fontes |

O par do vídeo entregue é `cenas.py` + `motor.py`, com `clipes.json`. O par `_v3` foi só teste e lê `clipes_v3.json`.

Rodar dentro de `primeira-versao/`, com os desenhos em `prod/img/`, `prod/cheio/` ou `flow/` e os quadros dos clipes em
`prod/clip/<letra>/`: `python prod/cenas.py folha saida.jpg 1 5 10` ou `python prod/cenas.py bloco saida.mp4 0 840`
(só imagem; o som foi juntado depois, no ffmpeg). O vídeo entregue usou `S=1.5 PRE=medium CRF=16`. `S`, `PRE` e `CRF` vêm do ambiente.

As cenas leem arquivos JSON que o `.gitignore` da pasta deixa de fora; recriar com este conteúdo.

`prod/clipes.json`, do vídeo entregue (cena: pasta do clipe, segundo do clipe, segundo do vídeo, velocidade):

```json
{
  "moeda": ["P", 0.1, 2.5, 1.08],
  "chute": ["B", 1.085, 4.76, 1.0],
  "torneira": ["D", 0.0, 8.75, 0.95],
  "estouro": ["E", 0.1, 12.5, 1.15],
  "cacos": ["S", 0.0, 13.75, 1.15],
  "regador": ["G", 0.72, 20.0, 1.15],
  "tronco": ["H", 0.36, 22.5, 1.5],
  "cipo": ["T", 1.15, 23.75, 0.88],
  "gelo": ["J", 0.9, 18.75, 1.5],
  "largo": ["Q", 1.3, 0.0, 1.0],
  "final_k": ["R", 0.2, 25.0, 1.08],
  "final_h": ["M", 0.2, 25.0, 1.08]
}
```

`prod/clipes_v3.json`, do teste (mesmo formato):

```json
{
  "moeda": ["A", 0.12, 2.5, 1.05],
  "chute": ["B", 1.085, 4.76, 1.0],
  "torneira": ["D", 0.0, 8.75, 0.95],
  "estouro": ["E", 0.1, 12.5, 1.15],
  "cacos": ["F", 0.0, 13.75, 1.15],
  "regador": ["G", 0.72, 20.0, 1.15],
  "tronco": ["H", 0.36, 22.5, 1.5],
  "cipo": ["I", 1.9, 23.75, 0.85],
  "gelo": ["J", 0.9, 18.75, 1.5],
  "largo": ["K", 1.33, 0.0, 1.0],
  "final_k": ["L3", 0.2, 25.0, 1.08],
  "final_h": ["M", 0.2, 25.0, 1.08]
}
```

`prod/nomes.json` (cena: desenho; é o do vídeo entregue, o do teste não foi guardado):

```json
{
  "abre": "h2",
  "moeda": "moeda_n",
  "bolha": "h3",
  "cidade": "cidade",
  "escura": "escura",
  "torneira": "torneira",
  "bolhona": "bolhona",
  "estouro": "estouro",
  "rua": "rua",
  "rua_esc": "rua_esc",
  "rua_gelo": "rua_gelo",
  "obra": "obra",
  "tronco": "tronco",
  "chute": "chute",
  "largo": "largo",
  "largo_esc": "largo_esc",
  "rua_moeda": "rua_moeda",
  "empurrao": "empurrao",
  "cacos": "cacos_n",
  "seco": "seco",
  "ordem": "ordem_n",
  "bolsa_aberta": "bolsa_aberta",
  "bolsa_fechada": "bolsa_fechada",
  "gelo": "gelo",
  "regador": "regador",
  "cipo": "cipo_n",
  "final_k": "final_k_n",
  "final_h": "final_h",
  "final_k_flor": "final_k_flor_n",
  "final_k_boto": "final_k_boto_n",
  "final_h_sem": "final_h_sem",
  "final_h_nada": "final_h_nada",
  "empate": "empate_n",
  "cidade_fim": "cidade_ze2",
  "ze": "ze",
  "apontam": "apontam_n",
  "escura_fechada": "escura",
  "enche": "enche",
  "gente": "gente"
}
```

`prod/pontos.json` (pontos da imagem, de 0 a 1; os dois pares leem):

```json
{
  "FAIXAS": [[[[0.42, 0.33], [1, 0.33], [1, 0.455], [0.42, 0.455]]], [[[0, 0.33], [0.42, 0.33], [0.42, 0.56], [0, 0.56]]], [[[0.36, 0.44], [1, 0.44], [1, 0.6], [0.36, 0.6]]], [[[0.56, 0.59], [1, 0.59], [1, 0.79], [0.56, 0.79]]], [[[0, 0.55], [0.565, 0.55], [0.565, 0.79], [0, 0.79]]]],
  "MOEDA_CHAO": [0.5, 0.8],
  "BANCO": [0.555, 0.492],
  "BIGODE": [0.527, 0.457],
  "FLOR": [0.4, 0.4],
  "VELA": [0.405, 0.705],
  "GELO": [0.66, 0.19]
}
```
