# Ritmo da voz do Caio: e-se-bomba-atomica-pt (2026-11-26)

A voz completa (velocidade 1,0) deu 16:10. A retomada (S15) caiu aos 3:22, fora da janela de 2:00–3:00 da ADR 061.
O `voice/ritmo.json` acelera a fala com o `atempo` do FFmpeg na cópia nivelada, sem chamar o Azure de novo e sem
mudar a altura da voz.

Amostras: S01, S02, S14, S53 e S58 em sequência (0,8 s entre elas), niveladas a −16 LUFS.

| Arquivo | Fator | Episódio estimado | Retomada (S15) |
|---|---|---|---|
| ritmo-1.0.wav | 1,0 | 16:10 | 3:22 |
| ritmo-1.1.wav | 1,1 | ~14:42 | ~3:04 |
| ritmo-1.15.wav | 1,15 | ~14:03 | ~2:56 |

Feitas só com o FFmpeg local, sem custo.

**Decisão do dono (2026-11-26):** velocidade 1,0, "a que fique mais natural". Fica sem `voice/ritmo.json`. A retomada
aos 3:22, fora da janela da ADR 061, foi aceita como atenção do gate 2.

**Escuta do dono (2026-11-26):** a folha de conferência (9 trechos) "ficou adequado, ficou ok". Nenhuma tomada refeita.
