# "Minha Vinha é Herança": storyboard do clipe com Flow (versão enxuta, 10 clipes)

Estado em 2026-12-02: **os 10 clipes do Flow estão gerados (360p, 100 créditos, 1 tentativa cada) e ligados à música em `musicas.ts` (`fundos`).** Defeitos e conferência de cada clipe em `data/clipe/heranca/flow/geracao.txt`; candidatos a refazer: 6 (cena 3) e 9 (cena 2), com a ficha emoldurada no quadro. Tempos de
`letra.json` (conferidos de ouvido pelo dono, ver `LICENCAS.md`). A faixa tem 291,1 s.

## Intro cortada pela metade (2026-12-02)

A intro cantada ia de 0 a 40,6 s e agora vai de 0 a ~20,5 s (a faixa passa de 291,1 s para 271,0 s). `corte.json` tira
2,0 a 12,0 s (o miolo do pad, antes da banda entrar) e 20,8 a 30,9 s (a primeira "pergunta a Deus", que o verso
seguinte repete), com crossfade de 0,5 s e 0,2 s, em trechos quase mudos medidos pelo volume (50 ms), não ouvidos.
`scripts/ferramentas/clipe_cortar.py` refaz o MP3 (`minha-vinha-e-heranca-curta.mp3`) e a `letra.json` a partir de
`letra-completa.json` (a saída original de `clipe_tempos.py`, que `ajustes.json` continua descrevendo). **Os tempos da
tabela abaixo são os da faixa completa: a partir de 40,6 s, subtraia 20,1 s** (o clipe 1 fica em 0 a 10 s e agora
cobre os dois primeiros versos; os demais estão em `musicas.ts` já deslocados). A correção do início de "Quando"
(0,0 -> 12,2 s na faixa completa, erro do Whisper) está em `corte.json`.

## Como a tela se divide

- **Trechos com Flow:** o clipe fica no fundo (sem som; só o MP3 do Suno toca) e a letra desce para o terço de baixo,
  menor, com véu escuro atrás para ler. Estado em Cinzel dourada, Nabote em Anton.
- **Trechos sem Flow:** tipografia em tela cheia, como nos clipes anteriores.
- **O gancho "A minha vinha é herança"** (135,8 a 138,2 s e 237,1 a 239,6 s) fica sempre em tela cheia sobre o
  fundo vermelho, fora dos blocos de Flow.
- **Ainda não existe no código** a camada de vídeo de fundo da `Clipe.tsx`. Entra depois do teste de 3 clipes, porque a
  legibilidade da letra sobre o vídeo só se decide vendo.

## Clipes (cada um de 10 s; 100 créditos em 360p, 300 em 720p)

| # | Entra em | Seção e versos | Cena |
|---|---|---|---|
| 1 | 0,0 s | Intro (verso 0) | Nabote, de costas no alto do morro, olha a vinha ao entardecer; a sombra de um palácio colonial se alonga sobre as parreiras |
| 2 | 40,6 s | Beat Drop (sem letra) | O palácio sobre a colina, muralha alta; do alto, uma figura de manto escuro e coroa pesada, rosto na sombra (o Estado, da ficha), olha a vinha |
| 3 | 50,6 s | Beat Drop (sem letra) | O Estado (ficha) desce a estrada de terra, com um pergaminho, até o portão de madeira da vinha; Nabote o espera de pé, braços cruzados |
| 4 | 121,0 s | Refrão 1, versos 25–28 | Nabote firme no meio da vinha, descalço; plano das raízes entrando na terra; a mão dele toca um cacho |
| 5 | 141,0 s | Refrão 1, versos 33–36 | O Estado estende o pergaminho; Nabote recusa com a mão aberta; o vento move as videiras |
| 6 | 183,0 s | Ponte, versos 48–51 | Sala de pedra, mesa alta, duas testemunhas apontando o dedo (sem rosto detalhado); Nabote de pé, sozinho, no centro. Sem violência |
| 7 | 204,4 s | Solo (sem letra) | Tempestade sobre o palácio e sobre a vinha; relâmpago; as videiras balançam e continuam de pé |
| 8 | 222,4 s | Refrão final, versos 54–57 | Amanhecer dourado sobre a vinha; Nabote de pé entre cachos maduros |
| 9 | 242,4 s | Refrão final, versos 62–65 | Gente comum do sertão (mulheres, homens, crianças) caminha pela vinha e para ao lado de Nabote |
| 10 | 276,0 s | Outro, verso 72 e fade | Nabote sozinho sob a latada ao crepúsculo, uma nota longa de sanfona; plano final da vinha |

Sem Flow (tipografia): verso 1 e pré-refrão (60 a 91 s), interlúdio (91 a 121 s), meio do refrão 1 (131 a 141 s),
verso 2 (153 a 181 s), resto da ponte, meio do refrão final (232 a 242 s) e o canto do outro (254 a 276 s).
O que sobrar de solo (214 a 222 s) segura o último quadro do clipe 7 em câmera lenta.

## Estilo visual (a decidir pelo dono; recomendo A)

- **A. Xilogravura de cordel animada:** tinta preta sobre papel cor de osso, acentos em vermelho e dourado, o que
  casa com as cores do Nabote e com o "cordel" do outro. Não testado: o Flow pode não segurar o estilo.
- **B. Visual PS2 low-poly:** o que o `short-flow` já provou; esconde o 360p, mas destoa do resto do Nabote.
- **C. Pintura realista sépia:** mais séria, mais cara em 720p.

## Bloco fixo (colado sem mudança em todo prompt; a preencher com o estilo escolhido)

> Estilo: [ESTILO ESCOLHIDO]. Paisagem de sertão seco com uma vinha em fileiras; palácio colonial de pedra clara numa
> colina; luz baixa de fim de tarde, exceto onde dito. Nabote: homem sertanejo de meia-idade, chapéu de palha,
> camisa de algodão cru, calça de brim, barba curta grisalha, mãos calejadas. O Estado: figura alta de manto escuro
> longo e coroa pesada, rosto sempre na sombra, sem traços reconhecíveis.

**Rodapé fixo:** sem texto na tela, sem fala, sem canto, sem música; som ambiente baixo (vento, passos, folhas); nenhuma
pessoa real nem famosa; sem marcas, bandeiras com emblema ou símbolos de partido.

## Fichas de personagem (geradas em 2026-12-02; o dono aprova antes dos clipes)

Imagem gerada pelo dono no app do Gemini (ADR 007, emenda de 2026-11-14), em `data/clipe/heranca/fichas/` (fora do Git):

1. `ficha-teste-curto.png` (**aprovada pelo dono em 2026-12-02**): **Nabote**, de frente, com enxada, chapéu de palha, camisa de algodão de mangas dobradas,
   calça remendada e sandálias; sem barba. Fica como a ficha do Nabote.
2. `ficha-estado-unico.png` (**aprovada pelo dono em 2026-12-02**): **o Estado**, de frente, manto escuro pesado, coroa grande com detalhes em vermelho,
   rosto em sombra preta, mão apoiada numa espada.

Ambas em xilogravura de cordel (preto sobre papel cor de osso, moldura, acentos vermelhos). O Flow só recebe a imagem
como ingrediente depois de aprovada. **O Gemini errou todos os pedidos de folha com três vistas** ("I encountered an
error…", 5 falhas em 2 prompts e 2 tamanhos); pedido de uma figura só funcionou de primeira. Ficam 7 conversas
"Cordel Character…" no histórico do Gemini do dono.

## Direitos e regras

- Cada clipe é ativo `Generated`, `provider: original`, `media: clip` (emenda de 2026-11-26 da ADR 007): `origin` com
  gerador, modelo e projeto do Flow; `usage_notes` com o prompt e a conferência de pessoas, marcas e texto.
- Uso comercial sem liberação escrita do Google é decisão de risco do dono (`data/benchmarks/termos-google-flow.md`).
- Descrição e Studio com o rótulo de conteúdo sintético (música e cenas geradas por IA).
- Crédito é gasto: máximo 2 tentativas por clipe, só com autorização e custo dito antes; nunca comprar crédito.
- Teste primeiro: clipes 4, 5 e 8 em 360p (30 créditos), para ver estilo, rosto e legibilidade da letra.
