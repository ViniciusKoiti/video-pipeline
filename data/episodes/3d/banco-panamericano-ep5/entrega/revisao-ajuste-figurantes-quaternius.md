# Ep. 5 (Banco Panamericano): conferência curta do ajuste de figurantes e da viajante

Arquivo: `entrega/video-final-9x16.mp4`, sha256 `6401c948…c31e1a` (conferido), 128,083 s, 1080×1920. Nada foi editado, publicado, agendado, commitado ou enviado. Revisor diferente de quem montou e ajustou. Só os 4 pontos pedidos; não é revisão completa.
Provas em `revisao-ajuste-figurantes-quaternius-quadros/` (quadros do vídeo final, nativos ou ampliados). Para saber o que mudou, comparei com `versoes-anteriores/video-final-9x16-antes-ajuste-figurantes.mp4` (sha `134f56de…`), 2 quadros por segundo.
**Medir não é ouvir: nada abaixo diz que o som está bom.**

## Resultado em uma linha
**Não há achado GRAVE** nos 4 pontos. Há 2 MÉDIOS e 3 LEVES. O amarelo/verde dos figurantes sumiu e o olho esquerdo da viajante aparece, mas um figurante ainda tem a pele alaranjada e a testa da viajante tem borda de cabelo em espetos.

## GRAVE (impede publicar)
Nenhum. Amarelo e verde sumiram da fila; os dois olhos da viajante estão abertos e visíveis; o cabelo novo vale em todos os planos dela; volume e efeito dentro do pedido; BANCO MASTER inteiro; nenhum texto novo cortado.
Ressalva: se o dono considerar a pele laranja do M1 "cor errada", o M1 sobe para grave.

## MÉDIO
**M1. Uma figurante da fila (a viajante de camiseta azul-escura, 2ª da fila) segue com pernas e mãos alaranjadas.** Aparece em 00:23,1–00:23,6 e 00:24,9–00:28,5 (planos abertos de 00:23 a 00:27) e também em 00:00–00:05 e 01:19–01:24. Não é amarelo nem verde, mas destoa: pernas ≈ RGB (148, 82, 60), saturação 0,60; a vizinha de camiseta verde, com a pele certa, tem ≈ (180, 141, 120), saturação 0,34. Já era assim antes do ajuste (é a figura da esquerda em `revisao-correcao-quaternius-quadros/yq.png`); o ajuste só consertou as figurantes de tom verde-amarelado (00:25 e 00:26 não têm mais amarelo).
Causa provável (não alterei nada): em `cenas5.py:114` só o primeiro tom da lista, `(.91, 1, .6, 1)`, leva o 4º valor `1` que protege a pele (`estudio.py:191`, `keep`). Os outros dois, `(1, .78, .66)` (a figurante laranja) e `(.87, .89, 1)` (tom azulado), não levam, então pintam a pele. O comentário da linha diz que "a pele fica natural" para todos. O tom azulado deve deixar a pele do homem de terno azul um pouco pálida; não consegui medir isso com segurança. O mesmo vale para a viajante do plano `carro` (`cenas5.py:244`, tom `(.87, .89, 1)` sem o 4º valor): a pele dela parece normal em 00:30,5 e 00:36, mas não foi medida.
Prova: `fila_A.png` (00:24,9, 00:25,1, 00:25,5), `fila_B.png` (00:26,1 a 00:27,1) e `zoom_fila.png` (ampliação ×3 em 00:25,5, 00:26,5 e 00:26,9).

**M2. Borda de cabelo em espetos na testa da viajante, nos closes.** Uma fileira de uns 8 espetos claros na linha do cabelo, no centro da testa, em todos os quadros conferidos: 00:24,0, 00:24,3, 00:24,6, 00:27,4, 00:27,8 e 00:28,0–00:28,2. Cada close dura cerca de 1 s e o rosto ocupa a tela. Prova: `rosto_viajante.png` e o quadro cheio de 00:24,3. Nos planos abertos o cabelo não mostra borda estranha.

## LEVE
- **L1. Contorno do cabelo com fiapos claros** nas laterais e atrás do pescoço (00:24,0, 00:27,4). Prova: `rosto_viajante.png`.
- **L2. Camiseta com uma mancha clara apagada no peito** (sobra do logotipo retirado), visível em 00:24,3 e 00:28,0–00:28,2. Não parece logotipo; lê como sombra suja. Prova: quadro de 00:24,3 e `fim_close_banco.png`.
- **L3. Sorriso da viajante torto em 00:27,4 e 00:27,8:** uma dobra clara que passa do canto da boca na bochecha esquerda. Já existia; o cabelo novo não mudou isso. Prova: `rosto_viajante.png`.

## Ponto 1. Figurantes da fila, 00:23 a 00:27 (3 quadros por instante: x,1 / x,5 / x,9)
Quadros: `f/f_*.png` (15), folha `folha_23-27.png`. Em 00:23,9 e 00:24,1–00:24,6 e 00:27,3–00:28,3 o plano é o close da viajante (fila fora de quadro), então a fila só aparece nos quadros abertos.
| Instante | Quadros abertos | Pele |
|---|---|---|
| 00:23 | 23,1 e 23,5 | tom normal, exceto a figurante laranja (M1) |
| 00:24 | 24,9 | idem |
| 00:25 | 25,1 / 25,5 / 25,9 | sem amarelo nem verde; a laranja segue (M1) |
| 00:26 | 26,1 / 26,5 / 26,9 | idem |
| 00:27 | 27,1 | idem; fila já saindo de quadro à esquerda |
Resposta: **nenhum figurante tem pele amarela ou verde.** Um figurante ainda tem a pele errada, na cor laranja (M1).

## Ponto 2. Viajante
(a) **Olho esquerdo visível: sim.** Os dois olhos abertos, olhando para a câmera, em 00:24,0, 00:24,3, 00:24,6, 00:27,4, 00:27,8 e 00:28,0–00:28,2. A franja saiu. Prova: `rosto_viajante.png`.
(b) **Borda do cabelo:** serrilhada só no centro da testa (M2) e com fiapos claros no contorno (L1). Sem franja nem corte reto.
(c) **Continuidade: o cabelo bate, comprido e preto, em todos os planos.** Nenhum plano mostra o cabelo antigo (`bob01`, de franja).
| Instante | Plano | Cabelo | Prova |
|---|---|---|---|
| 00:00–00:05 | pista, fila (2ª pessoa) | novo, comprido | `viajante_pista_carro.png` (00:01,0 e 00:04,0) |
| 00:06–00:09 | pista, close do vendedor | a viajante sai de quadro (SOLO); só um quadro com diferença em 00:09,0 | `folha_viajante.png` |
| 00:21,8–00:23,8 | socorro, fila | novo | `fila_A.png` |
| 00:23,8–00:24,7 | socorro, close | novo | `rosto_viajante.png` |
| 00:25,0–00:27,2 | banco, fila | novo | `fila_A.png`, `fila_B.png` |
| 00:27,3–00:28,3 | banco, close | novo | `rosto_viajante.png`, `fim_close_banco.png` |
| 00:28,7–00:38 | carro, sozinha à direita, ao lado de "OUTRO BANCO" | novo | `viajante_pista_carro.png` (00:30,5), `viajante_carro2.png` (00:36 e 00:37,5) |
| 01:19–01:24,5 | empréstimo, fila (2ª e 4ª) | novo | `viajante_emprestimo.png` (01:20,5 e 01:23,5) |
Conferência cruzada: entre a versão anterior e a atual, os quadros mudam exatamente nesses trechos (00:00–00:05, 00:09, 00:22–00:28, 00:29–00:38 e 01:19–01:24,5) e em mais nenhum. Não achei plano com o cabelo antigo, mas não vi cada segundo: conferi pelos quadros acima e por essa comparação. Em 01:25 em diante só aparecem close do Silvio e o plano seguinte, sem a viajante.

## Ponto 3. Medidas (earshot `measure` e ffmpeg `ebur128`; `medir_janelas.py` em cópia só de leitura)
| Medida | Esperado | Resultado |
|---|---|---|
| Integrado | −14,1 LUFS (±0,5) | **−14,1 LUFS** (earshot e ffmpeg iguais) |
| Pico verdadeiro | até −1 dBTP | **−1,2 dBTP**, 0 amostras estouradas |
| Faixa de volume (LRA) | sem pedido | 3,3 LU; curto prazo máximo −12,1 LUFS |
| Pior janela de 100 ms com voz, efeito contra voz | −8,8 dB, não pior | **−8,8 dB em 01:20,4** (`money-coin-stack`); depois −9,2 dB em 01:15,9 (`bass-sub-drop-medium`) e −9,8 dB em 01:46,8 (`impact-medium-hard`) |
124 janelas com voz e efeito. O áudio do vídeo atual é **idêntico, amostra por amostra, ao da versão anterior** (128,08 s nas duas) e bate com `audio/mix.wav` (erro de −31,9 dB, só a codificação AAC); os arquivos de som são das 19:30–19:31, antes do render das 20:19. Ou seja, o ajuste não mexeu no som. As janelas são medidas nas pistas reais da mistura, não no MP4 final.
Limite: `timeline` do earshot não foi rodado (já se mostrou palpite, "funk music" sem trilha, na revisão anterior). Não ouvi nada.

## Ponto 4. Regressão
- **BANCO MASTER (01:52–02:02) inteiro:** rótulo completo na fachada, longe da borda direita; 6 quadros em 112,3, 114,5, 117,0, 118,7, 120,5 e 121,9 s. Prova: `banco_master.png` e a ampliação `rotulo_banco_master.png` (117,0 s). Nenhum quadro de 00:28,5 a 01:19 e de 01:25 a 02:08 difere da versão anterior, então o trecho do rótulo está idêntico ao que já tinha sido conferido.
- **Texto novo fora da tela: nenhum.** Na faixa dos quadros de status (topo, 120 px) nenhum quadro difere da versão anterior. Na faixa da legenda só mudam os quadros de 00:23,5–00:24,5 e 00:27,5–00:28, onde a camiseta atrás do texto mudou; a legenda continua inteira ("mesmo FGC.", "mostrava lucro.").
- Os letreiros parcialmente cobertos da revisão anterior ("PANAMERICANO" atrás do selo e "~R$ 4 BI" atrás do poste) não foram reconferidos: estão fora dos quadros que mudaram.
- Limite: não vi cada segundo do vídeo.

## Custo desta conferência
≈ 20 min e ≈ 130 mil tokens (estimativa, sem contador exato): 35 chamadas de ferramenta, 11 imagens lidas, 1 medição do earshot, ~15 s de CPU para as janelas e a comparação de quadros. Quadros de prova novos em `revisao-ajuste-figurantes-quaternius-quadros/` (inclui as pastas `f/`, `g/` com os quadros soltos).
