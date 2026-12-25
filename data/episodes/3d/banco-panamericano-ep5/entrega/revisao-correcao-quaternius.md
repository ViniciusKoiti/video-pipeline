# Ep. 5 (Banco Panamericano): conferência curta da correção (olhos, socorro/banco, efeitos, regressão)

Arquivo: `entrega/video-final-9x16.mp4`, sha256 `134f56de…140034d` (conferido), 128,083 s. Nada foi editado, publicado, agendado, commitado ou enviado. Revisor diferente de quem montou e corrigiu. Só os 4 pontos pedidos; não é revisão completa.
Provas em `revisao-correcao-quaternius-quadros/` (quadros do vídeo final, ampliados). **Medir não é ouvir: nada abaixo diz que o som está bom.**

## Resultado em uma linha
**Não há achado GRAVE** nos 4 pontos. Há 3 MÉDIOS e 4 LEVES, abaixo. Os pontos 1, 3 e 4 passam; o ponto 2 passa com ressalvas (MÉDIO 1 e 2).

## GRAVE (impede publicar)
Nenhum. Olhos abertos em todos os 24 quadros; figurante do close do socorro saiu; boca da viajante normal; efeitos e volume dentro do pedido; BANCO MASTER inteiro.

## MÉDIO
**M1. Dois figurantes da fila continuam com pele amarelo-esverdeada nos planos abertos (00:23, 00:25–00:27).** O homem de verde-azulado tem mão e rosto amarelados; o figurante baixo tem pernas e rosto mostarda e a manga da camisa parece vazada (transparente). O close do socorro (00:23,6–00:24,6) e o do banco (00:27,3–00:28,3) estão limpos, mas na fila de longe (≈100 px de altura num quadro de 1920) o tom segue estranho. Prova: `yq.png` (00:25,6 e 00:26,6), `qz.png` (00:26,8–27,2). Não sei se a correção devia cobrir também o plano aberto; o pedido falava do close.
**M2. A franja da viajante ainda cobre o olho esquerdo (00:24,1–00:24,6 e 00:27,3–00:28,3).** O olho visível está aberto e a boca está normal, mas metade do rosto é um bloco preto liso com ponta serrilhada. Parece um corte de cabelo estilizado, não uma quebra; segue sendo uma estranheza leve de ler no celular. Prova: `szA.png`, `bz.png`.
**M3. Letreiros de cenário parcialmente cobertos (já existiam, não são novos).** "PANAMERICANO" perde o "P" atrás do selo "DRAMATIZAÇÃO" (00:58–01:00; `bonus.png`); "DÍVIDA: ~R$ 4 BI" perde o "I" atrás do poste e lê "4 B" (01:57–02:01; `dl.png`). Mesmos achados 3 e 13 da revisão anterior, não corrigidos nem piorados. Não saem pela borda da tela.

## LEVE
- **L1. Silhueta do cabelo com borda serrilhada e um recorte reto perto da orelha** no diretor (00:20, 00:34, 01:01) e no cabelo cinza do Silvio (00:13, 01:25, 01:33, 01:42). Prova: `zeyes_A.png` (linha 3), `zeyes_B.png` (linha 1).
- **L2. Camiseta da viajante com manchas laranja e azuis borradas nos ombros e no peito, e um pequeno ponto rosa no short, na cintura** (00:24,1 e 00:27,7). Já constava na revisão anterior; segue. Prova: `szA.png`, `bz.png`.
- **L3. Viajante em 00:24,1–00:24,6 mostra os dentes cerrados (careta de susto).** Não é a boca lisa de antes; lê como surpresa, um pouco tensa. Prova: `szA.png`.
- **L4. Olhos de Silvio e do diretor pequenos e de pálpebra pesada, olhar quase de frente, ligeiramente baixo em 00:13 e 01:42.** Nenhum vazado, torto ou olhando para outro lado; lê como cansado/preocupado, coerente com as expressões "preocupado" e "triste" do roteiro.

## Ponto 1. Olhos (24 quadros: início, meio e fim de cada close)
Closes localizados pelo `CLOSE` de `cenas5.py` (rampa cheia a 0,13 do plano depois do início; fim 0,07 antes da saída). Quadros em 6,1/7,2/8,2 · 12,8/13,4/14,0 · 19,5/20,2/20,8 · 33,7/33,9/34,2 · 61,4/61,9/62,3 · 85,6/85,9/86,2 · 93,0/93,8/94,5 · 101,5/102,3/103,0 s.
| Instante | Quem | Olhos | Expressão |
|---|---|---|---|
| 00:07 | diretor | abertos nos 3 quadros | séria/preocupada, natural |
| 00:13 | Silvio | abertos nos 3 | séria, pálpebra pesada, natural |
| 00:20 | diretor | abertos nos 3 | sorriso fechado, natural; recorte de cabelo (L1) |
| 00:34 | diretor | abertos nos 3 | sorriso fechado, natural |
| 01:01 | diretor | abertos nos 3 | sorriso, natural |
| 01:25 | Silvio | abertos nos 3 | preocupado, natural |
| 01:33 | Silvio | abertos nos 3 | sério, natural |
| 01:42 | Silvio | abertos nos 3 | triste, natural |
Prova: `zeyes_A.png` (00:07, 00:13, 00:20, 00:34) e `zeyes_B.png` (01:01, 01:25, 01:33, 01:42), cada linha com início, meio e fim. Antes: 9 de 11 closes com olhos fechados. Agora: 0 de 8 conferidos.

## Ponto 2. Socorro e banco
- 00:23,6–00:24,6 (close do socorro): **figurante de rosto amarelo e malha cortada ausente do close.** Fundo é só calçada e muro. Boca da viajante com dentes visíveis (L3), não a mancha lisa. Prova: `szA.png`.
- 00:26–00:28 (banco): sem estranheza nova. Close a 00:27,3–00:28,3: sorriso fechado, olho visível aberto. Prova: `bz.png`.
- Franja: ainda cobre parte do olho esquerdo (M2, médio, não grave).
- Pendência: figurantes amarelados no plano aberto (M1).

## Ponto 3. Efeitos
Método: janelas de 100 ms com voz (> −35 dBFS) e efeito no mesmo trecho, pistas reais da mistura (`medir_janelas.py`, cópia só de leitura), mais conferência no áudio do vídeo final (regressão da janela do vídeo sobre as pistas de voz e efeito).
| Janela | Antes | Agora (mistura) | Agora (no vídeo final) |
|---|---|---|---|
| 106,8 s martelo (`impact-medium-hard` + `foley-wood-touch`) | −6,8 dB | **−9,8 dB** | −9,9 dB |
| 80,4 s `money-coin-stack` (cue em 80,2 s, não mexido) | não era a pior | **−8,8 dB (pior atual)** | −8,9 dB |
| 75,9 s `bass-sub-drop-medium` | −16,6 (rev. anterior, outro método) | −9,2 dB | −9,2 dB |
| 63,4 s `digital-scan-clear` | −8,5 dB | −11,5 dB | −11,6 dB |
Demais janelas ≤ −11,5 dB (`janelas-som.json`). A pior de todas caiu de −6,8 para −8,8 dB, como esperado. 124 janelas com voz e efeito.
Volume do vídeo (earshot `measure` e ffmpeg ebur128): **−14,1 LUFS** (alvo −14 ± 0,5: passa), **pico −1,2 dBTP** (até −1: passa), LRA 3,3 LU, 0 amostras estouradas. Igual ao arquivo anterior.
Limites: a reconstrução (voz + 21 efeitos) bate com o áudio do vídeo com erro de −19 dB no total e −23 a −27 dB nas janelas do martelo e das moedas (o resto é loudnorm e AAC); suficiente para a razão efeito/voz, que coincide até 0,1 dB. O `timeline` do earshot pôs "funk music" no trecho 1:19–1:48: é palpite do modelo; não há trilha (só voz e efeitos). Não ouvi nada.

## Ponto 4. Regressão
- **BANCO MASTER (01:52–02:02) inteiro e longe da borda direita** em 6 quadros (112,3; 114,5; 117,0; 118,7; 120,5; 121,9 s). O prédio termina por volta de x=940 de 1080. Prova: `dm.png`.
- Letreiros novos fora da tela: **nenhum** em 18 quadros (meio de cada plano) e nas ampliações acima. O que está encoberto é o M3, anterior.
- Limite: não vi cada segundo do vídeo, só estes quadros.

## Custo desta conferência
≈ 25 min e ≈ 150 mil tokens (estimativa, sem contador exato): 40 chamadas de ferramenta, 14 imagens lidas, 2 medições do earshot, 12 s de CPU para as pistas.
