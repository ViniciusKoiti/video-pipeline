# Música e efeitos sonoros mais usados em Shorts (2026-12-13)

Pedido do dono, ao aprovar o Short `rodizio-loop-pt`: "colocar músicas mais comuns em vídeos Shorts", com as músicas,
os sons e os efeitos que mais se usam. Pesquisa rápida na web (4 buscas). Não há dado independente de uso por
gênero: os rankings de efeitos são de bancos de som (o que mais se baixa), e o único dado de música é o do YouTube.

## O que se usa

**Música, no Brasil.** O relatório de fim de ano do YouTube Brasil (2026) tem um ranking de "Top Músicas em Shorts"
(criações de Shorts no país). O ranking é dominado por funk e batidão: "NO BATIDÃO" (slxughter, #2), "Sou Favela"
(Mc Bruninho, #3), "JETSKI" (Melody, #4) e "Pipoca" (Emilly Vick, #8). Em 2024 o primeiro foi um remix de funk
("Masha Ultrafunk").

**Música, em geral.** Bancos de música citam lo-fi e batidas eletrônicas com "drop" como as escolhas comuns de 2026
(opinião de vendedor, sem dado). Duas regras se repetem nas fontes: começar já no ritmo, sem introdução lenta, e
fechar num laço limpo; e, em vídeo explicativo, deixar a música atrás da voz e do texto.

**Efeitos.** Os 10 mais baixados do Uppbeat, que ele apresenta como os que os YouTubers usam: whoosh (passagem),
alerta de "fail", caixa registradora (cha-ching), sino (ding), bolha (pop), bipe de censura, vinheta de detetive,
aplausos, digitação e swoosh. A Epidemic Sound põe as passagens (whoosh, riser) como as mais comuns, seguidas de
booms e sons engraçados, e aconselha o som de maior impacto nos 3 primeiros segundos. O "vine boom" aparece em todos
os bancos de memes.

## O que o projeto pode usar

- **Música de sucesso (funk, trends) não entra no MP4.** Música de fora da biblioteca de Shorts recebe reivindicação
  normal do Content ID e pode sofrer pedido de remoção; um pedido válido dá strike (ajuda do YouTube). Também não está na lista
  fechada da ADR 007. A música da biblioteca de Shorts só vale quando adicionada pelas ferramentas de criação do
  YouTube: gera uma reivindicação especial e não vale para vídeo longo. O Postiz envia o MP4 pronto, então esse
  caminho fica fora do pipeline. Se o dono quiser usar, ele mesmo põe a faixa no app, e a decisão é dele.
- **Biblioteca de Áudio do YouTube (sem Content ID, só no YouTube):** são as 44 faixas do `data/music/catalog.json`.
  As mais próximas do que se usa em Shorts são as batidas `lofi`, `hiphop` e `animado`.
- **Efeitos:** o SFX Kit (CC0) cobre quase todo o top 10, com whoosh, swipe, caixa registradora, ding, pop, boom e
  aplausos (`celebration/`). Não tem o vine boom nem o alerta de "fail", que são memes de origem incerta e ficam
  fora pela ADR 007. O `boom-hit-soft` faz o papel do primeiro.

## Para os Shorts de negócios 3D

1. Música por padrão, de batida (lo-fi ou hip-hop) entre 100 e 130 bpm, já tocando no quadro 0, baixa sob a voz
   (`docs/forma-do-short.md`, item 4). Nada de introdução lenta: corta-se a faixa num ponto de batida.
2. O vídeo de laço termina no meio da música; o corte para o quadro 0 deve cair numa batida.
3. O som de maior impacto nos 3 primeiros segundos (no rodízio: a queda do medidor no "primeiro").
4. Os efeitos que já usamos (whoosh, swipe, pop, ding, caixa registradora, boom) são os mais comuns. Basta mantê-los
   abaixo da voz e em cima dos cortes.

## Fontes

- [YouTube Brasil: criadores, músicas e temas em alta em 2026](https://blog.youtube/intl/pt-br/culture-and-trends/os-principais-criadores-musicas-e-temas-em-alta-do-youtube-no-brasil-em-2026/)
- [Ajuda do YouTube: música elegível para Shorts](https://support.google.com/youtube/answer/13486873?hl=en)
- [Ajuda do YouTube: gerenciar Shorts como detentor de direitos](https://support.google.com/youtube/answer/13053317)
- [Uppbeat: efeitos que os YouTubers usam](https://uppbeat.io/blog/sound-effects/sound-effects-youtubers-use)
- [Epidemic Sound: efeitos para YouTube](https://www.epidemicsound.com/sound-effects/playlists/youtube/)
- [Freevisuals: música segura para Shorts](https://www.freevisuals.net/post/best-music-for-youtube-shorts-copyright-safe)
- [Soundverse: música para Shorts em 2026](https://www.soundverse.ai/blog/article/ai-music-for-youtube-shorts-no-copyright-1032)
