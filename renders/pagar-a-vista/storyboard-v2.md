# DUELO NO BALCÃO: À VISTA OU PARCELADO? (storyboard v2, 01/12)

Junta o roteiro do `storyboard.md` (v1) com a direção "duelo de faroeste" trazida pelo dono em 01/12. A conta, os
fatos e as hipóteses são os do v1 e do `conta.py`. Nada de voz nem render.

Duração estimada: ~42 s, ~98 palavras (os tempos reais saem da voz).

## Elementos fixos

- Contador no topo, como placa de madeira: **POTE · PARCELAS · DESCONTO**.
- Rodapé nas cenas com número: "EXEMPLO: 0,8% AO MÊS, LÍQUIDO · 1ª PARCELA EM 30 DIAS".
- Legenda por palavra no terço de baixo.
- Vila do `banco-vila-paes` com luz de fim de tarde ocre, chão de terra, poeira e fachadas de madeira.
- Duelistas: o padeiro (você) e o vendedor de chapéu, um de cada lado do balcão. Ninguém tem arma.

## Cenas

| # | Tempo | Fala | Tela | Contador | Som |
|---|---|---|---|---|---|
| 1 | 0–3,2 s | "Pagar à vista pode te fazer perder dinheiro." | Quadro 0: o saco bate na madeira e levanta poeira; corte para o rosto do padeiro; corte para o forno brilhando ao fundo. Em "perder dinheiro", as moedinhas que brotariam do saco se apagam | 1.200 · 0/12 · ? | pancada forte, madeira |
| 2 | 3,2–10 s | "O forno custa mil e duzentos. De um lado, tudo hoje. Do outro, doze de cem sem juros." | Dois cartazes de "procurado" caem e batem: "À VISTA" com o saco, "12 × R$ 100" com doze cartões. Cortes alternados entre os dois duelistas | 1.200 · 0/12 · ? | metal grave em cada cartaz |
| 3 | 10–15 s | "Parcelando, o dinheiro fica rendendo no pote, que paga cem por mês." | Pote de vidro gigante em primeiro plano; ao fundo, desfocado, o calendário vira; moedas brotam e uma nota sai a cada mês | desce · 1→12/12 · ? | relógio acelerando, moedas |
| 4 | 15–20 s | "Rendendo zero vírgula oito por cento ao mês, sobram sessenta e seis reais." | "PAGO" bate no forno; a câmera mergulha no pote até o fundo, onde os R$ 66 brilham | **66** · 12/12 · ? | carimbo, brilho |
| 5 | 20–27 s | "Volta. Com dez por cento de desconto, você economiza cento e vinte. Aí, à vista ganha." | Estalo de chicote e a fita rebobina até o balcão; cartaz "10% À VISTA"; a pilha de R$ 120 cresce e cobre de sombra a de R$ 66 | 1.200 · 0/12 · **10%** | chicote, rebobinar, tambor |
| 6 | 27–32 s | "Nesse exemplo, perto de cinco por cento empata. Abaixo, parcelar ganha." | Uma linha é riscada na poeira de 0% a 10%; o padeiro caminha devagar e crava a bota nos 5%; um lado "PARCELA", outro "À VISTA" | **5%** | riscos, baque da bota |
| 7 | 32–36,5 s | "Mas se gastar o pote ou atrasar, a vantagem pode sumir." | Meio segundo do padeiro tirando dinheiro do pote; o confete explode como fumaça colorida; ela baixa: pote seco, silêncio, e "ATRASOU" cai de uma vez | vazio · ✕ · 5% | confete, 0,5 s de silêncio, pancada seca |
| 8 | 36,5–42 s | "Antes de pagar, pergunte: quanto sai à vista?" | Os dois duelistas frente a frente, tela dividida em cima e embaixo; ninguém cai; no meio, "QUANTO SAI À VISTA?" | some | relógio para, sino de loja |

## Ajustes sobre a direção recebida

| Proposta | Como entra | Motivo |
|---|---|---|
| Detalhe extremo nos olhos | Close do rosto inteiro; testar num quadro antes | O rosto do boneco é pequeno e simples, e ele não aperta os olhos |
| Começar nos cortes de detalhe | Quadro 0 no saco batendo | O primeiro quadro mostra que o assunto é dinheiro |
| Rack focus | Fundo e pote desenhados em duas camadas, com o fundo borrado | Desfoque real pesa no render em CPU (a estimativa é de ~4 min a mais) |
| Espora ou chicote | Chicote feito com `swish-hard` | Não achei espora no kit |
| Tiro seco | Pancada seca do kit depois do silêncio | Não achei tiro no kit, e sem arma o vídeo fica leve |
| Cena 7 só com fumaça e pote seco | O padeiro aparece tirando o dinheiro antes | Sem isso não se vê por que o pote secou |
| Placas de lado na cena 6 | Mantidas junto da linha | "Abaixo, parcelar ganha" precisa de um lado marcado |
| Cena 8 (não veio) | Duelo sem vencedor, terminando na pergunta | A resposta do vídeo é "depende" |

## Som

O kit tem pancadas, tambores, metal, madeira, relógio, chicote por `swish`, sino de loja, moedas, confete e rebobinar
reverso. Sem música e sem vento: a tensão fica com relógio, tambor e silêncio.

## Fatos (conferidos em 01/12; não fichados em `data/episodes/`)

- Selic: "O Copom decidiu manter a taxa Selic em 13,75% a.a." (ata da 282ª reunião, 3 e 4/11/2026, PDF lido):
  https://www.bcb.gov.br/content/copom/atascopom/Copom282-not20261104282.pdf. Próxima reunião: 8 e 9/12.
- Imposto de renda, Lei 11.033/2004, art. 1º: 22,5% até 180 dias e 20% de 181 a 360 dias; a MP 1.303/2025, que
  mudaria a tabela, perdeu a vigência em 08/10/2025:
  https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/lei/L11033compilado.htm
- Conta: 13,75% ao ano = 1,08% bruto ao mês; líquido de 0,84% (IR 22,5%) a 0,86% (IR 20%). Os 0,8% líquidos do
  exemplo pedem uma aplicação que renda perto de 95% da Selic. Poupança e produtos específicos não foram conferidos.

## O que mudou na montagem (`short-v1/`)

- Duração real: 38,1 s (narração a 1,10, pausas ajustadas).
- "10% À VISTA" entra como cartaz desenhado na tela e vira "À VISTA GANHA".
- Cena 7: fumaça desenhada em 2D (as bolas 3D pareciam balões).
- Bonecos escondidos nos planos em que apareciam cortados na borda (abertura, forno e pilhas).
- `saida/v2.mp4` é a versão atual: os 197 quadros da abertura e das pilhas foram refeitos e emendados na v1.

## Pendente

- O dono assistir e ouvir a `saida/v2.mp4`.
- Antes de publicar: ver se a reunião do Copom de 8 e 9/12 mudou a taxa.
