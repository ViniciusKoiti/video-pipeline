# Pensadores mais procurados no nicho (2026-11-24)

Pedido do dono: escolher os temas dos vídeos no molde do A Psique pelos pensadores que o público procura.
Coleta: `yt-dlp --flat-playlist` na aba Vídeos de A Psique, Filosofatos, A Odisseia Interior e Espelho da Mente
(arquivos `.tsv`: posição, id, views, duração, título). O YouTube devolveu os títulos traduzidos para o inglês.
`rank.py` conta só vídeos com 5 min ou mais e views > 0, acha o pensador por palavra no título e dá a mediana das
views dele em "vezes a mediana" do canal (`ranking.txt`). "recentes" = entre os 40 vídeos mais novos.
Limites: palavra-chave no título (um vídeo pode citar o pensador sem ser sobre ele); n pequeno para vários nomes;
views de terceiros mostram interesse associado, não previsão. Spengler não aparece em nenhum dos quatro canais.
