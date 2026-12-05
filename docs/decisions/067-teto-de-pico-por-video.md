# 067 — Cada vídeo pode declarar o teto de pico

- **Status:** aceita pelo dono em 2026-12-05 ("criarmos isso parametrizável, assim todos os vídeos poderiam decidir
  o pico"); o merge deste PR confirma o contrato.
- **Data:** 2026-12-05
- **Relaciona-se com:** ADR 030 (trilha e limitador), ADR 035 (mistura do Short), ADR 054 (voz nivelada), ADR 039
  (aprovação imutável).

## Contexto

O limitador da montagem com trilha é fixo (`alimiter=limit=0.89`, ~−1 dBFS), e o loudnorm do `vp short juntar`
mira −1,5 dBTP, também fixo. Como o AAC passa um pouco do teto, cinco scripts de episódio pediam folga trocando
`0.89` por `0.84` no texto do grafo que o `music_mix` devolve: se a constante mudasse, a troca deixaria de agir sem
avisar.

## Decisão

1. **`audio.json` na pasta do vídeo**, opcional: `{"ceiling_db": -1.5}`. Faixa de −6 a −1 dB: o vídeo só pode
   pedir mais folga que o teto de sempre. Campo desconhecido é erro.
2. **No `vp render`**, o valor vai para o `episode.json` como `audio_ceiling_db` (contrato do render). Com trilha,
   troca o teto do limitador; sem trilha, o limitador só entra quando o vídeo pede. A chave do áudio em cache muda
   junto.
3. **No `vp short juntar`**, o valor é o pico real que o loudnorm mira, no lugar de −1,5.
4. **Sem o arquivo, nada muda:** o grafo, a chave do cache e o `episode.json` saem como antes, e os carimbos do
   gate 4 continuam valendo. Declarar ou mudar o teto muda o `episode.json` e pede o gate 4 de novo.
5. **Para scripts de episódio**, `music_mix(..., ceiling_db=-1.5)` substitui a troca de texto. Os scripts
   antigos continuam funcionando.

## Limites

- No render, o teto é de **amostra** (dBFS), não de pico real: o AAC ainda pode passar alguns décimos. Quem mede é
  o `vp audio`; nada confere o resultado contra o valor pedido.
- Sem trilha, a voz já sai nivelada com pico de −1,5 dBTP (ADR 054): um teto acima disso quase não muda o som.
- A voz nivelada (ADR 054) segue com o alvo do projeto; o teto não a refaz.
- Não alcança o que é montado fora do app (Shorts 3D, Flow, série da ilha e scripts de episódio que não chamam o
  `music_mix`). Cada família passa a respeitar o arquivo quando virar comando.
- `vp short cortar` (ADR 066) leva o som do trecho como está no longo.
