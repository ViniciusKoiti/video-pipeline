# À VISTA SEMPRE? FAÇA ESSA CONTA (storyboard v1, 01/12)

Short 9:16, 3D low-poly em three.js, mesma vila e mesmo padeiro do `renders/banco-vila-paes/short-v1/`.
Nada de voz nem render. Duração estimada: ~40 s, ~94 palavras (os tempos reais saem da voz).

## Elementos fixos

- Contador no topo: **POTE · PARCELAS · DESCONTO**.
- Rodapé pequeno nas cenas com número: "EXEMPLO: 0,8% AO MÊS, LÍQUIDO · 1ª PARCELA EM 30 DIAS".
- Legenda por palavra no terço de baixo.

## Cenas

| # | Tempo | Fala | Tela | Contador | Som |
|---|---|---|---|---|---|
| 1 | 0–3 s | "Pagar à vista pode te fazer perder dinheiro." | De baixo para cima: o padeiro joga o saco inteiro no balcão da loja; moedinhas que iam brotar dele se apagam no ar | 1.200 · 0/12 · ? | pancada no quadro 0, moedas |
| 2 | 3–9 s | "O forno custa mil e duzentos. Tudo hoje, ou doze de cem sem juros?" | Rebobina um instante; forno no centro, placa "À VISTA" com o saco e placa "12 × R$ 100" com doze cartões em fila | 1.200 · 0/12 · ? | pops nas duas placas |
| 3 | 9–14 s | "Parcelando, o dinheiro fica rendendo no pote, que paga cem por mês." | Pote de vidro grande; moedinhas brotam dentro; a cada mês uma nota voa até o vendedor; calendário vira cada vez mais rápido | desce · 1→12/12 · ? | moeda a cada mês |
| 4 | 14–19 s | "Rendendo zero vírgula oito por cento ao mês, sobram sessenta e seis reais." | Carimbo "PAGO" no forno; câmera desce até o fundo do pote, onde sobram R$ 66 brilhando | **66** · 12/12 · ? | carimbo, brilho |
| 5 | 19–26 s | "Volta. Com dez por cento de desconto, você economiza cento e vinte. Aí, à vista ganha." | Fita rebobina até o balcão; placa "10% À VISTA"; pilha de R$ 120 cresce ao lado da pilha de R$ 66 e fica dourada | 1.200 · 0/12 · **10%** | rebobinar, tambor |
| 6 | 26–31 s | "Nesse exemplo, perto de cinco por cento empata. Abaixo, parcelar ganha." | O chão vira uma régua de 0% a 10%; o padeiro anda até a bandeira nos 5%; esquerda "PARCELA", direita "À VISTA" | **5%** | passos, marco |
| 7 | 31–35 s | "Mas se gastar o pote ou atrasar, a vantagem pode sumir." | O padeiro mete a mão no pote para a festa (confete da vila); o pote seca; a próxima parcela fica vermelha, "ATRASOU"; tudo cinza | vazio · ✕ · 5% | confete, corte seco |
| 8 | 35–40 s | "Antes de pagar, pergunte: quanto sai à vista?" | Tela dividida em cima (à vista) e embaixo (parcelado); no meio fica "QUANTO SAI À VISTA?" | some | brilho final |

## A conta (`conta.py`)

Forno de R$ 1.200, o mesmo valor guardado, 12 parcelas de R$ 100 sem juros.

| Rendimento líquido ao mês | Sobra no fim (1ª em 30 dias) | Desconto que empata | Empata, 1ª parcela na compra |
|---|---:|---:|---:|
| 0,5% | R$ 40,46 | 3,18% | 2,69% |
| **0,8%** | **R$ 66,17** | **5,01%** | 4,25% |
| 1,0% | R$ 83,94 | 6,21% | 5,27% |

## Fatos e hipóteses

- Selic em 13,75% ao ano na reunião do Copom de 3 e 4/11/2026 (só resumo de busca, página não aberta):
  https://www.bcb.gov.br/content/copom/atascopom/Copom282-not20261104282.pdf
  A próxima reunião é em 8 e 9/12/2026.
- 0,8% líquido é **exemplo**: 13,75% ao ano dá cerca de 1,08% bruto ao mês; falta conferir a alíquota do imposto de
  renda e que aplicação chega perto disso.
- "A vantagem pode sumir" no atraso: juros de atraso não buscados; por isso o "pode".
- Não cita produto nem recomenda aplicação.

## Pendente

- Validação do roteiro e das cenas pelo dono.
- Conferir a página do Banco Central e o imposto antes de publicar.
