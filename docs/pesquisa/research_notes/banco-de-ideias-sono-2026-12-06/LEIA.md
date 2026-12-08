# Coleta do banco de ideias do @sonocomfonte, 2026-12-06

Primeira coleta da skill `vp-validacao-de-tema` para o canal de sono (@sonocomfonte, YouTube e Instagram). Só
páginas públicas do YouTube, sem login, sem cookies e sem vidIQ, pelo passo a passo de
[coleta-publica.md](../../../../.agents/skills/vp-validacao-de-tema/coleta-publica.md).

## O que tem aqui

- **`busca.csv`:** 10 consultas na busca pública (`coleta.py busca`, primeira página, em português), 161 vídeos.
  Consultas, na voz de quem procura: "acordei de madrugada e não consigo dormir", "como voltar a dormir de
  madrugada", "acordar às 3 da manhã", "por que acordo de madrugada", "truque militar para dormir", "como dormir
  rápido", "insônia o que fazer", "celular antes de dormir faz mal", "como ter um sono profundo" e "acordo cansado
  mesmo dormindo 8 horas".
- **`mais-vistos.txt`:** os 12 vídeos mais vistos, com 5 min ou mais, de 8 canais, cada um com as vezes que passou
  da mediana do canal (`mais_vistos.py` sobre duas leituras da aba Vídeos por canal, `yt-dlp` 2026.11.23):
  @bemfacin, @olaciencia, @drheliobrasileiro, @HirokiShinkai, @CardioDF, @tudo.explicadim, @drpeterliu e
  @bemfacilnareal.
- **`aberturas.txt`:** a forma dos primeiros ~45 s de 5 vídeos-modelo, pela legenda automática.

O bruto (JSON de cada canal e as legendas) ficou em `data/cache/banco-de-ideias/bruto-sono-2026-12-06/`, fora do
Git.

## Limites

- Views e inscritos são da data da coleta e arredondados pelo YouTube (na listagem dos canais, "4,4 mi"; na busca,
  o número cheio). São **estimativa** de interesse associado, não previsão de views do canal.
- Os vídeos mais vistos são os sobreviventes de cada canal: mostram o que pegou, não a taxa de acerto.
- **Idade do vídeo:** a listagem dos canais não traz a data; a busca traz a idade na coluna `idade_texto`.
- **Corte de 800:** a leitura parou nos 800 vídeos mais recentes de cada canal; nenhum dos 8 passou disso.
- O Bem Facin tem 19 vídeos pelo vidIQ (consulta de 2026-12-05, autorizada pelo dono naquela sessão); a listagem
  pública com 5 min ou mais conta 18.
- @drpeterliu aparece como "Peter Liu (English)", mas os vídeos mais vistos têm título em português.
- A ordem é por views, feita aqui sobre a listagem lida. A opção "Em alta" do YouTube não foi lida.
- Nenhum vídeo foi assistido. O formato anotado no banco vem do título, da duração e da legenda da abertura.
- A busca do YouTube varia com a região de quem consulta.
- Os títulos e as frases dos vídeos são deles. No banco entra só a pergunta e a forma (o que promete e como).
