# Storyboard v2 (camadas, rascunho para o dono): bar-short-pt

Short "como lucra", ~50 s, 9:16. Canal Cena e Economia. Pauta em `../pauta.md` (seção "Atualização (dono, 2026-12-09)");
fontes em `../fontes.md` (leitura de 2026-12-09). A v1 (`../storyboard.md`) não foi alterada.
Motor ainda a decidir pelo dono (pauta, decisão 1): a tabela segue a do 3D.

**Lição:** com receita escrita e ticket médio medido, a conta tende a fechar.
**Título:** CAPRICHO SEM RECEITA FECHA A CONTA?
**Termos (só os quatro confirmados em `fontes.md`):** ficha técnica → venda cruzada → combo → ticket médio.

**Contagem:** 138 palavras no total (f1 20, f2 27, f3 21, f4 22, f5 22, f6 12, f7 14). Cabe no teto de ~140, então
o ticket médio fica na fala (f5). Se o dono achar a fala longa, o corte é a f5 inteira (22 palavras), e o termo vai
só para a etiqueta "4 · TICKET MÉDIO" da tela.
Ritmo previsto a ~2,9 palavras por segundo: ~50 s, dentro da faixa de 2,6 a 3,3 de `docs/forma-do-short.md` (item 3).
Os tempos são previsão; conferir no ffprobe da voz real.

## Forma da escada

Cada degrau tem três tempos: "Só que…" (o que ainda falta ou dá errado), "Então você…" (a peça que o dono acrescenta)
e "Isso se chama <termo>" (o nome vem depois da função). A f1 traz conflito e causa na mesma fala, como hipótese.
Repetição de "Só que", "Então você" e "Isso se chama" é o desenho da escada, não vício do humanizer. As frases curtas
dos nomes são pedidas pela forma; o humanizer não as encurtou mais.

## Elementos fixos

- **Medidor "SOBRA"** no alto, sem número: cai ao vermelho no gancho e sobe a cada degrau.
- **Etiquetas numeradas** "1 · FICHA TÉCNICA", "2 · VENDA CRUZADA", "3 · COMBO", "4 · TICKET MÉDIO". O número é ordem
  dos degraus, não dado.
- Rodapé em toda a duração: "Exemplo ilustrativo de como um dono pode montar um bar. Não é dado de nenhuma casa."
- Legenda em blocos de até 3 palavras, palavra falada em destaque, acima de y=1420 (`docs/forma-do-short.md`, itens 5 e 6).
- "Você" é o dono do exemplo, sempre como hipótese ("imagina que", "então você", "tende a") ou pergunta.
- Sem marca, sem nome de casa, sem número na tela nem na fala.

## Tabela

| # | tempo | fala | tela | medidor | som |
|---|---|---|---|---|---|
| f1 | 0,0–6,9 | Imagina que você abre um bar e a conta não fecha, porque cada drinque sai no capricho de quem serve. | balcão iluminado no quadro 0; dois copos de formatos diferentes; medidor cai | cai ao vermelho | efeito curto de abertura |
| f2 | 7,3–16,6 | Só que cada um mede de um jeito. Então você escreve a receita de cada bebida, com a quantidade de cada ingrediente. Isso se chama ficha técnica. | mão escrevendo a receita numa ficha; ao "isso se chama", etiqueta "1 · FICHA TÉCNICA" | vermelho, sobe a amarelo | papel; ding na etiqueta |
| f3 | 17,0–24,2 | Só que a conta para na bebida. Então você oferece uma porção que complementa o drinque. Isso se chama venda cruzada. | drinque e porção lado a lado, a porção entrando no pedido; ao "isso se chama", etiqueta "2 · VENDA CRUZADA" | sobe | copo |
| f4 | 24,6–32,2 | Só que cada item sai separado. Então você junta drinque e porção num pacote, com um pequeno desconto. Isso se chama combo. | os dois itens entram num mesmo pacote, sem número; ao "isso se chama", etiqueta "3 · COMBO" | sobe | clique curto |
| f5 | 32,6–40,2 | Só que você não sabe quanto cada pedido rende. Então você divide o total vendido pelos pedidos. Isso se chama ticket médio. | fórmula em texto, sem número: "TOTAL VENDIDO ÷ PEDIDOS"; ao "isso se chama", etiqueta "4 · TICKET MÉDIO" | sobe a verde-claro | caixa |
| f6 | 40,6–44,7 | Com receita escrita e ticket médio medido, a conta tende a fechar. | texto grande "RECEITA ESCRITA. TICKET MEDIDO." sobre o balcão; as quatro etiquetas lado a lado | verde | acorde curto |
| f7 | 45,1–49,9 | Você prefere o drinque sempre igual, ou o que o barman inventa? Comenta aí. | balcão cheio; balão "COMENTA AÍ"; fim na última palavra | verde, parado | sai a trilha |

`hook` na f1, `invite` na f7; o resto `neutral` (`narracao.json`).

## Cuidados com o que se afirma

Fontes lidas (ver `../fontes.md`): BaresSP, "Ficha técnicas de drinks: Guia prático" (18/05/2023; guia de bar que vende
cursos, sem referências); Stone, "Cross selling e up selling" (27/02/2026; empresa de pagamentos, não fala de bar);
Comunidade Sebrae PR, "Como calcular Ticket médio: Up-selling e Cross-Selling" (26/03/2022) e "Ticket Médio: Como aumentar
o meu faturamento" (18/06/2020) (blog colaborativo, fala de restaurante).

| # | fonte ou marca de hipótese |
|---|---|
| f1 | Hipótese: "imagina que" é o exemplo do dono. "A conta não fecha" e "porque cada drinque sai no capricho de quem serve" são o exemplo, não dado do setor. Nenhuma fonte liga capricho à perda (`fontes.md`, "O que não achei"). |
| f2 | "Só que cada um mede de um jeito": hipótese do exemplo. "Escreve a receita de cada bebida, com a quantidade de cada ingrediente": ação do dono. Função do termo: BaresSP, "documento que contém todas as informações relevantes sobre a preparação de uma determinada bebida", e "Liste todos os ingredientes necessários, incluindo as quantidades específicas de cada um." Termo: BaresSP (drinques) e Sebrae PR (restaurante). |
| f3 | "A conta para na bebida": hipótese. "Oferece uma porção que complementa o drinque": ação do dono. Função do termo: Stone, "oferecer produtos ou serviços que complementam a compra principal do cliente". O exemplo de lanchonete (hambúrguer e batata) não entra na fala. Porção no bar é decisão do dono: nenhuma fonte diz que bar vende porção para lucrar. |
| f4 | "Cada item sai separado": hipótese. "Junta num pacote, com um pequeno desconto": ação do dono. Função do termo: Stone, "Se o cliente comprar os itens juntos, ofereça um pequeno desconto ou um brinde especial." O percentual de combo que a BaresSP cita fica fora (sem link para estudo). |
| f5 | "Não sabe quanto cada pedido rende": hipótese do exemplo. "Divide o total vendido pelos pedidos": a conta do termo, Sebrae PR (18/06/2020): "valor monetário das vendas totais ... divididas pelo número de vendas". O exemplo em reais dessa página é dela e não entra. |
| f6 | Lição, com "tende a": sustentada pelas definições de f2 a f5. Nenhuma fonte diz quanto a receita escrita ou o ticket médio rende em lucro. |
| f7 | Pergunta, sem afirmação. |

**Termos não usados (não confirmados em `fontes.md`):** CMV aplicado a bar, dosador, dose no olho, happy hour como
estratégia, qualquer percentual de perda, custo, margem ou aumento de venda.

**Não afirmado (fora do Short):** que servir dose a mais ou drinque no capricho quebra ou tira lucro de um bar; que bares
fazem assim; qualquer número; qualquer coisa sobre boate; que a ficha técnica dá lucro, e quanto.

**Etiquetas com número** (1 a 4): ordem dos degraus, não dado. **Tela:** nenhum número, nenhum percentual.

## Humanizer

Passado nas falas (`humanizer-narracao`): sem "não é X, é Y", sem anúncio antes do ponto, sem trio forçado, sem
clichê de canal; o único "fecho" é a pergunta pedida. Nenhuma afirmação mudou em relação ao que foi listado acima.

## Pendências

- O dono valida este storyboard antes de voz e render, e escolhe o motor (3D, Flow ou Muse).
- Glossário de pronúncia: "ticket médio" (a voz pode ler "tiquete") e "combo". Conferir no `vp short checar`.
- Voz sintética: aviso na descrição e no Studio (`post.md`).
- Trilha: faixa baixa a aprovar no gate 3.
- Nada foi renderizado nem agendado.
