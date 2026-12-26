# Limites do `conferir.py` e como ler cada motivo

Os números moram nas constantes do script; aqui fica o porquê e o alarme esperado.

| Motivo | Limite | De onde vem | Quando é intencional |
| :-- | :-- | :-- | :-- |
| volume | alvo ±1 LUFS no short, ±1,5 no longo | `short-diario` (−15 a −13) e conferência do `vp render` (−14 ± 1,5) | clipe cru do Flow, antes da mistura |
| pico | até −1 dBTP | `short-diario` | nunca |
| silêncio | ≥ 0,5 s no short, ≥ 3 s no longo, abaixo de −45 dB | forma do Short; conferência do `vp render` | pausa planejada no roteiro. O texto lista todos desde 0,5 s, mesmo no longo |
| preto | um quadro basta; a tela quase toda tem de estar preta | — | corte seco planejado para o preto. Fundo escuro com texto não conta |
| imagem parada | ≥ 1 s no short, ≥ 3 s no longo | — | tempo de leitura nos vídeos do motion-kit |
| clarões | mais de 3 por segundo em mais de 25% da tela | WCAG 2.3.1 (risco de convulsão) | nunca: suavize |
| formato | 9:16 ou 16:9, lado menor ≥ 720 | `CLAUDE.md` §1 | clipe cru do Flow em 360p |
| imagem e som com durações diferentes | > 0,5 s | conferência do `vp render` | — |

## Particularidades

- **Mono:** o volume é contado como nas duas caixas (3 dB acima do `ebur128` puro), como o YouTube toca.
- **Cortes:** é a mudança de cena do ffmpeg (0,3). Vídeo escuro do motion-kit e passagem suave podem dar zero cortes; a folha então divide o tempo em partes iguais.
- **Clarões:** é uma conta própria numa grade de 36×64 pontos, não um laudo. Perto de 25%, veja de perto.
- **Folha:** 28 quadros no vertical, 24 no horizontal; uma folha até 75 s, duas até 180 s, três depois disso.
- **Área segura:** a da ADR 014, detalhada em `docs/forma-do-short.md`.
