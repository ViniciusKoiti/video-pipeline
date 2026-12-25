# Short da reduflação: v2 (31,5 s), 2026-12-24

- **Vídeo:** `saida/v2.mp4`: 1080×1920, 30 qps, 945 quadros, 31,5 s. Som idêntico ao da v1 (mesmo MD5), −14,0 LUFS, pico −1,6 dBTP.
- **Folha:** `saida/folha-v2.png`. A v1 continua em `saida/v1.mp4`.

## O que mudou da v1 para a v2

| Ponto | v2 |
| :--- | :--- |
| Pálpebra escura do atendente | a foto da pele tinha o olho entreaberto pintado, que se esticava na pálpebra. Agora entra a cor da pele do rosto, só durante a piscada. Vale para as 8 piscadas em que ele aparece (3,7; 7,7; 11,3; 12,7; 19,1; 23,2; 28,3; 30,0 s); em 12,7 s, do alto, o olho não se vê |
| Quatro barras | o plano abre com 200 e 150 g; 100 g entra em 19,13 s e 80 g em 19,33 s. As quatro ficam juntas de 19,37 a 20,39 s, **1,0 s** (era 0,3 s). Legenda e canto não mudaram |
| Barra no rosto (6,7 a 7,8 s) | os dois mais afastados, câmera um pouco mais aberta. Rosto dele inteiro, sem a barra encostar; "150 g" legível. A mão que ele levantava, quase fora do quadro na v1, agora fica baixa |

**Quadros refeitos: 106 de 945**, com as mesmas 24 amostras da c1: 112–117, 202–235, 340–342, 382–387, 573–611, 695–700, 849–854 e
901–906 (94 saíram diferentes da c1; os outros 12 são iguais). O resto veio da c1.
**Emendas:** redesenhei os 16 quadros vizinhos com a cena nova. 14 saíram idênticos à c1; em 572 e 701 a maior diferença foi 6 em 255.
Não há salto de luz, cor nem posição.
**Render:** cerca de 72 s nos trechos e mais 36 s para refazer o plano de 6,7 s, porque na primeira tentativa o rosto dele encostava na borda.
Antes disso, a memória do Windows ficou abaixo de 2,5 GB duas vezes (esperei) e um reinício do Orca cortou um render, refeito do zero.

**Ainda vejo nos planos refeitos:** o traço da pálpebra fechada fica fino e a cor, um pouco lisa, se parar o quadro em 30,1 s;
a barra de 80 g aparece miúda por um quadro (19,33 s); a sombra da mão dele cai no avental (6,7 a 7,8 s).

# O que vem da v1

Medidas e defeitos abaixo são da v1 e valem para a v2, fora os três pontos acima.

- **Render da v1:** 10 min 45 s para os 945 quadros (24 amostras, 16 blocos de 60), sem a trava disparar.

## Pontos pedidos

| Ponto | No vídeo |
| :--- | :--- |
| Barra e "200 g" em 1,9 s | inteiros |
| Barra e mão em 16,8 s | barra inteira, perto da borda direita; "80 g" legível, acima da legenda |
| Barra e mão em 30,3 s | não cobre mais a maquininha; "80 g" legível. **A lateral esquerda da barra ainda encosta na borda e corta um fio** |
| Mão em 2,3 s | acima da legenda |
| R$ 50 → R$ 125 | R$ 50 de 25,9 a 27,1 s; R$ 125 grande por 1,1 s e depois no fundo até 29,1 s |
| Atendente sem boné | testa e linha do cabelo limpas; parece a mesma pessoa em todos os planos |

## Defeitos que ainda vejo

- **13,4 s:** ponto cor de pele no alto do cabelo do cliente.
- **6,5 e 11 s:** mancha clara na borda do cabelo do cliente. Franja em degraus nos planos fechados.
- **1,1 a 2,0 s:** o polegar do cliente passa na frente do cabelo.
- **29,1 a 29,6 s:** a legenda cobre a ponta do cartão e o cartão cobre parte do "R$ 10" da maquininha.
- **30,1 s:** a barra entra por baixo do selo "Preço de exemplo".
- **30,3 s:** faixa escura na costura da manga do cliente.
- **16 e 29 a 30 s:** ombros do atendente estufados.
- **26,9 a 28,3 s:** a legenda cai sobre as embalagens do fundo e "preço de exemplo" aparece duas vezes (etiqueta e selo).
- **28,4 s:** a cabeça do atendente chega à borda direita.
- **Cara brava do cliente** (8, 18 e 31 s): sobrancelha quase some.
- **3,3 a 4,4 s:** a palma pode não fechar por completo.
- **11,33 s:** a legenda troca um quadro depois do corte.

## Boca e voz (medida no MP4)

Em 14 das 18 frases a voz vem de 0 a 40 ms depois da boca. Nos três "custava dez" (2,1; 6,8; 11,4 s) o encaixe é fraco (r 0,45 a 0,52) e
a boca parece 90 a 100 ms adiantada; atrasá-la piorou, então ficou. O "tão" final (30 s) não deu medida confiável (r 0,15).

## Não conferido

- **O dono assistiu à v1; a v2 ninguém assistiu com som.** Na v2 olhei a folha inteira e, de perto, uma amostra dos quadros refeitos
  em todos os trechos; não vi um por um. A v1 eu tinha olhado em sequência, um quadro a cada quatro.
- O medidor de movimento deixou 22 avisos: um tranco leve do antebraço do atendente em 20,5 s e a mão rente ao peito do cliente de
  28,3 a 29,0 s. Nas folhas não vi defeito nesses trechos.
- Não reli os termos do Suno nem as licenças dos modelos nesta etapa (`FONTES.md` traz o que foi lido antes).
- `pytest` e `ruff` não rodaram; nada em `app/` mudou.

Sem commit, sem publicação, `pipoca-isca-pt/` intocada e nada apagado no C:. No D: apaguei só o perfil temporário que o render criou.
Os quadros estão em `data/cache/tmp-reduflacao/`: `c1` (v1) e `c2` (v2). `saida/previa.mp4` é a prévia leve antiga, não a entrega.
