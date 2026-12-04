# Coleta do banco de ideias do Cena e Economia, 2026-11-20

Primeira coleta da skill `vp-validacao-de-tema` para o canal de economia e finanças. Só páginas públicas do
YouTube, sem login, sem cookies e sem vidIQ, pelo passo a passo de
[coleta-publica.md](../../../../.agents/skills/vp-validacao-de-tema/coleta-publica.md).

## O que tem aqui

- **`busca.csv`:** 15 consultas na busca pública (`coleta.py busca`, primeira página, em português), 241 vídeos
  de 173 canais. As 12 primeiras, na voz de quem procura: "como ganha dinheiro", "por que tudo está tão caro", "para
  onde vai o meu dinheiro", "como funciona o cartão de crédito", "como os supermercados ganham dinheiro",
  "economia explicada", "por que o brasil é tão caro", "como funciona o consórcio", "modelo de negócio explicado",
  "por que não consigo guardar dinheiro", "inflação explicada" e "o que acontece com seu dinheiro no banco".
  As 3 últimas entraram depois do parecer, que apontou a falta: "como o posto de gasolina ganha dinheiro",
  "amortizar financiamento imobiliário" e "como a administradora de consórcio ganha dinheiro".
- **`mais-vistos.txt`:** os 40 vídeos mais vistos, com 5 min ou mais, de 8 canais, cada um com as vezes que passou
  da mediana do canal (`mais_vistos.py` sobre duas leituras da aba Vídeos por canal, com `yt-dlp` 2026.10.26).
- **`parecer-lote-1.md`:** o parecer do `validador-de-tema` sobre E01, E02, E03, E10 e E12, texto integral, com o
  que a sessão principal fez depois dele.

O bruto (JSON de cada canal) ficou em `data/cache/banco-de-ideias/bruto-economia-2026-11-20/`, fora do Git.

## Limites

- Views e inscritos são da data da coleta e arredondados pelo YouTube. São **estimativa** de interesse associado,
  não previsão de views do canal.
- Os vídeos mais vistos são os sobreviventes de cada canal: mostram o que pegou, não a taxa de acerto.
- **Idade do vídeo:** a listagem dos canais não traz a data. Um vídeo de 5 anos acumulou views que um de 5 dias
  ainda não teve tempo de ter; no Lucro Disfarçado, os últimos vídeos da lista são os mais novos. A busca traz a
  idade ("há 5 anos") na coluna `idade_texto`, e a data de 7 vídeos grandes foi lida na página de cada um (está
  no parecer, em "Depois do parecer").
- **Corte de 800:** em Investidor Sardinha, Primo Pobre, Nerds de Negócios e Sobreviva ao Brasil a leitura parou
  nos 800 vídeos mais recentes. A mediana e os mais vistos são desse recorte.
- A ordem é por views, feita aqui sobre a listagem lida. A opção "Em alta" do YouTube não foi lida.
- Nenhum vídeo foi assistido nem teve a legenda lida nesta coleta. O formato anotado no banco vem do título e da
  duração.
- A busca do YouTube varia com a região de quem consulta.
- Os títulos e as frases dos vídeos são deles. No banco entra só a pergunta e a forma (o que promete e como).
