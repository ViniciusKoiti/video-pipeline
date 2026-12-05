# 069 — Palavras e ritmo da voz do Short viram `vp short palavras` e `vp short ritmo`

- **Status:** aceita pelo dono em 2026-12-05 (comandos, `pausas.json` e ganho direto em fala curta); o merge deste PR
  confirma o contrato.
- **Data:** 2026-12-05
- **Relaciona-se com:** ADR 022 (entrega), ADR 023 (palavra a palavra), ADR 054 (nivelamento; emendada aqui só no
  Short), ADR 060 (cadência do longo), ADR 062 (reconhecedor local).

## Contexto

Cada Short 3D copiava `voz.py` e `ritmo.py` do anterior. Em cinco deles a lógica era a mesma e mudavam as falas e
os números. A cópia tinha `voz.py` sem teste, e a fala só era gerada de novo se o arquivo fosse apagado.

## Decisão

1. **A voz continua no `vp short voz`** (glossário, estado e nome do WAV pelo texto). O que se faz depois dela são
   dois comandos, e os Shorts de motion não mudam.
2. **`vp short palavras <pasta> <narracao.json>`:** cada fala é nivelada (a que já vem em `voice/leveled/` não é
   nivelada outra vez), perde o silêncio das pontas (folga de 40 ms antes e 80 ms depois) para `voice/aparadas/` e
   é ouvida pelo reconhecedor local. O resultado fica em `voice/palavras-<narração>.json`, e a fala só é ouvida de
   novo quando o áudio ou o texto mudam.
3. **Emenda da ADR 054, só no Short:** fala que o nivelador recusa recebe ganho direto até −16 LUFS com limitador
   perto de −1,5 dB, com `atenção` dizendo qual fala e o motivo. No vídeo longo nada muda: a cena para.
4. **`vp short ritmo <pasta> <narracao.json> [--pausas JSON] [--saida DIR]`** lê o `pausas.json`
   (`app/pipeline/models/short_pace.py`; campo desconhecido é erro):

   | Campo | O que é | Padrão |
   |---|---|---|
   | `velocidade` | 0,8 a 1,5 | 1,0 |
   | `pausa_ms` | o que fica de um silêncio sem valor próprio | 170 |
   | `abertura_ms` | silêncio antes da primeira fala | 0 |
   | `depois_ms` | silêncio depois de cada fala, pela posição (a contar de 1) | `pausa_ms` |
   | `pausas` | `fala`, `ordem` do silêncio (a contar de 0), `ms` | nenhuma |
   | `comecos` | `fala`, `palavra`, `ms`: corrige o começo que o reconhecedor errou | nenhum |

   Grava `narracao-final.wav` e `tempos-final.json` no formato que as cenas já leem, e pode ser repetido.
5. **Regra de forma como `atenção`:** ritmo fora de 2,6 a 3,3 palavras por segundo e mais de 500 ms depois da última
   palavra (decisão do dono de 2026-12-03). Não bloqueia.

## Conferência de equivalência (2026-12-05)

Sem rede e sem reconhecer de novo (o ouvido veio dos arquivos guardados), sobre `banco-vila-paes`,
`causo-onca-teste`, `onca-na-choca`, `pagar-a-vista` e `roma-3d/duas-filas`: as 31 falas aparadas saíram idênticas
byte a byte, as palavras iguais, e `narracao-final.wav` e `tempos-final.json` idênticos nos cinco.

## O que fica de fora

- `imposto-janelas` (algoritmo anterior, só corta pausas) e a série da ilha (mais de uma voz por vídeo e legenda
  diferente da fala).
- Render, efeitos e mistura do Short 3D.
- Os scripts antigos ficam onde estão.
