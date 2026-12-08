# Coleta da pesquisa de mercado, 2026-11-22

Pedido do dono: pesquisa de mercado sobre o que postar no nicho do Cena e Conceito. Esta coleta completa a de
[20/11](../banco-de-ideias-2026-11-20/LEIA.md). Aquela leu os vídeos mais vistos de todos os tempos; esta lê o que
saiu nos últimos 6 meses, os Shorts e os canais que aparecem na busca de agora. Só páginas públicas do YouTube, sem
login, sem cookies e sem vidIQ. Relatório:
[mercado-cena-e-conceito-2026-11-22.md](../../mercado-cena-e-conceito-2026-11-22.md).

## O que tem aqui

- **`canais-referencia.txt`:** os 8 canais do banco, aba Vídeos dos últimos ~180 dias
  (`coleta.py canal --paginas 5`, da skill `validacao-de-nicho`). Mediana dos longos públicos com 14 a 180 dias,
  comparada com a mediana do canal inteiro em 20/11, e os vídeos que mais passaram dela.
- **`rss-datas.txt`:** os 15 últimos envios de cada canal pelo feed público
  (`youtube.com/feeds/videos.xml?channel_id=…`), com data exata, dia da semana, Short ou longo e views do feed. O
  ritmo de envio vem daqui, não da idade aproximada da aba Vídeos.
- **`shorts.txt`:** aba Shorts dos canais (`yt-dlp --flat-playlist`, até 80 por canal), em duas leituras: a padrão
  para as views e a com `lang=pt` para o título. Filosofatos e A Psique não têm aba Shorts.
- **`busca-recente.txt`:** 22 consultas ([consultas.txt](consultas.txt)) na busca pública com os filtros "este ano"
  e "este mês", ordenados por views (parâmetro `sp`: `CAMSAggF` e `CAMSAggE`). Até 8 vídeos por consulta, com no
  máximo 365 dias. No filtro do mês, a idade máxima lida foi 28 dias; no do ano, a busca trouxe alguns vídeos mais
  velhos, descartados.
- **`achados.txt`:** título original (oEmbed) do vídeo mais visto de 29 canais candidatos da busca, e a aba Vídeos
  dos 12 canais em português que interessam ao nicho.
- **`visual-origens.txt`:** como os 12 vídeos de origem das quatro pautas são feitos, pelas folhas de
  pré-visualização públicas (36 quadros parados por vídeo, sem baixar o vídeo).
- **`parecer-lote-2.md`:** parecer do `validador-de-tema` para I25, I26 e I28 (2026-11-22), com a conferência da
  sessão principal no topo.

O bruto (HTML, JSON e XML) ficou em `data/cache/mercado-2026-11-22/`, fora do Git. O script da busca com filtro
ficou só na sessão: ele chama `coleta.fetch`, `coleta.videos` e `coleta.count` com a URL
`/results?search_query=…&sp=…&hl=pt&gl=BR`.

## Limites

- Views e inscritos são de 2026-11-22 e arredondados pelo YouTube. São **estimativa** de interesse associado, não
  previsão de views do canal.
- A idade da aba Vídeos é aproximada ("há 3 meses" vira 90 dias, e cobre de 90 a 119). Por isso a janela "6 meses"
  é aproximada, e o ritmo de envio vem do feed.
- Vídeo só para membros vem sem views: fica fora das medianas. Na Psicologia dos Animes, foram 19 dos 38 longos
  recentes.
- Com `hl=pt`, o YouTube mostra traduzido o título de vídeo em inglês ou espanhol. Na busca, 12 dos 29 canais
  conferidos pelo oEmbed eram estrangeiros; eles ficam marcados `[en]`/`[es]` em `busca-recente.txt`. Não conferi se
  têm dublagem automática.
- Duas consultas voltaram vazias no filtro do ano ("sem vontade de nada", "autoconhecimento"): a página só trouxe
  prateleiras que o `coleta.py` não lê. "Comparação redes sociais" e "desânimo" trouxeram política e fé, fora do
  nicho.
- Nenhum vídeo foi assistido. O formato vem do título.
