# Resultado do rodizio-adulto-pt (v3, 2026-12-17)

O Short do rodízio inteiro (28,6 s) com garçom e cliente adultos, que reagem com rosto e corpo. O v2 corrigiu os cinco
erros claros que a conferência independente achou no v1; o v3 tira os dois trancos de cabeça que sobravam. Saídas em
`short-v1/saida/` (fora do Git):

- **`v3.mp4`**: voz e efeitos, sem música;
- **`v3-champion.mp4`**: o mesmo com a "Champion" (Telecasted), entrada em 17,89 s e −17,5 dB; só vale no YouTube;
- `folha-v3.jpg`: um quadro por segundo do v3; `antes-depois.jpg`: os cinco pontos, v1 à esquerda e v2 à direita;
- `v1*.mp4`, `v2*.mp4`, `comparacao.jpg` e `folha.jpg`: versões anteriores, sem mudança.

## O que mudou no v2

| Ponto | Causa | Como ficou |
| :--- | :--- | :--- |
| 1. Tranco da cabeça do garçom, 26,2 s | confirmada: no limite de tempo, o peso do olhar caía de 1 para 0 e recomeçava | ele olha para a câmera e vira uma vez só para o cliente, de 27,6 a 28,5 s; a cabeça saltava 63° em um quadro e agora não passa de 9° |
| 2. Picanha no rosto do garçom, 14,4 a 14,6 s | ele virava de frente ao inclinar o espeto | fica de lado, com a carne à frente; a menor distância na tela é de 101 px (era 0) |
| 3. Garçom cortado na borda, 14,6 a 15,3 s | ele ficava a meio corpo do quadro | fora do quadro nesse plano; só o espeto entra. A fatia já aparece em cima da carne, levanta e cai no prato; some atrás da legenda por um quadro e pousa no mesmo instante do som |
| 4. Boca do susto, 21,4 a 22,9 s | boca aberta demais, arcada de cima atrás do lábio e fundo preto | expressão nova ("susto"), com a boca menos aberta, dentes de cima à mostra e fundo vermelho escuro. O susto de 0,7 a 1,1 s tinha o mesmo defeito e recebeu a mesma correção |
| 5. Legenda sobre o espeto, 24,7 a 28,6 s | o espeto ficava na pose de servir o plano inteiro | o garçom segura o espeto em pé, do lado de fora, acima da legenda e sem cobrir rosto. No "isso" ele desce até a pose do quadro 0. **Sobram os últimos 10 quadros (0,33 s) com a legenda em cima**, porque o último quadro tem de ser o mesmo do v1 para o loop fechar |

Para abrir lugar ao espeto, a câmera dos dois últimos planos foi 6 cm para o lado e volta ao enquadramento do v1 no
último quadro. A cabeça do cliente também dava dois trancos dentro dos sustos (21,4 e 22,1 s, até 22°); saíram junto com
o ponto 4.

## O que mudou no v3

Só os dois trancos que a medida nova do v2 achou e que eram do mesmo tipo:

| Tempo | Causa | Como ficou |
| :--- | :--- | :--- |
| 1,50 s, cabeça do garçom | o alvo ia do cliente, quase às costas dele, até a câmera em linha reta, e a cabeça girava tudo em dois quadros | entra no plano já virando e termina em 1,57 s, em oito quadros e até 8,5° por quadro (eram 30°); os olhos chegam à câmera primeiro. Quando o selo PICANHA abre, ele já encara a câmera com o meio sorriso |
| 10,40, 10,83, 11,27 e 11,73 s, vista de cima | o lado do olhar trocava de sinal de um quadro para o outro | balanço suave para as mesas de um lado e do outro, no mesmo ritmo, com uns 35° para cada lado (eram saltos de 120°) |

Medido nos 859 quadros, nenhum outro plano mudou em relação ao v2.

## O que foi refeito e como foi juntado

O v3 tem 413 quadros novos e 446 do v1 (`short-v1/remendar.py`), e nenhum passou duas vezes pela recodificação:

- 303 quadros são os do v2, tirados dos JPEG do render, não do vídeo: 0 a 1,3 s; 13,6 a 16,5 s (dois planos); 21,1 a
  22,9 s (dois) e 24,7 a 28,6 s (dois). De 13,6 s em diante o v3 decodificado é idêntico ao v2;
- 110 quadros são do v3, dois planos inteiros de corte a corte: 1,3 a 2,9 s e 9,9 a 12,0 s;
- 270 quadros (2,9 a 9,8 s e 19,0 a 21,0 s) foram copiados do `v1-mudo.mp4` sem recodificar: bits iguais, conferidos
  quadro a quadro;
- 176 quadros (dois em 9,9 s, 12,0 a 13,6 s, 16,5 a 19,0 s, dois em 21,0 s e 22,9 a 24,7 s) não começam num
  quadro-chave, então foram decodificados do v1 e recodificados uma vez com perda mínima: SSIM de 0,998 e PSNR de 51 dB
  no pior quadro.

Todas as emendas caem em corte ou dentro de trecho velho contínuo. Os quadros novos estão em
`data/cache/tmp-rodizio/quadros/v3/`.

## Medidas

| O que | Valor |
| :--- | :--- |
| Formato | 1080x1920, 30 fps, 859 quadros, 28,63 s, yuv420p, faixa limitada, bt709 (matriz, primárias e curva) |
| Som | o áudio do `v3.mp4` é o do `v1.mp4`, e o do `v3-champion.mp4` é o do `v1-champion.mp4`: mesmo md5. −14,0 LUFS e pico −1,4 dBFS |
| Tempos | os 859 carimbos de tempo do vídeo são iguais aos do v1; cortes, legenda, selos, medidor e efeitos não mudaram |
| Render do v3 | 4,6 min para 110 quadros (2,5 s por quadro) |
| Render do v2 | 16,2 min para 352 quadros (2,8 s por quadro); 49 foram refeitos depois que olhei os primeiros |
| Render do v1, vídeo inteiro | 36,4 min (2,54 s por quadro) |

A máquina estava ocupada por outras sessões (carga média de 13 a 30).

## Conferência

- `conferir_movimento.py` nos 859 quadros, com a rotação da cabeça e do olhar por quadro e a folga da carne e da ponta do
  espeto até os rostos. Ele mede a cena do código atual; nos planos copiados do v1 a atuação é a mesma.
- Olhei todos os quadros refeitos, no v2 (303) e no v3 (110): rostos, mãos e carne em recortes.

## O que ficou bom

- **Atuação que lê no celular.** O cliente se encanta, murcha ao fundo enquanto o garçom vai embora, estufa a bochecha,
  diz não com a cabeça e a mão, leva dois sustos e termina na cara do quadro 0. O garçom tem o meio sorriso esperto e o
  susto com o medidor vazio.
- **Elenco gerado do zero**, com idades, pele, cabelo e roupa diferentes. Nenhum rosto se repete no quadro.
- **Comida.** Picanha com capa de gordura e crosta, fatia rosada, linguiça marcada de grelha e pudim com calda.
- **Salão** de churrascaria de noite, com luz quente, lareira e lâmpadas desfocadas.
- **Tudo sai de t**: o `conferir_movimento.py` mede os 859 quadros sem desenhar, e o render continua de onde parou.

## Lista de defeitos do piloto, item por item

| Defeito do piloto | Como ficou |
| :--- | :--- |
| Mão na altura do peito | nenhuma nos 859 quadros, medido: nenhum punho a menos de 17 cm do centro do peito |
| Olhar fixo | piscadas a cada 2 a 4 s nos dois, mais pequenos desvios do olhar a cada 0,5 a 1,2 s |
| Olho avermelhado e sem brilho | íris castanha refeita e reflexo de janela na córnea |
| Dente cinzento, língua à mostra | dentes marfim, só os da frente pegam luz; a língua foi retirada, porque ninguém fala; no susto (v2) aparece a arcada de cima e o fundo é vermelho escuro |
| Pé pintado | sapato com malha própria nos dois |
| Pele furando a roupa | a pele coberta foi retirada do modelo; não vi furo. Sobra uma ponta de pele serrilhada dentro do punho da camisa do cliente, em close de mão |
| Borda serrilhada do cabelo | o garçom melhorou; **a franja do cliente ainda tem recortes em degrau** (ver abaixo) |
| Pé escorregando ao parar | a chegada (14 s) freia junto com o passo; **na saída ainda escorrega** (ver abaixo) |
| Mão atravessando espeto, prato ou mesa | cabo sempre na palma (o espeto segue a mão); dedos a pelo menos 1,2 cm do tampo, medido na última junta |
| Gente real entre brinquedos | mesa, cadeira, prato, talher, carne, espeto, garrafa e pudim novos |
| Cor do vídeo | corrigida (tabela acima) |

## Viradas rápidas que ficaram (medidas; leem como reação)

| Tempo | O que acontece |
| :--- | :--- |
| 5,03 a 5,13 s e 4,27 a 4,33 s | o cliente vira rápido entre o garçom e o prato, até 20° por quadro |
| 5,13 a 5,20 s e 4,13 a 4,20 s | o garçom vira rápido para o medidor e de volta, até 16° por quadro |
| 12,20 s e 19,87 s | salto menor do olhar (28°) e da cabeça (10°) do cliente |

## Defeitos que sobraram

- **0,90 s:** a ponta do espeto passa sobre o olho do cliente em um quadro. **0,97 a 1,10 s:** a carne passa na frente do
  rosto do garçom em cinco quadros, ao subir.
- **0,93 a 1,23 s:** o pé esquerdo do garçom escorrega enquanto ele vira para sair (até ~1 m/s), no canto de baixo. Ao
  chegar (14,1 a 14,5 s) os pés também escorregam, mas ficam fora do quadro.
- **1,0 a 1,3 s e 13,6 a 14,6 s:** o medidor LUCRO cobre o topo da cabeça do garçom ou a ponta do espeto.
- **4,2 a 5,7 s:** o selo CARNE NOBRE tapa a carne.
- **5,7 s e 14,6 s:** as fatias se soltam sozinhas, sem ninguém cortar.
- **5,7 a 6,5 s:** de cima, o cliente olha para o prato e o rosto fica um pouco escondido.
- **9,0 a 9,9 s:** o sorriso do cliente diante do prato vazio é torto e parado.
- **14,1 a 14,6 s:** uma ponta da camisa branca escapa por baixo do braço do garçom (já estava no v1).
- **16,5 a 18,9 s (close):** a franja do cliente tem degraus; com a bochecha cheia, o contorno do rosto mostra as faces
  retas da malha. O mesmo canto na bochecha aparece de leve de 27,4 a 27,8 s.
- **21,4 s e 22,1 s:** por um ou dois quadros, enquanto a boca abre, ainda se veem dentes de baixo no canto.
- **21,8 a 24,6 s:** a garrafa ou o pudim ficam cortados na borda em alguns planos.
- **24,6 a 28,6 s:** os dois ficam menores que no resto, porque o texto "PREÇO FIXO. APETITE NÃO." ocupa o alto; a legenda
  encosta no queixo do cliente no fim.
- **Vídeo todo:** ombros altos e largos para a cabeça, gola branca do garçom grossa e irregular, e a carne do espeto, de
  perto, não lembra picanha (as fatias convencem). É um 3D semirrealista, não passa por filmagem.

## Garçom falando para a câmera na f6: testado e deixado de fora

Dez quadros parados entre 24,9 e 28,3 s, com os visemas pt-BR sobre as mesmas palavras (`?fala=1` no `cena.js`). Em nove a
boca convence; em 27,5 s ("não") aparecem dentes soltos no canto. Pesou mais a emenda: a frase termina em "é por isso" e
continua no quadro 0 com "que o garçom NUNCA…", em que ele está de perfil e calado. Falar só na f6 quebraria o loop.

## Opinião honesta

Os cinco erros da conferência e os dois trancos saíram, com a sobra de 0,33 s no ponto 5. Não conheço mais nenhum salto de
animação; o que sobrou na lista acima pede pausa para achar ou mais trabalho de modelo. Se publica ou não, é decisão do
dono.

Duas ressalvas continuam:

1. A narração é a mesma do Short que já saiu (YouTube em 13/12 e Instagram em 15/12). Postar este no mesmo canal é
   repetir o vídeo com outra imagem; pode valer mais usar o elenco no próximo roteiro.
2. Pessoa semirrealista pede a marcação de conteúdo sintético no Studio, junto com a da voz.

## Reaproveitar

O elenco, as expressões, a IK e o salão servem para outro Short sem refazer nada: um episódio novo é roteiro, marcos e
atuação. O que eu melhoraria antes: franja do cliente, cabeça com malha mais densa para a bochecha cheia, gola do garçom
e um passo de saída com o pé travado.

## Ambiente

- O MPFB funciona sem tela (`blender -b`), instalado só em `data/cache/blender-mpfb`. Cada personagem leva uns 40 s.
- Baixados e não usados estão listados no `FONTES.md`; ficaram no cache, sem apagar.
- Nada no checkout principal foi tocado. O piloto teve a licença da pantera corrigida em `FONTES.md`, `RESULTADO.md`,
  `storyboard.md` e `onca-v1/onca.js`.
