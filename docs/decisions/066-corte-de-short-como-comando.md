# 066 — O Short cortado de um longo vira `vp short cortar`

- **Status:** aceita pelo dono em 2026-12-05 como o primeiro comando a sair dos scripts de episódio; o merge deste
  PR confirma o contrato do `corte.json`.
- **Data:** 2026-12-05
- **Relaciona-se com:** ADR 007 (licenças), ADR 014 (vertical e área segura), ADR 023 (legenda palavra a palavra),
  ADR 039 (aprovação imutável), ADR 050 (gate do Short), ADR 064 (pacotes do pipeline); `CLAUDE.md` §4 (Shorts
  cortados de um longo).

## Contexto

Cada Short cortado de um longo era montado por um `montar_short.py` copiado do anterior para a pasta do episódio:
fora do `app/`, sem teste, com os tempos do trecho digitados à mão. As cópias foram divergindo (uma junta blocos
curtos de legenda, outra não) e nenhuma conferia o gate 4 do longo. Em 12 pastas, o `corte.json` já tinha a mesma
forma.

## Decisão

1. **`vp short cortar <pasta>`** monta o Short pelo `corte.json` da pasta, em `data/episodes/<id>/`. O personagem
   continua vindo de `vp short voz`, `tempos` e `juntar` (`personagem.mp4` e `content.voz.json`, cenas `abertura`
   e `fecho`).
2. **Contrato** (`app/pipeline/models/short_cut.py`; campo desconhecido é erro):

   | Campo | O que é |
   |---|---|
   | `longo` | id do episódio longo, lido sem escrever |
   | `cenas` | `"S19–S23"` ou uma cena; os tempos vêm do `episode.json` do longo |
   | `pergunta_tela`, `fecho_tela` | texto da abertura e do fecho (`\n` quebra a linha; `{A}…{B}` destaca) |
   | `saida` | nome do MP4, em minúsculas com hífen |
   | `cor_destaque` | `#rrggbb`; padrão `#d9a441` |
   | `fonte`, `motivo_da_previa` | `final` (padrão) ou `previa`, que exige o motivo |
   | `enquadramento` | tela inteira: `ampliado` (padrão, corta os lados) ou `inteiro` (largura toda) |
   | `corte_de_baixo` | fração de baixo do longo fora do quadro (legenda já queimada nele); até 0,3 |
   | `satisfatorio` | `assets/<id>.mp4` na pasta do Short; com ele, a tela é dividida |

3. **Conferências antes de montar:** `fonte: final` exige o gate 4 do longo aprovado e válido para o render atual;
   o vídeo satisfatório exige registro com licença, `sha256` igual e gate 3 na pasta do Short; o render do longo
   precisa cobrir o trecho; `personagem.mp4` precisa cobrir abertura e fecho; **a saída nunca é sobrescrita**.
4. **Legenda:** o texto é o `captions.srt` do longo no trecho; sai um `.ass` ao lado do MP4. Bloco com menos de
   0,5 s entra no vizinho. Na tela inteira, a fala é ancorada pela base e termina em y=1420, com 140 px à direita
   (área segura, ADR 014; regra de forma do dono de 2026-12-03, `docs/forma-do-short.md`).
5. **Código:** `app/media/ass.py` (legenda ASS vertical), `app/media/short_cut.py` (ffmpeg),
   `app/pipeline/short/cut.py` e `cut_captions.py` (entradas e legenda), `app/commands/short_cortar.py`. O volume
   do resultado é medido e vira alerta; não é normalizado de novo.

## Conferência de equivalência (2026-12-05)

Sem renderizar: os scripts antigos rodaram numa cópia, com o ffmpeg interceptado, contra os 12 `corte.json` da
família (6 em tela dividida, 3 em tela inteira com o final, 3 em tela inteira com a prévia de Roma). Os
comandos de ffmpeg saíram iguais nos 12. A legenda saiu igual, fora a mudança de posição do item 4 e um caso em
que o script antigo deixava um bloco de 1 ms invisível (a palavra "fogo." no `idade-media-short-fogo`), que agora
entra no bloco seguinte.

## O que fica de fora

- Os outros leiautes: a faixa 16:9 com normalização em duas passadas (`academia-*`), o de título fixo em fonte do
  kit e os do aquário, que leem um `timing.json` de fora do repositório. Cada um entra num PR próprio ou é
  aposentado.
- **Legenda em blocos de até 3 palavras com a palavra destacada** (regra de forma de 2026-12-03, ADR 023): o corte
  ainda usa as frases do longo. Falta o tempo por palavra no longo.
- Trilha: o corte leva o som do trecho como está no longo.
- Os scripts antigos ficam onde estão; os Shorts já publicados não são refeitos.
