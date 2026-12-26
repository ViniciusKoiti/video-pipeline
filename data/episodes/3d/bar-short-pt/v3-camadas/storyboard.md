# Storyboard v3 (camadas, rascunho para o dono): bar-short-pt

Short "como lucra", ~50 s, 9:16. Canal Cena e Economia. Pauta em `../pauta.md` (seção "Atualização (dono, 2026-12-09)");
fontes em `../fontes.md` (leitura de 2026-12-09). A v1 (`../storyboard.md`) e a v2 (`../v2-camadas/`) não foram alteradas.
Motor ainda a decidir pelo dono (pauta, decisão 1): a tabela segue a do 3D.

**Lição:** quem escreve a receita e mede o pedido enxerga a conta, em vez de adivinhar.
**Título:** BAR LUCRA SÓ COM BEBIDA?
**Degraus (só os quatro termos confirmados em `fontes.md`, nesta ordem):** venda cruzada → combo → ficha técnica → ticket médio.

**Contagem:** 143 palavras no total (f1 12, f2 10, f3 14, f4 21, f5 26, f6 23, f7 8, f8 16, f9 13). Passa um pouco do
teto de ~140 por 3 palavras; o corte possível, sem tirar degrau, é encurtar a f4 ("com um pequeno desconto" → "com desconto").
Ritmo previsto a ~2,9 palavras por segundo: ~50 s, dentro da faixa de 2,6 a 3,3 de `docs/forma-do-short.md` (item 3).
Os tempos são previsão; conferir no ffprobe da voz real.

## Forma da escada

Cada degrau segue a mesma ordem: "Só que…" (o que ainda falta ou dá errado **na peça que acabou de entrar**), "Então
você…" (a peça que o dono acrescenta) e o nome, depois da função. Por isso o "Só que" do combo fala do custo do combo,
e o da ficha fala de quanto o pedido cresceu, e não a causa da f1 de novo (que é a regra do jogo da f2).

A f1 diz por que a conta não fecha (vende só bebida) como hipótese do exemplo. A f2 é a regra do jogo: o cliente pede um
drinque e para. A f7 fecha a conta; a f8 é a lição em dois espelhos, com quem fecha a conta.

Variação da fórmula de nomear: "Isso se chama venda cruzada" (f3), "É o combo" (f4), "O nome disso é ficha técnica" (f5),
"Isso é o ticket médio" (f6). A escada continua a mesma; só o nome muda de forma.

## Elementos fixos

- **Medidor "SOBRA"** no alto, sem número: cai ao vermelho no gancho (f1), sobe a cada degrau, fica no verde na conta e na lição.
- **Etiquetas numeradas** "1 · VENDA CRUZADA", "2 · COMBO", "3 · FICHA TÉCNICA", "4 · TICKET MÉDIO". O número é ordem dos
  degraus, não dado.
- Rodapé em toda a duração: "Exemplo ilustrativo de como um dono pode montar um bar. Não é dado de nenhuma casa."
- Legenda em blocos de até 3 palavras, palavra falada em destaque, acima de y=1420 (`docs/forma-do-short.md`, itens 5 e 6).
- "Você" é o dono do exemplo ou a pergunta final; nunca fato sobre quem assiste.
- Sem marca, sem nome de casa, sem número na tela nem na fala.

## Tabela

| # | tempo (previsão) | fala | tela | medidor | som |
|---|---|---|---|---|---|
| f1 | 0,0–4,1 | Imagina que você abre um bar só de bebida. Não sobra nada. | balcão iluminado no quadro 0, só com copos de drinque, sem porção à vista; medidor cai ao vermelho | cai ao vermelho | efeito curto de abertura |
| f2 | 4,4–7,8 | Nesse bar, o cliente pede um drinque e para aí. | cliente no balcão pedindo um drinque; um copo só na frente dele | vermelho, parado | copo no balcão |
| f3 | 8,1–12,9 | Então você oferece uma porção que complementa o drinque. Isso se chama venda cruzada. | drinque e porção lado a lado; o cliente aceita a porção (cena do exemplo); ao "isso se chama", etiqueta "1 · VENDA CRUZADA" | sobe a amarelo | papel; ding na etiqueta |
| f4 | 13,2–20,4 | Só que o cliente pode recusar. Então você junta drinque e porção num pacote, com um pequeno desconto. É o combo. | o cliente hesita por um instante e depois pega o pacote com os dois itens (cena do exemplo); ao "é o combo", etiqueta "2 · COMBO" | sobe | clique curto |
| f5 | 20,7–29,7 | Só que você não sabe quanto custa o combo. Então você escreve a receita, com a quantidade de cada ingrediente. O nome disso é ficha técnica. | mão escrevendo uma ficha em texto, linhas "INGREDIENTE · QUANTIDADE", sem número; ao "é ficha técnica", etiqueta "3 · FICHA TÉCNICA" | sobe | caneta; ding na etiqueta |
| f6 | 30,0–37,9 | Só que a ficha não diz se o pedido cresceu. Então você divide o total vendido pelos pedidos. Isso é o ticket médio. | a ficha de um lado, com um ponto de interrogação sobre o pedido; ao "divide", a fórmula em texto "TOTAL VENDIDO ÷ PEDIDOS", sem número; ao "isso é", etiqueta "4 · TICKET MÉDIO" | sobe a verde-claro | caixa |
| f7 | 38,2–41,0 | Degrau a degrau, a conta tende a fechar. | as quatro etiquetas lado a lado, na ordem 1 a 4; os degraus acendem em sequência | verde | sai a trilha |
| f8 | 41,3–46,8 | Capricho fica na cabeça. Receita fica escrita. Quem fecha a conta é quem mede o pedido. | texto grande em duas linhas, "CAPRICHO FICA NA CABEÇA." e "RECEITA FICA ESCRITA."; a última frase entra em seguida, junto com a fala | verde, parado | acorde curto |
| f9 | 47,1–51,6 | Você pede a porção quando oferecem, ou fica só no drinque? Comenta aí. | balcão com o cliente diante de dois caminhos, "PORÇÃO" e "SÓ DRINQUE"; balão "COMENTA AÍ"; fim na última palavra | verde, parado | sai a trilha |

`hook` na f1, `invite` na f9; o resto `neutral` (`narracao.json`).

## Cuidados com o que se afirma

Fontes lidas (ver `../fontes.md`): BaresSP, "Ficha técnicas de drinks: Guia prático" (18/05/2023; guia de bar que vende
cursos, sem referências); Stone, "Cross selling e up selling" (27/02/2026; empresa de pagamentos, não fala de bar);
BaresSP, "Como aumentar as vendas e a fidelização em restaurantes e bares" (30/10/2025; texto de propaganda de empresa de
brindes); Comunidade Sebrae PR, "Ticket Médio: Como aumentar o meu faturamento" (18/06/2020) e "Como calcular Ticket médio:
Up-selling e Cross-Selling" (26/03/2022) (blog colaborativo, fala de restaurante).

| # | fonte ou marca de hipótese |
|---|---|
| f1 | Hipótese: "imagina que" é o exemplo do dono. "Vende só de bebida" e "não sobra nada" são o exemplo, não dado do setor. Nenhuma fonte liga bebida sozinha à perda (`fontes.md`, "O que não achei"). |
| f2 | Hipótese do exemplo: "o cliente pede um drinque e para aí" é o comportamento do cliente imaginado. Nenhuma fonte descreve o pedido de bar. |
| f3 | "Então você oferece uma porção": ação do dono. Função do termo, Stone: "oferecer produtos ou serviços que complementam a compra principal do cliente". O exemplo de lanchonete (hambúrguer e batata) não entra na fala. Porção no bar é decisão do dono: nenhuma fonte diz que bar vende porção para lucrar. Reação do cliente (aceita) é cena do exemplo. |
| f4 | "Só que o cliente pode recusar": hipótese do exemplo (a recusa é possível, não medida). "Junta drinque e porção num pacote, com um pequeno desconto": ação do dono. Função do termo, Stone: "Se o cliente comprar os itens juntos, ofereça um pequeno desconto ou um brinde especial". "Combo" confirmado em três páginas, uma de bar (BaresSP). O percentual de combo que a BaresSP cita fica fora (sem link para estudo). |
| f5 | "Você não sabe quanto custa o combo": hipótese do exemplo. "Escreve a receita, com a quantidade de cada ingrediente": ação do dono. Função do termo, BaresSP: "documento que contém todas as informações relevantes sobre a preparação de uma determinada bebida" e "Liste todos os ingredientes necessários, incluindo as quantidades específicas de cada um." Custo: "é possível calcular o valor de cada porção" (mesma página). Termo: BaresSP (drinques) e Sebrae PR (restaurante). |
| f6 | "A ficha não diz se o pedido cresceu": hipótese do exemplo, porque a ficha trata de receita e custo, não de quantos pedidos. "Divide o total vendido pelos pedidos": a conta do termo, Sebrae PR (18/06/2020): "valor monetário das vendas totais de uma empresa divididas pelo número de vendas", e "gasto médio por pedido". O exemplo em reais dessa página é dela e não entra. |
| f7 | Conta, com "tende a": sustentada pelas definições de f3 a f6. Nenhuma fonte diz quanto a conta rende em lucro. |
| f8 | Lição do exemplo, com a regra "quem mede o pedido": normativa, não dado do setor. Nenhuma fonte diz quanto a receita escrita ou o ticket médio rende. |
| f9 | Pergunta, sem afirmação. |

**Termos usados (confirmados em `fontes.md`):** venda cruzada, combo, ficha técnica, ticket médio. Função de cada um
tirada das citações acima; o nome vem depois da função.

**Termos não usados (não confirmados em `fontes.md`):** CMV aplicado a bar, dosador, dose no olho, happy hour como
estratégia, qualquer percentual de perda, custo, margem ou aumento de venda.

**Não afirmado (fora do Short):** que servir dose a mais ou drinque no capricho quebra ou tira lucro de um bar; que bares
fazem assim; qualquer número ou percentual; qualquer coisa sobre boate; que a ficha técnica ou o ticket médio dão lucro,
e quanto; que bar vende porção para lucrar.

**Etiquetas com número** (1 a 4): ordem dos degraus, não dado. **Tela:** nenhum número, nenhum percentual, nenhuma marca.

## Humanizer

Passado nas falas (`humanizer-narracao`): sem "não é X, é Y", sem anúncio antes do ponto, sem trio forçado, sem clichê
de canal, sem frase de efeito solta depois do ponto alto (a f8 é a lição pedida, com a f9 como pergunta). A f7 traz a
conta com "tende"; a f8 usa dois espelhos curtos ("fica na cabeça" / "fica escrita") porque a forma pede. Nenhuma
afirmação mudou em relação ao que está listado acima.

## Pendências

- O dono valida este storyboard antes de voz e render, e escolhe o motor (3D, Flow ou Muse).
- Se o dono quiser a resposta explícita ao título na fala ("não só com a bebida"), a f7 ganha seis palavras e passa de 149.
- Glossário de pronúncia: "ticket médio" (a voz pode ler "tiquete") e "combo". Conferir no `vp short checar`.
- Voz sintética: aviso na descrição e no Studio (`post.md`).
- Trilha: faixa baixa a aprovar no gate 3.
- Nada foi renderizado nem agendado.
