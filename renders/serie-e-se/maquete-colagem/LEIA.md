# Maquete da colagem sobre quadro-negro (série "E se", tema da bomba atômica)

Pedido do dono (2026-11-26): ver como ficaria o estilo colagem sobre quadro-negro, a forma do Nerdologia (ficha em
`docs/pesquisa/research_notes/Nicho E se historico/formato/NnFQpPSo99A.md`), na série "E se" do Cena e Economia.
São quadros parados, feitos com PIL. Não há render.

- `folha.jpg` reúne as 4 cenas: abertura, o que aconteceu, a mudança (carimbo "E SE?") e o mais provável.
  `cena-N.jpg` traz cada uma em 1080p.
- A capivara é a do kit (`data/episodes/cem-reais-dinheiro-pt/miniatura/duas-capivaras.png`). O mapa usa
  `video/src/geo/world-110m.json`.
- Fotos são **espaço reservado**. As fotos reais (Commons ou Agência Brasil, com licença da ADR 007) são escolhidas
  no plano de imagens, validado pelo dono antes de baixar.
- Datas, lugar e texto do documento **não têm ficha**: são só forma.
- Refazer: `python3 -P colagem.py <saida> video/src/geo/world-110m.json <duas-capivaras.png>`.

Decisão do dono (2026-11-26): na série "E se", a parte real pode usar foto de arquivo com licença, como recorte.
É uma exceção à regra de 100% kit do canal. A especulação segue desenhada.

O que falta pedir ao kit para fazer isto em movimento: fundo de quadro-negro, peça "recorte" (borda rasgada, fita,
inclinação), lupa, carimbo que bate e título a giz. O kit já tem `GeoMap`, `ArchivalPhoto`, `DateStamp` e
`DocumentPage`.
