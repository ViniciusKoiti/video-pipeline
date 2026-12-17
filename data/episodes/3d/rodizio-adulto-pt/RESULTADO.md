# Resultado do rodizio-adulto-pt (2026-12-17)

O Short do rodízio inteiro (28,6 s) com garçom e cliente adultos, que reagem com rosto e corpo. Saídas em
`short-v1/saida/` (fora do Git):

- `v1.mp4`: voz e efeitos, sem música;
- `v1-champion.mp4`: o mesmo com a "Champion" (Telecasted), entrada em 17,89 s e −17,5 dB; só vale no YouTube;
- `comparacao.jpg`: seis instantes iguais, versão atual em cima e esta embaixo;
- `folha.jpg`: um quadro por segundo.

## Medidas

| O que | Valor |
| :--- | :--- |
| Formato | 1080x1920, 30 fps, 859 quadros, 28,63 s, yuv420p, faixa limitada, bt709 (matriz, primárias e curva) |
| Som | −14,0 LUFS e pico −1,4 dBFS nas duas versões |
| Som contra o vídeo atual | idêntico: decodificado a 16 kHz, o áudio do `v1.mp4` é byte a byte o do `v2.mp4`, e o do `v1-champion.mp4` é o do `v2-champion.mp4` |
| Tempos | `eventos.json` (48 efeitos) igual ao do v2; a voz e os tempos são os mesmos arquivos; os 16 cortes nos mesmos quadros |
| Tempo por quadro, três planos antes do render | 2,0 s (dois atores), 1,3 s (close do cliente), 2,0 s (f6) |
| Tempo por quadro, vídeo inteiro | **2,54 s** no definitivo (36,4 min) e 2,12 s na passada de conferência (30,3 min); alvo: até 3 s |
| Versão atual (Kenney) | 0,45 s por quadro |

A máquina estava ocupada por outras sessões (carga média de 14 a 21), então o número é pessimista. O custo é de cerca de
5 vezes o do boneco Kenney. Depois do definitivo refiz 117 quadros (0,57 a 1,5 s,
5,7 a 6,7 s e 21,1 a 22,9 s) para corrigir a cara de susto e a saída do espeto; nas emendas não há salto, medido pela
diferença entre quadros vizinhos.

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
| Dente cinzento, língua à mostra | dentes marfim, só os da frente pegam luz; a língua foi retirada, porque ninguém fala; no susto a arcada de baixo some no escuro (um dente do canto ainda aparece de leve em 21,6 e 22,4 s) |
| Pé pintado | sapato com malha própria nos dois |
| Pele furando a roupa | a pele coberta foi retirada do modelo; não vi furo. Sobra uma ponta de pele serrilhada dentro do punho da camisa do cliente, em close de mão |
| Borda serrilhada do cabelo | o garçom melhorou; **a franja do cliente ainda tem recortes em degrau** (ver abaixo) |
| Pé escorregando ao parar | a chegada (14 s) freia junto com o passo; **na saída ainda escorrega** (ver abaixo) |
| Mão atravessando espeto, prato ou mesa | cabo sempre na palma (o espeto segue a mão); dedos a pelo menos 1,2 cm do tampo, medido na última junta |
| Gente real entre brinquedos | mesa, cadeira, prato, talher, carne, espeto, garrafa e pudim novos |
| Cor do vídeo | corrigida (tabela acima) |

## Defeitos que sobraram

- **0,93 a 1,23 s:** o pé esquerdo do garçom escorrega enquanto ele vira para sair (até ~1 m/s). Fica no canto de baixo,
  atrás da perna da mesa.
- **0,97 a 1,10 s:** o espeto passa na frente do rosto do garçom por uns cinco quadros ao subir.
- **1,0 a 1,3 s e 13,6 a 14,6 s:** o medidor LUCRO cobre o topo da cabeça dele ou a ponta do espeto.
- **5,7 a 6,5 s:** de cima, o cliente olha para o prato e o rosto fica um pouco escondido.
- **14,2 a 14,5 s:** a mão com o espeto acelera um pouco mais do que o natural ao inclinar.
- **16,5 a 18,9 s (close):** a franja do cliente tem degraus; com a bochecha cheia, o contorno do rosto mostra as faces
  retas da malha (mais visível de 17,2 a 17,9 s).
- **21,8 a 24,6 s:** a garrafa ou o pudim ficam cortados na borda em alguns planos.
- **24,6 a 28,6 s:** os dois ficam menores que no resto, porque o texto "PREÇO FIXO. APETITE NÃO." ocupa o alto; a legenda
  encosta no queixo do cliente no fim.
- **Vídeo todo:** a gola branca do garçom é grossa, com a ponta irregular; os ombros do cliente têm contorno facetado. É
  um 3D semirrealista, não passa por filmagem.

## Garçom falando para a câmera na f6: testado e deixado de fora

Dez quadros parados entre 24,9 e 28,3 s, com os visemas pt-BR sobre as mesmas palavras (`?fala=1` no `cena.js`). Em nove a
boca convence; em 27,5 s ("não") aparecem dentes soltos no canto. Pesou mais a emenda: a frase termina em "é por isso" e
continua no quadro 0 com "que o garçom NUNCA…", em que ele está de perfil e calado. Falar só na f6 quebraria o loop.

## Opinião honesta

**Dá para publicar.** É muito melhor que a versão com o Kenney: as pessoas reagem, a carne dá vontade e a piada aparece
no rosto. Não vi nenhum defeito que pare quem assiste; os que sobraram pedem pausa para achar. Duas ressalvas:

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
