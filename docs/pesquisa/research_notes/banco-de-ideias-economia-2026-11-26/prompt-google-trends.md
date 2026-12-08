# Prompt para um agente com acesso ao Google Trends (2026-11-26)

Pedido do dono: validar no Google Trends os temas da série "E se" do Cena e Economia. Copie o bloco abaixo inteiro
para o agente. Quando a resposta chegar, ela vai para esta pasta como `trends-<data>.md`, com os CSVs ao lado.

```text
Preciso que você meça no Google Trends o interesse de busca no Brasil por 5 temas de vídeo do YouTube, para
decidir a ordem de uma série. Não opine sobre os temas: meça e relate.

CONTEXTO
Um canal brasileiro de economia explicada vai lançar uma série "E se…?" de história alternativa (o que teria
acontecido se uma decisão econômica ou política do Brasil tivesse sido outra). Os temas candidatos, na ordem
atual:
  T1. E se o Brasil tivesse feito a bomba atômica (em 1990)?
  T2. E se o Brasil tivesse trocado o real pelo dólar (em 1999)?
  T3. E se o Brasil tivesse escolhido os trens em vez das estradas (em 1956)?
  T4. E se o Plano Real tivesse dado errado?
  T5. E se o Brasil não tivesse parado de crescer nos anos 1980? (reserva)

O QUE MEDIR
Para todas as consultas: Região = Brasil; categoria = Todas. Faça cada consulta duas vezes: em "Pesquisa na
Web" e em "Pesquisa no YouTube" (o filtro de tipo de pesquisa). A do YouTube é a que mais importa.

1. Interesse do assunto central de cada tema, nos últimos 5 anos e nos últimos 12 meses. Termos sugeridos
   (troque por outro se o sugerido tiver volume zero, e diga qual usou):
     T1: "bomba atômica brasil" | "programa nuclear brasileiro"
     T2: "dolarização" | "brasil adotar o dólar"
     T3: "ferrovias no brasil" | "por que o brasil não tem trem"
     T4: "plano real" | "hiperinflação"
     T5: "década perdida" | "crescimento do brasil"
   Use também o "Tópico" do Trends quando existir (por exemplo, o tópico "Plano Real"), e diga se usou termo ou
   tópico.

2. Comparação entre os temas. O Trends compara no máximo 5 termos por vez e o índice é relativo (0 a 100) dentro
   de cada consulta. Ponha o melhor termo de cada tema numa mesma consulta. Se precisar de mais de uma consulta,
   repita em todas um termo-âncora comum (sugestão: "plano real"), para dar para comparar as consultas entre si.
   Relate a média do índice de cada termo no período e o pico, com a data do pico.

3. Formato "E se". Meça "e se o brasil" e "o que aconteceria se o brasil" (Web e YouTube, 5 anos) e liste as
   pesquisas relacionadas "Em ascensão" e "Principais" dessas duas consultas.

4. Pesquisas relacionadas de cada tema: as 10 "Principais" e as 10 "Em ascensão" (com o % ou "Aumento
   repentino"). Marque as que já são uma pergunta "e se" ou "o que aconteceria se".

5. Sazonalidade e picos. Para cada tema, diga se o interesse tem ciclo (por exemplo, aniversário do Plano Real
   em julho, eleições) e se houve pico nos últimos 90 dias, com a data e o que as pesquisas relacionadas daquele
   pico sugerem (marque isso como inferência).

6. Regiões: os 5 estados com maior interesse de cada tema (só se o Trends mostrar dado suficiente).

REGRAS
- Escreva a data e a hora de cada consulta e a URL do Trends dela (a URL guarda os parâmetros).
- Exporte o CSV de cada gráfico e de cada tabela de relacionadas e nomeie os arquivos pelo tema e pela consulta
  (ex.: T1-youtube-5anos.csv).
- O Trends dá índice relativo, não número de buscas. Não converta em volume, não estime views e não diga que um
  tema "vai dar certo". Escreva "interesse relativo".
- Separe em cada afirmação: FATO (lido no Trends, com a URL), INFERÊNCIA (sua leitura) e LACUNA (o que não
  apareceu ou deu "não há dados suficientes").
- Se um termo der zero ou "dados insuficientes" na Pesquisa no YouTube, diga isso: é um resultado, não um erro.
- Não invente termos de pesquisa relacionados nem números. Se a ferramenta falhar ou limitar, pare e diga onde.

ENTREGA (em Markdown)
1. Tabela-resumo: tema | termo/tópico usado | média 5 anos (YouTube) | média 12 meses (YouTube) | tendência
   (subindo, estável, caindo) | pico recente (data) | URL.
2. A comparação entre os temas (item 2), com a âncora, e a ordem dos temas por interesse no YouTube.
3. As relacionadas de cada tema (item 4) e do formato "e se" (item 3).
4. Sazonalidade e picos (item 5).
5. Lacunas e limites da medição.
6. A lista dos CSVs exportados.
```
