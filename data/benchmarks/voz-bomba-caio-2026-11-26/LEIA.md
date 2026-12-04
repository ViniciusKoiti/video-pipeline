# Prova de voz com sentimento: e-se-bomba-atomica-pt (2026-11-26)

Pedido do dono: "precisaríamos de uma narração com sentimento". São 5 cenas do roteiro aprovado com o Caio
(`pt-BR-Caio:MAI-Voice-2.1`, velocidade 1,0), pelo adaptador de produção, com o glossário (fonemas) e as marcas de
emoção do roteiro. Foram 5 chamadas ao Azure, autorizadas pelo dono na sessão. O `scenes.json` não foi tocado.

- `prova-caio.wav`: as 5 cenas em sequência, com 0,8 s entre elas, niveladas a −16 LUFS.
- As cenas:
  - S01: abertura, entrega `hook`;
  - S08: `<suspense>` no Cachimbo;
  - S14: `<surpresa>` no "E se Collor tivesse dito sim?", entrega `turn`;
  - S53: `<firme>` na tese;
  - S58: o humor, sem marca.
- `geracao.json` traz o texto que foi falado e a duração de cada cena. `gerar.py` refaz a prova.

Medida: 69,7 s contra 62,9 s estimados a 14 caracteres por segundo, ou seja, 12,6 c/s reais (+11%). No episódio
inteiro, os ~12:40 viram perto de 14:05 na velocidade 1,0. Com a velocidade em ~1,1, voltam para perto de 12:50.
