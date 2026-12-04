# Coleta de 2026-11-26: série "E se" no Cena e Economia

Pedido do dono (2026-11-26): testar o formato "E se" histórico no Cena e Economia, de 3 a 4 episódios, no molde de
`docs/pesquisa/reports/Nicho E se historico.md`. O adendo de demanda desse relatório mostra que o "E se" rende
como episódio num canal misto e não como canal dedicado.

- `busca.csv`: 15 buscas públicas (`coleta.py busca`, sem login) por "E se" econômico do Brasil. As views são da
  página de busca em 2026-11-26.
- `mais-vistos.txt`: a aba Vídeos de 10 canais de origem (`yt-dlp --flat-playlist`, os 400 mais recentes,
  vídeos de 5 min ou mais), com a mediana de views e as vezes a mediana. O bruto está em
  `data/cache/banco-de-ideias/bruto-2026-11-26/`.
- As durações vêm da busca. Os títulos de `mais-vistos.txt` podem estar traduzidos para o inglês (Fatos
  Desconhecidos); vale o título de `busca.csv`.
- Ideias acrescentadas ao banco: E27 a E31.
