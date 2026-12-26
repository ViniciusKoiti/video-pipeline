# Coleta do banco de ideias do @sonocomfonte, 2026-12-11

Coleta da ideia S04 ("só dorme com um vídeo, uma voz ou um barulho ligado"), a partir de dois vídeos trazidos pelo
dono em 2026-12-11. Páginas públicas do YouTube pelo `yt-dlp`, sem login, e duas consultas ao vidIQ autorizadas
pelo dono na sessão ("Faça isso por favor", sobre conferir a busca).

## O que tem aqui

- **`videos.md`:** os dados públicos dos dois vídeos e a forma de cada um (abertura, blocos, fecho, imagem), lida
  pela legenda automática inteira, pela capa e por uma amostra de quadros.
- **`canais.txt`:** os 40 vídeos mais recentes de cada canal (views, duração, id, título). O `yt-dlp` devolveu os
  títulos traduzidos para o inglês; os originais são em português.
- **`busca-vidiq.md`:** volume de busca no YouTube (vidIQ, `keyword_research`, país BR), 10 créditos.

O bruto (legendas em texto, metadados, capas e folha de quadros) ficou em
`data/cache/banco-de-ideias/bruto-sono-2026-12-11/`, fora do Git.

## Limites

- Views, inscritos e comentários são da data da coleta. São **estimativa** de interesse associado, não previsão.
- A mediana de cada canal é dos 40 vídeos mais recentes, de qualquer duração, e não dos vídeos com 5 min ou mais
  como na coleta de 2026-12-06.
- O vídeo do Psique em Foco (2026-10-19) é mais antigo que os 40 listados, por isso não aparece em `canais.txt`.
- Nenhum vídeo foi assistido: a forma vem da legenda automática, da capa e de quadros de 160×90 a cada ~10 s
  (2 de 5 folhas de um vídeo e 2 de 6 do outro; as demais não baixaram).
- Os estudos que o Psique em Foco cita estão em `videos.md` como **pista de busca**: nenhum foi aberto nem
  conferido. Vídeo de outro canal não é fonte (CLAUDE.md §2.2).
- A origem do tráfego dos dois vídeos não é pública. "Veio de recomendação" é inferência, apoiada na busca quase
  nula das frases do tema.
- Títulos, frases e imagens são dos canais. No banco entram só a pergunta e a forma.
