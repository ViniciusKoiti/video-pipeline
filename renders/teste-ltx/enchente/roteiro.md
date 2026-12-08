# A enchente — piloto da capivara construtora

**Estado (2026-11-30): rascunho com reações de voz em `out/enchente-v5.mp4` (33,2 s), à escuta do dono.** Short 9:16, sem
fala, para um canal separado no YouTube. Ficção. Nada publicado.

**História em uma linha:** a água invade a casa, a barreira de pedras falha, uma garça dá a ideia e a capivara ergue a
casa sobre estacas.

## Ficha da personagem

Parte do desenho que o canal Cena e Economia já usa
(`data/cache/teste-gemini-capivara-2026-11-13/refs/capivara-kit-folha.png`).

| Item | Como é |
|---|---|
| Pelo | terracota `#A8593C`; focinho arredondado mais escuro `#8C4532` |
| Cabeça | grande, orelhas pequenas e redondas, olhos ovais escuros, sobrancelhas que carregam a emoção |
| Roupa | camiseta mostarda `#E0B13B`, bermuda azul-petróleo `#2F6178`, pés descalços |
| Novo nesta linha | cinto de couro com um martelo de madeira |
| Traço | cor chapada com contorno escuro grosso; o fundo é pintado em guache, para a personagem se destacar |
| Emoção | sem boca falante: susto nas sobrancelhas e olhos, desânimo nas orelhas, alívio nos olhos fechados |

Elementos fixos: casa de tábuas claras com telhado de palha, janela redonda e porta lisa; cesta com cenouras e um
repolho; garça branca de pernas longas.

## Cenas

| Cena | Tempo | Papel | O que se entende sem fala | Som | Reprova se |
|---|---|---|---|---|---|
| E1 | 0–3 | problema | a casa alagou e a comida está indo embora | água batendo | a cesta ou o susto não aparecem |
| E2 | 3–9 | causa | a chuva na montanha encheu o rio, que vem para a casa | chuva e trovão | não dá para seguir nuvem → rio → casa |
| E3 | 9–17 | tentativa que falha | barrar a água com pedras não funciona | correnteza, pedra | a água não atravessa |
| E4 | 17–22 | ideia | a garça fica seca porque o corpo está acima da água | água calma, gota | as pernas longas não se destacam |
| E5 | 22–29 | solução | estacas fincadas | duas marteladas | o martelo não acerta a estaca |
| E6 | 29–36 | solução | o piso vai por cima das estacas | tábua assentando | a tábua flutua ou atravessa |
| E7 | 36–43 | solução | a casa está no alto | palha e água | a casa muda de aparência |
| E8 | 43–51 | prova | chove de novo, a água passa por baixo e a capivara toma chá | chuva e trovão | a água toca o piso |

Em todas: mesma roupa, mesmas cores, sem texto, sem personagem a mais, mãos sem deformação.

## Como gerar as imagens

1. Gere primeiro a **ficha**: anexe a folha da capivara e cole o primeiro bloco de `prompts-imagem.md`.
2. Escolha a versão boa. Ela vira o anexo de todas as cenas.
3. Para cada cena, anexe a ficha e cole o bloco. De E3 em diante, anexe também a imagem aprovada de E1, para a casa
   não mudar.
4. Salve em `quadros/` como `E1.png` a `E8.png`, em 9:16.

## Publicação (rascunho)

- Título: **RISING WATER: BUILD HIGHER!**
- Alternativa: **FLOODED HOME? LOOK UP!**
- Descrição: `A capybara, a flood and one idea. Animation made with AI.`
- Público: geral, não infantil (decisão sua; ver os fatores do YouTube antes de declarar).

## Custo e o que falta

- 8 clipes: cerca de US$ 0,70 do crédito do Modal, ou US$ 1,40 com duas tentativas (média medida na muralha: US$ 0,087
  por clipe, só texto; com imagem inicial ainda não foi medido).
- O programa precisa passar a imagem inicial no `::video` (pequena mudança em `modal_ltx.py`) e falta uma montagem sem
  narração.
- O acervo de efeitos do projeto (SFX Kit, CC0) tem respingo, gota, trovão, pancada e madeira. **Não tem chuva nem
  rio**: precisa de fonte com licença registrada.

## Reações da capivara (2026-11-30)

Pedido do dono depois da v2 ("efeitos sonoros referentes ao sentimento da capivara"). Sem palavra; arquivos CC0 em
`vozes/` (origem em `vozes/LICENCAS.md`), com tom e ritmo ajustados em `montagem.json` e somados depois do `loudnorm`.
v3 e v4 são tentativas de volume. Na v5: −13,5 LUFS, pico −1,3 dBFS. Falta a escuta do dono.

| Tempo | Reação | Momento |
|---|---|---|
| 0,15 s | susto | a água entra |
| 1,9 / 5,9 / 6,9 s | esforço | alcança a cesta e empilha pedras |
| 7,95 s | susto | as pedras caem |
| 9,2 s | tristeza | olha a barreira desfeita |
| 10,65 s | suspiro | sentada na pedra |
| 12,0 s | "haam?" | repara na garça |
| 13,0 s | "aha!" | a ideia |
| 16,7 / 19,0 s | esforço curto | marteladas |
| 21,35 s | esforço | assenta a tábua |
| 27,6 / 31,6 s | contente e suspiro | chá na casa nova |

## Resultado da primeira rodada (2026-11-30)

- Imagens: Gemini pelo navegador; quadros aprovados pelo dono em `quadros/` (candidatos e pedidos em `imagens/` e
  `pedidos-*.json`). Pedido em blocos falhou duas vezes na E1; a instrução em frases diretas saiu.
- Clipes: uma tentativa por cena a partir do quadro (`out/E1-t1.mp4` a `E8-t1.mp4`, 68,8–91,7 s cada). Custo do
  relatório do Modal em 30/11: US$ 0,49 (o teto calculado pelo tempo total das chamadas dava US$ 1,33).
- Montagem: `montar.py` + `montagem.json`. Os 51 s planejados viraram 33,2 s ao cortar os defeitos. Som: chuva e rio
  sintetizados no ffmpeg e efeitos do SFX Kit (CC0); o áudio gerado pelo LTX ficou fora. −14,3 LUFS, pico −1,1 dBFS.

| Cena | Trecho usado | Defeito |
|---|---|---|
| E1 | 2,4–5,4 s | repolho vira pano entre 1,0 e 2,3 s (fora do corte); no trecho a capivara alcança a cesta |
| E2 | 0–2,4 s | água azul embaixo a partir de 2,5 s (pedido de câmera se afastando) |
| E3 | 2,0–7,0 s | cabeça da capivara deforma um pouco no fim |
| E4 | 0,3–4,8 s | olho ganha branco, diferente das outras cenas |
| E5 | 3,0–8,0 s | a estaca afunda quase inteira; batidas refeitas com efeitos |
| E6 | 1,5–6,0 s | surge um pequeno telhado solto sobre o piso |
| E7 | 0–2,4 s | filete de água azul a partir de ~2,6 s e a capivara sai de cena depois |
| E8 | 0–6,4 s | ruído de explosão no áudio original (não usado) |

Para a próxima rodada: pedir câmera parada em todas as cenas.
