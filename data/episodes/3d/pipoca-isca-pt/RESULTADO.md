# Pipoca média: é isca? — resultado

**Para assistir:** `short-v1/saida/v2.mp4`. A v1 continua intacta em `short-v1/saida/v1.mp4`. Nada publicado, agendado,
aprovado nem commitado.

## v2 — uma rodada de correção

| Item | Medida |
| :--- | :--- |
| Vídeo | 1080x1920, 30 fps, 815 quadros, 27,17 s, H.264 + AAC |
| Planos e câmeras | 17 planos, 17 câmeras; 6 em primeira pessoa ou de dentro de um objeto (3, 5, 11, 12, 13, 14) |
| Som, medido no MP4 | `v2.mp4`: −14,0 LUFS, pico −1,7 dBTP; `v2-sem-musica.mp4`: −14,0 LUFS, −1,9 dBTP |
| Render | 392 s dos 815 quadros + 166 s de trechos refeitos = 9,3 min, mais a montagem |

Nenhum quadro da v1 foi reaproveitado: o selo PREÇOS DE EXEMPLO mudou de canto e aparece no vídeo todo. Voz e tempos das
falas não mudaram. Folhas: `folha-v2.jpg` (um quadro por plano) e `folha-v2-5porplano.jpg`. "Champion" só vale no
YouTube; para o Reel, use a versão sem música.

### Os nove pontos

1. **Legenda: corrigido.** Fica em y=1330 a 1365 ou, onde embaixo taparia algo, em y=430 a 440 (9,5–10,8 s, 12,2–13,8 s e
   20,8–24,6 s), sem mudar no meio do plano. PREÇOS DE EXEMPLO foi para o alto, à direita. O selo da letra P subiu no balde.
2. **Primeiro quadro e fim (0,0–2,2 s; 25,8–27,1 s): corrigido.** Olha para a lente e, no meio, para o balde; sorriso de
   boca quase fechada, íris maior e mais escura. A emenda bate: só a legenda muda.
3. **2,2 s: corrigido.** Atendente visível e gigante entrando desde o primeiro quadro, por cima do tampo.
4. **13,8–14,6 s: corrigido.** ISCA só no texto grande.
5. **14,6–16,2 s: corrigido.** Lente de 78° a 74° (era 92° a 86°), rosto mais longe e pescoço à vista.
6. **18,6–20,7 s: corrigido.** Gaveta refeita: laterais, divisórias, montes de moedas, maços de notas e a frente vermelha.
7. **20,7 s: corrigido.** O medidor sai no corte, com o fim de "fica com o cinema".
8. **24,6–25,8 s: corrigido.** Cliente entre G e P, as duas letras legíveis, olhando de uma para a outra.
9. **9,45 s: corrigido.** Corte para trás da gigante; ele larga a média com os olhos e se inclina para a grande.

### Transcrição da mistura com música (Whisper local, `whisper-small`)

> Pipoca pequena, R$ 22. Gigante, R$ 38. Qual você leva? Agora entra a média, R$ 36. Só R$ 2 a menos que a gigante. A gigante
> ficou mais tentadora? Uma média dessas pode funcionar como isca. E por que pipoca? Do ingresso perto da metade vai para o
> filme. No balcão a maior parte fica com o cinema. Esquece a média. Da pequena para a gigante são R$ 16 a mais. Escolhe pela
> fome antes de ouvir o preço.

Todas as palavras do roteiro foram entendidas; ele só escreveu "para" onde a fala é "pra"/"pro" e trocou números por R$.
A narração sem efeitos deu o mesmo texto, salvo um "para gigante" sem o "a". A versão sem música não foi transcrita.

### Defeitos que sobraram na v2

- 5,3–5,5 s: faixa escura no alto, onde o piso acaba. 5,5–6,6 s: PREÇOS DE EXEMPLO passa sobre o boné e o ombro do atendente.
- 7,8–9,4 s: o cliente saiu do plano (desfocado, só sobrava meia testa); os baldes desfocados têm borda em degraus.
- 9,5–10,8 s: a letra G fica baixa (perto de y=1750), na área que o YouTube cobre; a média é cortada à direita.
- 12,6 s: o antebraço do cliente ainda dá um tranco ao abraçar a gigante.
- 14,9 s e 15,7 s: uma pipoca passa na frente do rosto por poucos quadros.
- 16,2–17,4 s: as mãos ainda mal seguram o ingresso. 18,4 s: FILME aparece no texto grande e na legenda.
- 20,8–22,8 s: a gigante é cortada pela esquerda, com o G legível mas parcial em alguns quadros.
- 21,4 s, 22,0 s e 25,1–25,5 s: mão e cabeça rápidas (cerca de 10° por quadro na virada).
- 0,0–2,2 s e closes: franja com recorte em degraus. O PREÇOS DE EXEMPLO encosta no cabelo em alguns planos.

### O que não foi conferido

- Olhei 85 quadros do MP4 final e nove ampliados, não os 815. Ninguém ouviu a mistura.
- Não rodei `pytest` nem a verificação de qualidade do repositório.

O código da v1 está copiado em `short-v1/v1-fonte/` e os eventos dela em `saida/eventos-v1.json`; `eventos.json` agora é o da v2.

## Refazer um trecho da v2

Em `short-v1/`: `AMOSTRAS=20 python3 render_gpu.py trechos A-B v2` e depois
`~/projetos/auto-play/.venv/bin/python montar.py v2 v2.mp4`.

---

## Registro da v1

**Para assistir:** `short-v1/saida/v1.mp4`. Não publicado, não agendado, nenhum gate aprovado, nada commitado.

| Item | Medida |
| :--- | :--- |
| Vídeo | 1080x1920, 30 fps, 815 quadros, H.264 + AAC |
| Duração | 27,17 s (a última palavra acaba em 27,06 s) |
| Planos e câmeras | 16 planos, 16 câmeras; 6 em primeira pessoa ou de dentro de um objeto (3, 5, 10, 11, 12, 13) |
| Som do `v1.mp4` | −14,0 LUFS, pico −1,7 dBTP (medido no MP4) |
| Render | 515 s (8,6 min; 0,63 s por quadro, 20 amostras) + cerca de 2 min de montagem |

Também em `short-v1/saida/`: `folha-v1.jpg` (um quadro por plano), `folha-v1-5porplano.jpg` (cinco por plano) e
`v1-sem-musica.mp4` (−14,0 LUFS, −1,9 dBTP). A música do `v1.mp4`, "Champion", só vale no YouTube; para o Reel use
a versão sem música.

### O que ficou diferente do plano

- Plano 5 (olhos da média): mostra o atendente e depois o cliente, num chicote de câmera, porque ficam em lados opostos.
- Plano 3: "QUAL VOCÊ LEVA?" é texto grande no alto, no lugar da legenda.
- O medidor CAIXA DO BALCÃO só aparece de 18,6 a 24,6 s.
- Plano 6 (lateral): sem o atendente.
- Plano 11 (ingresso): começa nas mãos de quem segura o ingresso e avança até a tela.
- Ambiente: usei o HDR `cinema_hall`, não o `cinema_lobby`.

### Defeitos que eu vi

**Os que mais incomodam**

- **Legenda sobre rosto, preço ou letra**, contra o pedido: 2,5–2,9 s (rosto do atendente), 7,9–10,8 s (letras M e G),
  10,9–12,2 s (encosta no queixo do cliente), 14,9–16,2 s (boca e queixo), 20,8–21,8 s (a média sendo empurrada),
  22,8–24,6 s (teclas e base do visor da maquininha), 24,6–25,2 s (o balde G).
- **0,0–2,2 s e 25,8–27,1 s**: sorriso duro e olhos arregalados, com íris pequena e clara. É o primeiro quadro.
- **2,2 s**: o atendente começa meio escondido e o braço esquerdo atravessa o tampo ao subir (até 2,33 s); a G ainda
  não está em quadro.
- **14,6–16,2 s**: rosto visto de dentro do balde fica grande e caricato; o queixo parece solto do pescoço.
- **18,6–20,7 s**: quase não se veem as paredes da gaveta; parece só uma câmera baixa.

**Menores**

- 0,0–2,2 s, 10,8–12,2 s e 25,8–27,1 s: franja com recorte em degraus; no close, a sobrancelha erguida marca a pele.
- 3,6–5,3 s: o boné parece uma tigela e a aba some de frente; a mão direita do cliente fica atrás da G.
- 5,3–6,7 s: a G sai um pouco pela direita no fim do plano.
- 7,2 s: borrão forte do chicote (de propósito).
- 7,8–10,8 s: plano mais longo (3 s), quase parado até a troca de foco; desfoque com bordas em degraus.
- 12,2–13,8 s: mão direita do abraço escondida, M quase toda atrás do atendente; em 12,57 s o antebraço dá um tranco.
- 13,8–14,6 s: ISCA aparece duas vezes (texto grande e legenda); o balde M é cortado à esquerda.
- 16,2–17,4 s: as mãos mal seguram o ingresso. 18,4 s: a metade do ingresso some na tela antes do corte.
- 22,0 s, 22,5 s e 25,4 s: gesto da mão e viradas de cabeça rápidos (cerca de 10° por quadro).
- 24,6–25,8 s: a escolha entre P e G fica quase toda fora do quadro.

### O que foi e o que não foi conferido

- Olhei 80 quadros do MP4 final (cinco por plano) e nove recortes ampliados, não os 815.
- Conferência de movimento nos 815 quadros: 65 avisos, os relevantes estão acima. 49 deles são a mão na borda do balde
  no plano 10, que o medidor toma por mão no peito.
- Emenda do fim com o começo: a diferença é igual à de dois quadros seguidos (0,55 contra 0,54).
- A linha do tempo do som foi analisada na prévia, não na mistura final, que ganhou um efeito em 24,6 s. Ninguém ouviu
  o resultado e não rodei transcrição sobre a mistura.
- Não rodei `pytest` nem a verificação de qualidade do repositório. Um `ruff` avulso apontou 10 avisos nos scripts.
