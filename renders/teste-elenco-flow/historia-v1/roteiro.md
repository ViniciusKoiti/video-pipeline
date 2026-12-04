# "Vale sempre pagar à vista?" em 4 clipes do Flow (roteiro v1, 01/12)

Mesma conta do Short 3D (`renders/pagar-a-vista/storyboard-v2.md`, conferida de novo com `conta.py`: a 0,8% ao mês
líquido, 1ª parcela em 30 dias, sobram R$ 66,17 e a virada é de 5,01% de desconto). Nada gerado, nenhum crédito gasto.
Aguarda aprovação do dono antes de gerar.

Papéis: PADEIRO = quem pensa em comprar o forno (o espectador); VENDEDOR = quem vende; CLIENTE = a amiga que faz a
pergunta certa. Ninguém tem arma. Falas curtas, uma pessoa de cada vez, último segundo sem fala.

## Resumo

| Clipe | O que acontece | Falas (palavras) | Créditos (360p) |
|---|---|---|---|
| 1 | Já existe: `clipe-v1.mp4`. Preço, "doze de cem" e a pergunta "E à vista, quanto sai?" | 3 (5, 6, 5) | 0 (feito) |
| 2 | Sem desconto, parcelar ganha: o dinheiro rende no pote e sobram R$ 66 | 3 (5, 6, 5) | 10 |
| 3 | Com 10% de desconto, à vista ganha (R$ 120); perto de 5% empata | 3 (6, 6, 6) | 10 |
| 4 | Gastar o pote ou atrasar apaga a vantagem; a pergunta final para quem assiste | 3 (8, 4, 8) | 10 |

Total: 30 créditos por rodada de 3 clipes, cerca de 40 s com o clipe 1. Cada repetição custa mais 10.

## O que a edição acrescenta (o Flow não escreve texto)

- Contador no topo, como no Short 3D: POTE · PARCELAS · DESCONTO (1.200 · 0/12 · ? no clipe 1; 66 no clipe 2; 120 e
  5% no clipe 3; vazio no 4).
- Rodapé nas cenas com número: "EXEMPLO: 0,8% AO MÊS, LÍQUIDO · 1ª PARCELA EM 30 DIAS" (é hipótese, e o rodapé a
  declara).
- Linha de 0% a 10% com a marca nos 5% e os lados "PARCELA" e "À VISTA" (o que a fala "abaixo, parcelar ganha"
  diria; fica só no texto para a fala caber nos 3 s).
- Legenda palavra a palavra tirada do texto das falas abaixo, depois de conferir que o Flow disse exatamente isso.
- Filtro PS2 no ffmpeg (menos resolução, pixel duro, ruído, cor quebrada), igual nos 4 clipes.
- Rótulo de conteúdo sintético na descrição e no Studio (voz e vídeo gerados). Licença `Generated` (ADR 007).

## Falas (texto exato que a legenda usará)

1. PADEIRO: "O forno custa mil e duzentos." · VENDEDOR: "Leva em doze de cem, sem juros!" · CLIENTE: "E à vista, quanto sai?"
2. VENDEDOR: "À vista é o mesmo preço." · CLIENTE: "Então parcelo. O dinheiro rende no pote." · PADEIRO: "Sobram sessenta e seis reais."
3. VENDEDOR: "E com dez por cento de desconto?" · CLIENTE: "Economiza cento e vinte. À vista ganha." · PADEIRO: "Perto de cinco por cento, empata."
4. PADEIRO: "E se eu gastar o pote ou atrasar?" · VENDEDOR: "A vantagem pode sumir." · CLIENTE (olhando para quem assiste): "Antes de pagar, pergunte: quanto sai à vista?"

Números sempre por extenso nas falas, para o Flow não ler errado.

## Bloco fixo (colado sem mudança no começo dos prompts 2, 3 e 4)

```
10-second vertical 9:16 video: an original early-2000s PlayStation 2 era 3D game cutscene at a bakery counter in a dusty western village. Low-polygon characters, low-resolution textures, simple warm lighting, light fog. Three original characters speak Brazilian Portuguese.

Characters (keep them identical in every shot):
- BAKER: chubby man, tall white chef hat, white apron, short brown hair. Warm, medium-pitched voice, worried and slow.
- SELLER: thin man, wide dark brown hat, maroon coat, thick black moustache. Deep voice, confident and fast salesman.
- CUSTOMER: young woman, yellow headscarf, blue dress, wicker basket on her arm. Higher-pitched voice, calm and suspicious.

Set (keep identical in every shot): one long wooden counter in the middle, a brick oven on the left side, a large glass jar full of gold coins standing on the counter, a wooden shop wall behind, a dusty street seen through the open door on the right.
```

Mudança em relação ao clipe 1: o balcão, o forno, o pote e a porta agora estão descritos, porque no plano aberto do
clipe 1 o forno sumiu e o balcão virou mesa. A cesta fica no braço (o Flow não pousou a cesta no teste).

## Rodapé fixo (colado sem mudança no fim dos prompts 2, 3 e 4)

```
Only one character speaks at a time, and only the speaking character moves the mouth. Speak the Portuguese lines exactly as written, with a Brazilian accent, not European Portuguese and not Spanish. "juros" sounds like "ZHOO-roos". "à vista" sounds like "ah VEES-tah". Say numbers as written in words.

Clean picture: no subtitles, no captions, no on-screen text, no signs with letters, no logos, no game interface, no numbers on screen. No music. Only the three voices and quiet ambient wind.
```

## Prompt do clipe 2 (miolo, entre o bloco fixo e o rodapé)

```
0-3s: medium shot of the SELLER leaning on the counter next to the jar of coins. He opens both hands, shrugs and says: "À vista é o mesmo preço."
3-6s: cut to a medium shot of the CUSTOMER. She taps the glass jar with one finger, looks at the camera-left and says: "Então parcelo. O dinheiro rende no pote."
6-9s: cut to a medium shot of the BAKER looking into the jar, small coins glow softly inside it. He says: "Sobram sessenta e seis reais."
9-10s: nobody speaks. The BAKER nods slowly.
```

## Prompt do clipe 3

```
0-3s: medium shot of the SELLER. He grins, taps the counter once and says: "E com dez por cento de desconto?"
3-6s: cut to a medium shot of the CUSTOMER counting on her fingers. She says: "Economiza cento e vinte. À vista ganha."
6-9s: cut to a wider shot with all three at the counter. The BAKER holds one flat hand over the counter like a scale and says: "Perto de cinco por cento, empata."
9-10s: nobody speaks. The SELLER shrugs with a small laugh.
```

## Prompt do clipe 4

```
0-3s: medium shot of the BAKER, worried, hands on the counter next to the jar. He says: "E se eu gastar o pote ou atrasar?"
3-5s: cut to a medium shot of the SELLER. He tilts his head and says: "A vantagem pode sumir."
5-10s: cut to a medium shot of the CUSTOMER looking straight at the camera, calm. She says: "Antes de pagar, pergunte: quanto sai à vista?" Then she raises one eyebrow and holds the look.
```

## Como gerar (quando você aprovar)

1. Gerar o clipe 2 em 360p, Omni 1.2 Flash, 9:16, só texto, uma tentativa.
2. Conferir: cortes nos tempos, personagens iguais aos do clipe 1, voz de cada um igual à do clipe 1 (a dúvida que
   decide se o Flow serve para série) e falas certas (Whisper quando a sonda de CPU ≤ 0,3 s; senão, sua escuta).
3. Só então gerar 3 e 4. Se o clipe 2 destoar do 1, parar e decidir com você antes de gastar mais.
4. Repetir um clipe só se falhar em fala ou personagem; limite de 2 tentativas por clipe sem nova autorização.

## Riscos que o roteiro não resolve

- Timbre e rosto podem mudar de um clipe para o outro (texto sozinho não trava; o teste do clipe 2 mostra).
- O Flow pode falar números ou "à vista" diferente do escrito; a legenda sairia errada, então cada clipe é conferido
  antes de entrar na montagem.
- A cliente olhar para a câmera no clipe 4 pode não sair; se não sair, a pergunta final fica na legenda e na fala sem o
  olhar.
- Conteúdo é exemplo com hipótese de taxa, não recomendação; a Selic pode mudar na reunião de 8 e 9/12.
