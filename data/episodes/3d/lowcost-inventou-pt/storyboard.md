# Storyboard: lowcost-inventou-pt

Segundo Short da série "Você acabou de inventar" (E42 do banco do Cena e Economia), no molde do
`cassino-inventou-pt`. A série é entretenimento por decisão do dono (2026-12-16): sem fichas, fontes nem nome técnico,
e tudo como hipótese do "você". Pedido do dono em 2026-12-17: "Faça o low cost com muse por favor". O visual sai do
Muse, como no `loja-roupa-loop-pt`, e não do three.js.

**Título:** PASSAGEM DE 99: VOCÊ INVENTOU A LOW-COST (alternativas em `post.md`).
**Duração:** 29,4 s de voz, com 87 palavras (3,0 palavras/s). O vídeo corta 0,28 s depois do "low-cost", para o replay.

## Falas (texto do `renders/serie-acabou-de-inventar/roteiros.md`, sem a pergunta final, como no cassino)

| # | tempo | fala | plano do Muse | pílula | MARGEM |
|---|---|---|---|---|---|
| f1 | 0,12–3,87 | E se você criasse uma passagem aérea de noventa e nove reais? | 0,0–4,0: nascer do sol, a fundadora ergue o bilhete diante do avião; texto grande "PASSAGEM A R$ 99?" até 2 s | PASSAGEM A R$ 99 | 30% |
| f2 | 4,02–6,30 | Só que, nesse preço, cada voo dá prejuízo. | 6,3–8,7: na cabine larga, o sorriso some e as moedas escapam do bagageiro | ❌ VOO NO PREJUÍZO | cai a 4%, borda vermelha |
| f3 | 6,45–10,45 | Então você aperta os assentos, e cabe mais gente no mesmo avião. | 10,1: fileiras de poltronas · 13,0 no "cabe": passageiros lado a lado · 16,6 no "no": a fundadora sorri na cabine lotada | ⚙️ ASSENTO APERTADO → ✅ MAIS GENTE POR VOO | 40% |
| f4 | 10,60–15,25 | Mas mala pesa, e peso gasta combustível. Então você cobra pela mala. | 20,05–24,85: a mala pesada na balança; o cartão na maquininha no "cobra" | ❌ MALA GASTA COMBUSTÍVEL → ⚙️ MALA COBRADA | 55% |
| f5 | 15,40–19,06 | A taxa do aeroporto central é cara? Você pousa na cidade vizinha. | 25,96–29,77: pouso no aeroporto pequeno; passageiros a pé, a cidade grande lá longe | ❌ AEROPORTO CARO → ⚙️ CIDADE VIZINHA | 70% |
| f6 | 19,21–24,48 | E o lanche ainda come a sua margem. Então você para de dar lanche e vende a água a quinze reais. | 30,06–35,48: o carrinho no corredor, o cartão e a garrafinha de água com cara de espanto | ❌ LANCHE COME A MARGEM → ⚙️ ÁGUA A R$ 15 | 90% |
| f7 | 24,63–29,14 | Parabéns: você acabou de inventar a companhia aérea low-cost. | 35,96–40,03 a 0,85×: o avião decola ao anoitecer, e a fundadora assiste de braços cruzados | 🏆 COMPANHIA LOW-COST (no "low-cost") | 100%, dourada |

## Exceções e cuidados

- Mesmas exceções do cassino: sem rodapé e sem pergunta falada (fim seco). A pergunta vai ao comentário fixado.
- Preços ("noventa e nove reais", "quinze reais") são do roteiro do dono, ditos como hipótese do "você". Não são o
  preço de nenhuma companhia.
- Sem companhia real, logo, nome ou matrícula: o avião do Muse é branco com uma faixa azul-petróleo. A folha não mostra
  texto legível no bilhete, na balança, na maquininha nem na garrafinha. Isso ainda precisa do olhar do dono no vídeo.
- Os personagens são pessoas realistas geradas por IA. Marcar conteúdo sintético no Studio.

## Voz

Caio (Azure) com `<empolgacao>` em f1–f6. Em f7 a ênfase fica só em "companhia aérea low-cost", a receita do cassino.
O glossário tem "low-cost" → "lou cóst" (sem IPA, que deixou ruído no cassino). O Whisper ouviu tudo igual ao
roteiro, inclusive "low cost". `pausas.json`: velocidade 1,15 e 280 ms depois da última. Uma tomada só.

## Muse

Um pedido (`muse/p1-video.txt`), 4 takes de 10 s, sem fala, música nem texto, numa conversa lateral nova (side chat
`7d34fa69-…`). Saiu em ~7 min o `muse/muse-v1.mp4` (720x1280, 24 fps, 40,07 s; registro em `muse/muse-v1.json`).

## Montagem e saída

`short-v1/montar.py` (base: loja de roupa), com barra MARGEM e pílulas no desenho do cassino, legenda Inter Black em
y=1320 e 38 efeitos do SFX Kit. "Champion" a −17,5 dB só no YouTube.
- `short-v1/saida/preview-v1.mp4` (YouTube): 1080x1920, 30 fps, 29,43 s, −14,2 LUFS, pico −1,7 dBTP.
- `short-v1/saida/preview-v1-reel.mp4` (Reel, sem música): −14,2 LUFS, pico −1,7 dBTP.
- Folha: `short-v1/saida/folha-v1.png`.

## Pendências

- Dono pediu "poste hoje por favor e privao" (17/12): agendado privado no YouTube, 17/12 13h (ver `post.md`). Falta
  assistir e ouvir (o "low-cost", os preços falados, texto embaralhado no bilhete, na maquininha ou na garrafinha).
