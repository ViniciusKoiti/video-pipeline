# Storyboard (rascunho, não validado): academia-loop-pt

Terceiro Short "como lucra" do Cena e Economia e segundo no formato de 28 s com loop. Roteiro, HUD e telas vieram
prontos de uma ferramenta, colados pelo dono em 2026-12-15 ("vamos fazer um video nesse sentido"), no mesmo molde do
`rodizio-loop-pt` (aprovado e postado em 13/12). As falas abaixo são as do dono, só divididas em sete para a voz e
os cortes. Lastro em `fontes.md`.

**Lição:** a academia ganha com quem paga e não vai; quem aparece custa luz, aparelho e espaço.
**Título provisório:** ACADEMIA TORCE PRA VOCÊ FALTAR (alternativas no `post.md`).
**Duração alvo:** 28 a 31 s (93 palavras; a duração real da voz manda).
**Loop:** a última fala ("…e fica no sofá. É por isso") corta seco para o quadro 0, que começa em "que a academia
torce pra você não ir treinar". Na volta, a frase fecha: "É por isso que a academia torce…" (mesma emenda do rodízio).

## Elementos fixos

- **HUD estilo tycoon, sem número** (o roteiro colado trazia 100% e 30%): barra **LOTAÇÃO** no alto à esquerda (verde
  → vermelho piscando, com alerta) e barra **LUCRO** no alto à direita (vermelho → verde brilhando), dentro da área
  segura (topo 288 px).
- Cenário: academia low-poly vista de cima, em isométrico, iluminada: 4 esteiras, 2 bancos de supino, catraca na
  entrada, balcão da recepção, porta para a rua. Segundo cenário: a sala de casa com sofá e TV.
- Bonecos do Kenney (CC0, os mesmos do rodízio); aparelhos, catraca, calendário, cartão e cofre feitos em cena
  (Original). Balões de raiva desenhados em 2D, não como emoji de fonte.
- Legenda em blocos de até 3 palavras, palavra falada em amarelo, acima de y=1420 (forma, itens 5 e 6).
- Sem rodapé nem fonte citada (decisão do dono, 2026-12-15: "não precisamos citar nesse caso").
- Câmera troca de enquadramento a cada 2 a 3 s; nenhum plano parado por mais de 3 s.

## Tabela

Tempos estimados a ~3,2 palavras/s; a montagem segue o `tempos-final.json`.

| # | tempo | fala | tela | LOTAÇÃO | LUCRO | som |
|---|---|---|---|---|---|---|
| f1 | 0,0–2,7 | que a academia torce pra você não ir treinar. | plano alto e iluminado da catraca com gente passando; câmera desce para a fila (quadro 0 casa com o fim do loop: LUCRO cheio) | sobe | cheia, começa a cair | whoosh curto |
| f2 | 2,8–7,0 | Se todo mundo que paga mensalidade aparecesse no mesmo dia, o lugar simplesmente travava. | dezenas de bonecos passam juntos pela catraca; filas atrás das 4 esteiras e dos 2 supinos; balões de raiva sobem; no "travava", a catraca trava com um estalo | explode no vermelho, pisca com alerta | despenca | passos em massa, buzina de alerta, estalo |
| f3 | 7,1–12,7 | Por isso o modelo funciona no overbooking: eles vendem planos pra muito mais gente do que cabe lá dentro. | placa flutuante "OVERBOOKING"; zoom out: fila enorme na rua entrega moedas na recepção, só uma parte passa pela catraca | volta ao amarelo | moedas voam ao caixa, começa a subir | ding, caixa registradora, moedas |
| f4 | 12,8–17,8 | A conta só fecha porque a maioria se matricula em janeiro, treina duas semanas… e some. | calendário 3D gira JAN → FEV → MAR; metade dos bonecos lá dentro fica translúcida e some com um pop (pausa planejada antes de "e some") | cai ao verde | sobe | virar de folhas, pops |
| f5 | 18,0–20,0 | Mas o débito automático continua firme. | catraca vazia; à frente dela, um cartão de crédito cospe notas "R$" mês a mês | verde, baixa | sobe rápido | caixa registradora em sequência |
| f6 | 20,1–24,1 | Sem você lá, não gasta luz, não desgasta aparelho e não ocupa espaço. | três cortes rápidos: lâmpada apagada, esteira parada, banco vazio, cada um com um selo verde | verde | quase cheia | três toques secos |
| f7 | 24,2–29,4 | Na academia, o melhor cliente é o que paga… e fica no sofá. É por isso | corte para a sala: boneco relaxado no sofá comendo pipoca; o cartão voa da carteira dele para o cofre da academia; placa "LUCRO LIMPO"; no "É por isso", corte seco para o quadro 0 | verde | 100%, brilha com estrelinhas | acorde de vitória curto, corta seco |

Palavras: 93 (f1 9, f2 14, f3 19, f4 16, f5 6, f6 13, f7 16). Pausas planejadas: antes de "e some" (f4) e antes de
"e fica no sofá" (f7), ~0,3 s cada, abaixo do limite de 0,5 s da forma (item 3).

## Exceções a `docs/forma-do-short.md` e à skill `roteiro-como-lucra` (decisão do dono, 2026-12-15)

O risco foi apontado uma vez (frase de janeiro sem fonte; lastro só de academias dos EUA) e o dono decidiu: "não
precisamos citar nesse caso". Cada exceção vale só para este Short.

| Regra | O que este Short faz | Motivo |
|---|---|---|
| "Você" é o dono do negócio, como hipótese | "você" é o aluno, e a fala afirma sobre "a academia" em geral | roteiro do dono |
| Afirmação sem fonte vira hipótese | "a maioria se matricula em janeiro, treina duas semanas… e some" fica como está | decisão do dono |
| Item 7: ressalva no rodapé | sem rodapé e sem fonte na descrição | decisão do dono; quadro limpo, como no rodízio |
| Item 8 e ADR 028: pergunta falada no fim | sem pedido falado; a pergunta vai ao comentário fixado | o fim corta para o começo (loop) |

## Cuidados com o que se afirma

- **Com fonte lida:** "vendem planos pra muito mais gente do que cabe" (Sherwood: 7.262 sócios por unidade para
  lotação de 200 a 350, numa rede dos EUA); o modelo depender de quem não vai (Sherwood; F36); o débito que continua
  depois da última ida (F33, F34, F43); muita gente desistir cedo (F55, F56).
- **Termo:** "overbooking" é usado no mercado de academias brasileiro (TotalPass), mas lá como **problema** de lotação.
  A fala o trata como o modelo. É a leitura do roteiro, não da fonte.
- **Sem fonte:** "a maioria se matricula em janeiro" (nada diz que é a maioria; F46 só mostra a base maior no 1º
  trimestre) e "treina duas semanas" (número do roteiro). Ficam como estão, por decisão do dono.
- "Luz, aparelho, espaço" é lógica de custo por ida (F37), sem número. "O melhor cliente é o que fica no sofá" é a
  provocação do vídeo, não um dado.
- Sem marca, sem nome de rede na tela ou na fala. Dinheiro é exemplo, nunca recomendação.

## Voz e ritmo (mesma receita do `rodizio-loop-pt`)

- Caio (Azure) com `<empolgacao>` na fala inteira, sem `firme`; `velocidade` ~1,20, `pausa_ms` 120, 150 ms entre
  falas, 60 ms depois da última (sem cauda: o vídeo acaba na palavra e volta ao quadro 0).
- Glossário: "overbooking" → `ôverbúkin` (IPA `ovɛɾˈbukĩ`) em `voice/glossary.json`; o `vp short checar` passou sem
  aviso.
- **Resultado (2026-12-15):** uma tomada só, com 36,9 s de fala crua. Depois do `vp short ritmo` ficaram **30,8 s**,
  3,0 palavras/s (93 palavras), nenhum silêncio de 0,25 s ou mais dentro das falas e 86 ms depois da última palavra.
  As duas pausas planejadas ("…e some", "…e fica no sofá") ficaram de fora: as vírgulas já dão a respiração, e o ritmo
  rápido é o pedido para Short de negócios.
- `ouvido` do Whisper igual ao roteiro em todas as falas, salvo "toce" no lugar de "torce" (f1). Pela fala rápida,
  deve ser o reconhecedor; não houve outra tomada. **Conferir na escuta.**

## O que mudou na montagem (quadros de teste em `short-v1/saida/folha-teste1..3.png`)

- Cena nova em `short-v1/cena.js`, com a estrutura do `rodizio-loop-pt`. Elenco: os 13 bonecos do Kenney Mini
  Characters 2.0 (CC0), clonados em 36 alunos, mais a recepcionista e o "você" do sofá, com as proporções esticadas do
  rodízio. O boneco de terno não vai ao supino.
- A academia é vista do alto, com câmera longe e fov 34, para dar o ar de isométrico. Ficam numa sala só: 4 esteiras
  de frente para a câmera, 2 supinos com gente deitada erguendo a barra, halteres, bebedouro, espelhos e lâmpadas
  pendentes. Na frente, a catraca de tripé e o balcão da recepção abrem para a calçada, sob o letreiro ACADEMIA.
- f2: a multidão entra correndo pela catraca, faz fila diante das esteiras e dos supinos, e os balões de raiva
  sobem. No "travava", seis ficam presos na catraca, a luz dela pisca em vermelho e aparece o selo "TRAVOU!".
- f3: a placa OVERBOOKING aparece pendurada. A fila de 20 pessoas vai da calçada ao balcão; cada uma paga com uma
  moeda que voa até o caixa, e de cada três que pagam, uma entra e duas vão embora.
- f4: o calendário cresce no "conta" e vira de JAN para FEV no "treina" e para MAR no "semanas". No "janeiro" a
  academia enche; desde o "semanas", metade do elenco vai ficando translúcida, e no "some" eles somem com um puf.
- f5: um cartão de débito flutua na frente da catraca vazia e solta notas de R$ até o caixa, com os selos "DÉBITO
  AUTOMÁTICO" e "TODO MÊS", cujo mês vai trocando.
- f6: três closes, um da lâmpada que apaga, um da esteira parada e um do banco vazio. Cada palavra-chave acrescenta
  uma linha à lista "SEM GASTO DE LUZ", "SEM DESGASTE", "ESPAÇO LIVRE".
- f7: na sala, "você" está no sofá com um balde de pipoca. No "melhor" entram a coroa e o selo "MELHOR CLIENTE"; no
  "paga", o cartão voa do bolso até a barra LUCRO; no "sofá", a placa "LUCRO LIMPO" e o brilho na barra cheia.
- HUD: as barras LOTAÇÃO e LUCRO, sem número. A de LOTAÇÃO ganha borda vermelha piscando e um alerta "!" quando passa
  de 90%. No quadro 0, LUCRO está cheio, como no fim, para o loop.

## Som

Efeitos do SFX Kit (CC0). Trilha: a "Champion" (Telecasted, Biblioteca de Áudio do YouTube), a do rodízio em loop,
~12 dB abaixo da voz, só no YouTube; o corte para o Reel sai sem ela.

## Render (2026-12-16)

- O vigia esperou a sonda de CPU passar (0,14 e 0,13 s às 00h24), e o `render.py video v1` levou 23,6 min, a 1,5 s
  por quadro. São 925 quadros, 76 efeitos e 30,8 s, em 1080×1920 a 30 fps.
- O `v1`/`v1-champion` saiu com pico de −1,2/−1,4 dBTP. O áudio foi refeito com `TP=-2.0`, e o `v1b.mp4` (sem
  música) e o `v1b-champion.mp4` (com a "Champion" a −17,5 dB, entrando em 17,89 s) ficaram em −14,1 LUFS, com pico
  de −1,8/−1,7 dBTP. Folha: `short-v1/saida/folha-v1.png`.
- YouTube: `v1b-champion.mp4`. Reel: `v1b.mp4` (a faixa da Biblioteca de Áudio só vale no YouTube).

## Pendências

- Dono pediu para postar em privado (16/12). Falta: assistir e ouvir no Studio ("toce" na f1), marcar o sintético, fixar o
  comentário e decidir quando tornar público.
- Leitura de 7 e 28 dias contra o `rodizio-loop-pt` (formato igual, tema novo).
