# Revisão independente: Ep. 3 (123 Milhas), vídeo vertical de 152 s

Revisor: não montou o vídeo. Nada foi editado, publicado, agendado ou commitado. Quadros-prova em `entrega/revisao-quadros/q_<tempo>s.png`.
Método: folhas de contato a cada 2 s, extração de quadros nos planos em close e nos cortes, medição de movimento (YDIF do palco), freezedetect, detecção de pausas na banda da voz, e leitura de `roteiro.tsv`, `cenas.py` e `timeline.json` contra `fontes.md` e `alteracoes-factuais.md`.
A skill `checagem` pede `facts.json` e `scenes.json`, que este episódio não tem. Apliquei os critérios dela (número, data, nome, relação, causa, atribuição) à narração e ao texto da tela: 22 planos (todas as falas do `roteiro.tsv`) conferidos, 5 com problema (M4 a M6 e L2, L3).

## GRAVE (impede publicar)

Nenhum achado grave de imagem ou de texto no próprio vídeo: nenhum número inventado na tela, nenhuma legenda gravada com número por extenso, nenhum quadro em branco.
Há **um impedimento de processo**, G1.

- **G1. A entrega não está sincronizada.** `video-final.mp4` e `final.mp4` são de 20:44, e `ENTREGA.md` fala em 77 cues. `legendas.srt` (105 cues), `voz/montada.wav`, `timeline.json`, `legendas.json` e `cenas.py` são de 23:16/23:17. O `cenas.py` novo traz close-ups (`FOCUS`) e expressões (`EXPR_SHOT`) por plano, e **nada disso aparece no vídeo** (ver M1). O `.srt` entregue não é a legenda gravada: a gravada tem ~85 mudanças e outra quebra de linhas. Ex.: gravada "Mais de 700 mil pessoas estão na" (0:00–0:03), SRT "Mais de 700 mil pessoas" (0:00,08–0:02,27). Se há re-render em curso, esta revisão vale só para o MP4 de 20:44. O `.srt` só serve para o vídeo se for regenerado junto.
  Prova: `ls -l --time-style=full-iso` (acima) e cuts/FOCUS ausentes após 0:15.

## MÉDIO

- **M1. Personagens parados e sem expressão em ~2:15 dos 2:32; sem close após 0:15.** Só o bloco 1 tem close (0:02,6–0:06,9, vendedor com rosto neutro). De 0:15 a 2:32 o palco é plano geral, com figuras de ~100 px de altura num quadro de 1080 px, sem mudança de rosto nem de gesto. Movimento do palco (YDIF médio por 4 s): ≈0,02–0,10 em 0:20–0:36 (**0:32–0:36 = 0,000, imagem congelada**), 0:44–0:60, 1:04–1:28 e 2:20–2:24. É o motivo de rejeição que o dono já deu ("bonecos parados"). Prova: `freezedetect` no palco, trechos de 0:19,5 a 0:36 (16 s), 0:36–0:43 (7 s), 1:06,8–1:15,7 (9 s), 1:19–1:28 (9,5 s), 1:59,6–2:10 (10,5 s).
- **M2. Letreiro CANCELADO encoberto (autor já sabia), 0:06–0:15.** Barras vermelhas da grade e figurantes cobrem a palavra, e só restam "CA CELADO" (0:14) ou "C…" (0:08). O sinal "123 MILHAS" fica cortado pela grade ("123 MI…") e pelo enquadramento ("…AS" na borda esquerda, 0:02–0:05). Em 0:03–0:05 o CANCELADO aparece e some sozinho. Provas: `q_3.8s.png`, `q_8.0s.png`, `q_14.0s.png`.
- **M3. Texto 3D ilegível ou cortado.** "VOUCHERS" no armário (1:52–1:58) vira ruído pontilhado (`q_114.0s.png`). "RECUPERAÇÃO JUDICIAL" e "R$ 2,3 BI" (2:00–2:10) ficam de lado e quase sem leitura: só "AL" aparece (`q_122.0s.png`). "HOTEL PAGO", "A EMITIR", "PEDIDOS PENDENTES" e "HOTMILHAS" têm ~10 px de altura num celular. Em 2:28–2:32 a câmera gira e "10% AO MÊS" e "EP. 4 — AMANHÃ" ficam deitados e cortados (`q_150.0s.png`). A informação se salva pela faixa de título e pela legenda, mas o texto no palco não cumpre função.
- **M4. Preço na tela adianta a fala, em 1:06–1:10.** A faixa já diz "Faltam R$ 700" em 1:06, a narração só chega a "faltam R$ 700" em ~1:10. A placa do balcão mostra "R$ 700" em 1:08, enquanto a voz diz "o assento custa R$ 1.200". Fica uma placa de preço com um valor que não é preço (700 é a diferença). Provas: `q_66.0s.png`, `q_68.6s.png`, `q_70.5s.png`. Não é número inventado, só mal sincronizado e confuso.
- **M5. Fato sem ficha em `fontes.md`.** (a) "A empresa comprava milhas paradas de pessoas comuns e usava essas milhas para emitir passagens mais baratas" (0:19,5–0:28; faixas "Da milha ao bilhete" e "EMISSÃO COM MILHAS") não tem fonte nem em `fontes.md` nem em `alteracoes-factuais.md`. (b) "Imagina prometer 10% de lucro garantido todo mês" e a caixa "10% AO MÊS" (2:24–2:32) também não têm fonte e vêm do briefing (item 23, só "dependência de calendário"). O fato é de outro caso (Faraó dos Bitcoins) e hoje não está ficado em lugar nenhum. (c) "Amanhã, no episódio 4" só vale se o ep. 4 sair no dia seguinte (já registrado pelo autor).
- **M6. "denunciou cinco sócios" (2:14).** `fontes.md` diz "cinco integrantes" (denúncia) e, da decisão que a aceitou, "sócios e administradores". Dizer "sócios" para os cinco vai além da fonte. Correção mínima: "cinco integrantes do grupo".

## LEVE

- **L1. Mãos atravessando o corpo.** Em 0:08 (`q_8.0s.png`), na fila, duas viajantes têm os braços estendidos que entram no peito do homem de terno ao lado. Em tamanho de celular pode passar, mas o dono rejeita atravessamento.
- **L2. "11 dias depois".** 18/08 + 11 = 29/08 (data da reportagem). `fontes.md` lembra que o TJMG cita 28/08 para o protocolo. É 10 dias ou 11, conforme a fonte. Já havia nota; vale uma frase em `descricao.txt`.
- **L3. "Quando você pagava, a empresa só comprava o seu assento depois".** A fonte (Tecnoblog) diz "emissão só depois da confirmação do pedido", não "depois do pagamento". A diferença é pequena, mas a frase vira o eixo do vídeo.
- **L4. Pausas de voz.** Nenhuma pausa morta maior que 1,0 s. As mais longas são ~0,9–1,0 s em 0:24,5, 0:57,5 e 1:38,7 (todas fim de frase). O vídeo acaba em 152,00 s com a última palavra em ~151,84 s: sem respiro final (0,16 s).
- **L5. Ritmo da voz.** O autor admite aceleração de 1,08× a 1,24× (bloco 5). Não medi o efeito na compreensão; os trechos de 1:58–2:10 e 2:24–2:32 são os mais densos.
- **L6. Cortes.** Só há 4 cortes de câmera visíveis (0:02,6, 0:07, 0:10,8 e 0:15), e em 0:15–2:30 só troca o conjunto de cena num palco igual. Não há salto, quadro em branco ou quadro repetido.
- **L7. Faixa "ATÉ 50% OFF DIVULGADO PELA EMPRESA" e "R$ 2,3 bilhões / DÍVIDA, NÃO CAIXA".** Texto correto e atribuído. Sem ressalva.

## Conferido sem problema
Números e datas: "mais de 700 mil" credores (fonte: ≥700 mil / >772 mil), R$ 2,3 bilhões (R$ 2.308.724.726,25), "dia 18", "setembro a dezembro daquele ano", "3 empresas" (Art Viagens, HotMilhas, Novum), "cinco" denunciados, "Senacon" (não Procon), "segundo a empresa" (tarifas), "para a promotoria" (inviável um ano antes), "R$ 500 / R$ 1.200 / R$ 700" (700 = 1.200 − 500; marcado hipotético), "1.000 bolos" (hipotético). Legendas gravadas e SRT: todos os números em algarismos (700 mil, R$ 2,3, 1.000, R$ 500, R$ 1.200, R$ 700, 18, 2023, 11, 3, 10%, 4). Sem legendas sobrepostas, sem trecho sem legenda gravada.

## Não consegui conferir
- Sincronia palavra a palavra do `.srt` e da legenda gravada com a voz (sem ASR: só conferi pausas e mudanças de legenda por energia e pixel). Pelo gap de voz, o desvio parece < 0,5 s.
- Boca escura, olhar que some e tranco de cabeça: as figuras são pequenas demais (~30 px de rosto) e só o close de 0:03–0:06 tem resolução. Ali não vi nenhum desses defeitos. Cabeça e tranco em movimento não foram estudados quadro a quadro.
- Fontes primárias (autos do TJMG, relatório do administrador, Senacon): não lidas; conferi só contra `fontes.md`. Estado atual do processo (2026) não verificado.
- Licença da fonte Lato (pendência do próprio autor) e áudio da trilha/efeitos (só medi o nível; não ouvi).
- O que o vídeo seria com o `cenas.py` novo de 23:17: não renderizei (sem permissão para render).
