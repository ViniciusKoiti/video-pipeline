# 070 — O clipe do kit que toca como B-roll de um longo vira `vp kit`

- **Status:** proposta; o dono pediu a abstração em 2026-12-11 e o merge deste PR confirma o contrato.
- **Data:** 2026-12-11
- **Relaciona-se com:** ADR 011 (a mídia fica por baixo dos painéis), ADR 031 (B-roll continua de onde parou),
  ADR 062 (reconhecedor local), ADR 066 e 069 (script de episódio que se repete vira comando),
  `docs/analise-scripts-de-producao-2026-12-05.md`.

## Contexto

O longo da capivara (`banco-digital-dinheiro-pt`, `trabuco-fazenda-dinheiro-pt` e o episódio em produção em
2026-12) leva um clipe único do `motion-video` do kit, uma cena `cast` por plano de mídia do roteiro. Cada episódio copiou a pasta
`kit/` do anterior. Medido em 2026-12-11, do Trabuco para o episódio em produção:

| Script | O que muda de um episódio para o outro |
|---|---|
| `ajustar_duracoes.py`, `folhas.py`, `amostra.py`, `palavras.py`, `conferir.sh` | só o caminho do episódio |
| `gerar_planos.py`, 14 funções (tempos, boca, montagem da cena, `main`) | quase nada (11 idênticas, 3 a 96% ou mais) |
| `gerar_planos.py`, classe `Board` | cresceu de 15 para 23 métodos; só 2 dos 14 comuns ficaram iguais |
| `gerar_planos.py`, os quadros e a lista de cenas | tudo: é a direção de arte |

A análise de 05/12 deixou os montadores do kit de fora "até o próximo episódio usar o mesmo estilo". Dois usaram.

## Decisão (etapa 1)

1. **Um comando por família, `vp kit <verbo> <id>`**, que lê e escreve a pasta `data/episodes/<id>/kit/` com os
   nomes de arquivo que os scripts já usavam (`planos.json`, `content-clipe.json`, `clipe-tempos.json`,
   `palavras/`, `folha/`). Episódio antigo serve sem migração. O nome é `kit` porque `clipe` já é o clipe de
   letra (`scripts/ferramentas/clipe_*.py`, formato de publicação `clipe`).
2. **A direção de arte continua num script do episódio**, versionada com ele (regra aceita em 05/12: lógica no
   `app/`, o que muda por vídeo em dados, direção de arte fora do app).
3. **Verbos desta etapa:**

   | Verbo | Substitui | O que faz |
   |---|---|---|
   | `planos` | `planes()` do `gerar_planos.py` | mede os planos de mídia pela voz e grava `planos.json` |
   | `palavras [cena ...]` | `palavras.py` | ouve a voz e grava `palavras/<wav>.json` |
   | `amostra <saida.json> [cena ...]` | `amostra.py` | recorta o clipe para o `review` do kit |
   | `folhas <pasta> ...` | `folhas.py` | folhas de começo, fim e cortes das pastas do `review` |
   | `duracoes [--ativo PREFIXO]` | `ajustar_duracoes.py` | iguala cada cena aos quadros que o render conta |

4. **A voz de cada cena é a registrada pelo `vp voice`** (`voiced_paths`), não o WAV mais recente da pasta
   (achado 4 da análise de 05/12). A duração é a do `ffprobe` em milissegundos, como no `episode.json`.
5. `amostra` recusa gravar por cima de `content-clipe.json`, `planos.json` e `clipe-tempos.json`. `folhas` troca
   as folhas antigas de mesmo nome, como o script fazia. `duracoes` reescreve só os `durationSec`.

## Conferência de equivalência da etapa 1 (2026-12-11)

Em cópias dos dois episódios, sem tocar nos originais:

- `planos`: 54 planos (episódio em produção) e 82 (Trabuco), mesmos ids, âncoras e durações. O início difere em até
  2 ms, porque o script somava a duração em ponto flutuante e o comando soma os milissegundos do render.
- `duracoes` no Trabuco: `content-clipe.json` idêntico byte a byte.
- `folhas` no episódio em produção, com as três pastas do `LEIA.md`: 24 de 24 folhas idênticas byte a byte.
- `palavras` na S03 do episódio em produção, com o Whisper local: arquivo idêntico byte a byte.

## Etapa 2: `vp kit montar <id>` e a direção de arte em `kit/direcao.py`

O dono escolheu em 2026-12-11 pôr o motor dentro do `vp`, em vez de uma biblioteca importada pelo script.

1. **`vp kit montar <id> [--sem-inspect] [--kit PASTA]`** mede os planos, carrega `kit/direcao.py`, chama
   `montar(clip)` e grava `planos.json`, `content-clipe.json` e `clipe-tempos.json`. Depois passa o clipe no
   `inspect` do kit (pelo código-fonte do checkout, `~/projetos/motion-kit` por padrão), grava `inspect.json` e
   sai com 1 se o clipe for recusado. Substitui o motor do `gerar_planos.py` e o `conferir.sh`.
2. **`kit/direcao.py` só tem direção de arte.** `montar(clip)` devolve `{"boards": [...], "scenes": [...]}` (e, se
   quiser, `format`, `style` e `assets`). As cenas vêm na ordem do vídeo, uma por plano de mídia; se não cobrirem
   os planos, o comando recusa e diz quais faltam.
3. **O que o `clip` oferece:**

   | Chamada | O que dá |
   |---|---|
   | `clip.at(cena, frase, ajuste=0)` | segundo do vídeo em que a frase é dita (o `T` dos scripts) |
   | `clip.plane(plano, ajuste=0)` | segundo do vídeo em que o plano começa (o `P`) |
   | `clip.cena(plano, quadro, "M"\|"C"\|"S", gestures=, expressions=, looks=, writer=, eraser=, cut=, facing=)` | a cena `cast` do plano no estúdio do quadro, com a boca |
   | `clip.planes`, `clip.total` | os planos medidos e a duração da voz |

   A boca usa as palavras de `vp kit palavras`; cena sem o arquivo cai nos trechos entre os silêncios do WAV, e o
   comando avisa quais. A pose passa de um plano médio para o seguinte, como nos scripts.
4. **Código do episódio dentro do `vp`.** `kit_clip/loader.py` é o único ponto em que o `vp` executa código de um
   episódio. O arquivo é do dono e roda com as permissões de quem chamou o comando, como rodava o
   `gerar_planos.py`. O registro de comandos continua por import explícito (RF4): o carregador não fica em
   `app/commands/`.
5. **O estúdio** (parede, quadro branco, personagem ao lado, três enquadramentos) fica em
   `KitStudioConstants`, com as medidas do Trabuco e do episódio em produção. A cena devolvida é um dicionário: o que um
   episódio precisar de diferente, a direção muda nele.

Exemplo mínimo:

```python
def montar(clip):
    quadro = {"id": "contas", "items": [
        {"type": "text", "id": "banco", "text": "banco", "x": 0.1, "y": 0.3, "atSec": clip.at("S01", "O banco")},
    ]}
    cenas = [
        clip.cena("S01-p0", "contas", gestures=((("S01", "O banco"), "point", "banco"),)),
        clip.cena("S01-p2", "contas", "C"),
    ]
    return {"boards": [quadro], "scenes": cenas}
```

### Conferência de equivalência da etapa 2 (2026-12-11)

O `gerar_planos.py` dos dois episódios foi convertido em `direcao.py` por um conversor que só tira o motor
(os quadros e a lista de cenas ficam como estavam), em cópias:

- Com as durações em ponto flutuante do script, `content-clipe.json` e `clipe-tempos.json` saem **idênticos byte a
  byte** no Trabuco (82 cenas, 557 trechos de fala, enquadramento "S" incluído) e no episódio em produção (54 cenas, 445
  trechos), e também com a boca pelos silêncios (episódio em produção com as palavras de uma cena só).
- Com a medida do comando (milissegundos, como o render), mudam só números: 117 valores no Trabuco e 168 no pacote
  fiscal, nenhum em mais de 0,01 s.
- `inspect` real do kit sobre o clipe do episódio em produção: aprovado, com os mesmos 3 avisos do original.

## O que fica de fora (próxima etapa)

- **As peças básicas do quadro livre** (`text`, `tag`, `rule`, `arrow`, `drawing`, `stamp`, medida da letra). Até
  lá, a classe `Board` segue no `direcao.py` de cada episódio. Os desenhos de um episódio só (`chain`,
  `building`, `sheet`) continuam no episódio até se repetirem.
- **Converter os episódios existentes.** O `gerar_planos.py` deles continua funcionando; o que está em
  produção só muda se o dono pedir.

Os scripts antigos ficam onde estão.
