# Ep. 5 (Banco Panamericano): revisão independente de imagem, texto e ritmo

Revisor: independente (não montou o vídeo). Arquivo revisado: `video-final-9x16.mp4` (127,25 s, 1080×1920, 24 q/s; leitura de `ENTREGA.md` só para localizar coisas). Nenhum arquivo do vídeo foi alterado. Som não foi revisado (outro revisor).

Método: 17 planos × 4 quadros (início, 1/3, 2/3, fim) em folhas de contato; quadros em tamanho cheio nos pontos suspeitos (carro, bônus, truque, BTG, Master); `ffmpeg` para cortes (`scene`), quadros pretos (`blackdetect`), imagem parada (`freezedetect` e `signalstats`) e silêncios (`silencedetect` na voz montada). As provas estão em `/tmp/rev5/` (folhas `sheetNN.png`, quadros em `g/`); os tempos abaixo bastam para refazer cada quadro com `ffmpeg -ss`.

## Resultado em uma frase
**Há 2 achados GRAVES** (um número escrito errado na legenda e um letreiro encoberto por uma peça quebrada). Não há quadro em branco, quadro preto nem corte que pule.

## GRAVE (impede publicar)

**G1. Legenda gravada diz "Em 2010oito," em vez de "Em 2018," (1:44–1:46).**
- Vê-se: no plano `condenados` a legenda mostra "Em **2010oito**," (quadro a 104,6 s; folha `sheet14.png`, 1º quadro). O mesmo erro está em `legendas.srt` (cue 67, `00:01:44,300`), em `legendas.json` (linha 401), em `scenes.json` (linha 330) e em `timeline.json`.
- A voz está certa: a transcrição por Whisper (`palavras.json`) tem "Em 2018, a Justiça Federal condenou 7 ex-dirigentes". Só o texto escrito está errado (parece conversão de "dois mil e dezoito" por extenso que deixou "oito" solto).
- O HUD do mesmo plano diz "2018" certo. Ou seja, a tela se contradiz.
- Correção mínima: trocar por "Em 2018," nos 4 arquivos e refazer o render.

**G2. O letreiro "SUA GARAGEM" fica encoberto por uma peça verde quebrada (0:37–0:38).**
- Vê-se: a partir de 37,1 s, um painel verde liso com um glifo quebrado (um "?" estreito num retângulo) aparece sobre o letreiro e fica até o fim do plano (38,1 s). O letreiro passa de "SUA GARAGEM" a "RAGEN" e depois "GEN". Prova: quadros 37,3 / 37,7 / 38,05 s (`/tmp/rev5/g/sign.png`, 4º a 6º quadros).
- Causa provável (`cenas5.py`, função `carro_p`, ~linha 270): o selo "✓" é desenhado com a fonte Lato, que não tem esse caractere; sai um retângulo verde com um glifo vazio, posto na altura do letreiro (z = 1,45–1,85) no lugar de ficar acima dele.
- Sobre o ponto que você já conhecia: o letreiro **não é cortado pela borda esquerda da tela** (quadros a 29, 31, 33, 35, 36,5 s: o texto fica a ≥ 45 px da borda). O que acontece de fato: (1) a câmera empurra a garagem para o canto e o "M" fica meio escondido pela coluna a 36,8 s; (2) a peça verde cobre o texto. O relato do autor ("cortado pela borda") descreve outro defeito.

## MÉDIO

**M1. Boneco com peça atravessando o corpo/cabeça.**
- 0:18–0:19 (`truque`): o bloco verde de dinheiro fica sobre a cabeça/ombros do diretor (quadro 18,5 s; `chars.png`, 2º quadro).
- 1:00–1:02 (`bonus`): a maleta "BÔNUS" cobre o tronco e o rosto do diretor fica meio escondido atrás dela (quadros 61,0 e 62,3 s; `chars.png`, 5º e 6º).
- 0:33 (`carro`): o vizinho fica com o carro vermelho dentro das pernas (quadro 33,0 s; `car_sheet.png`, 3º quadro).
- 1:39–1:43 (`btg`): moedas passam na frente do rosto do Silvio (quadros 101,5 e 103,0 s). Aqui só sobrepõe, não atravessa (LEVE).

**M2. A fala se contradiz: "emprestou" 2,5 bi e depois "emprestou cerca de 4 bi" (1:19 e 1:50).**
- Plano `emprestimo`: "O FGC emprestou R$ 2,5 bilhões ao grupo… e a dívida chegou a cerca de R$ 4 bilhões". Plano `compara`: "aqui, emprestou cerca de R$ 4 bilhões" e a tela "FGC EM 2010: ~R$ 4 BI".
- Fontes: F11/F12 dão o empréstimo de R$ 2,5 bi (9/11/2010); os R$ 4 bi são a dívida e vêm de uma só origem (F15, Estadão; L01 do próprio `fontes.md`). Na comparação com os 47 bi do Master, o valor de 2010 apresentado como "emprestou" sai diferente do que a fala disse 30 s antes.
- Correção mínima: "aqui, a dívida chegou a cerca de R$ 4 bilhões" (e trocar o rótulo "FGC EM 2010" por algo como "DÍVIDA, 2010–11").

**M3. Número na tela com data anterior à do fato (HUD × selo "DRAMATIZAÇÃO").**
- 0:09–0:25 (`garantia`, `socorro`) e 0:00–0:09 (`pista`): HUD "ROMBO REAL R$ 4,3 BI" com selo "NOV/2010". O R$ 4,3 bi só foi divulgado em 16/02/2011 (F16); em nov/2010 o número conhecido era R$ 2,5 bi (F11). Mesmo caso no plano `emprestimo` (1:19–1:27): selo "NOV/2010" com "DÍVIDA COM O FGC ~R$ 4 BI" desde o primeiro quadro, enquanto a voz ainda diz 2,5 bi.
- Sugestão: na `pista`/`garantia`/`socorro` usar o selo "2010–2011" (como a `pista` já usa) ou trocar o rótulo para "ROMBO (FEV/2011)"; no `emprestimo` começar o HUD em "R$ 2,5 BI" e subir para "~R$ 4 BI" junto da fala.

**M4. Condenação dita sem a ressalva que o próprio `alteracoes-factuais.md` promete.**
- 1:44–1:50: "Em 2018, a Justiça Federal condenou 7 ex-dirigentes do banco." + HUD "7 CONDENADOS" em vermelho. A linha L09 de `fontes.md` e `alteracoes-factuais.md` diz "Fala diz 'em primeira instância, em 2018'", mas a fala final **não** tem "primeira instância". A ressalva só está na descrição do post (e F23 registra que as defesas disseram que iriam recorrer). Pessoas reais; regra da checagem (decisão sem desfecho = DIVERGE).
- Correção mínima: "…condenou, em primeira instância, sete ex-dirigentes" (ou selo/HUD "1ª INSTÂNCIA").

**M5. Trecho que se arrasta: 1:19–1:27 (`emprestimo`) quase parado por ~8 s.**
- Movimento médio por segundo (crop da cena, `signalstats`): 0,06–0,08 de 79 a 87 s (os planos movimentados ficam em 0,4–1,3). Só se mexem moedas pequenas e a legenda. Prova: folha `sheet11.png`, os 4 quadros são quase idênticos.
- Também baixo: 1:53–1:57 (`compara`, 4,5 s com a torre vermelha já no alto e nada mexe; `freezedetect` mede 113,2–117,5 s sem alteração na cena) e 2:03–2:07 (`convite`, 4,5 s com os 5 prédios parados).

## LEVE

- **L1. "BANCO MASTER" encoberto e cortado** (1:58–2:01, `compara`/`moral`): o rótulo do prédio cinza fica atrás da torre vermelha e depois sai pela borda direita ("BA…" a 120,8 s; `master.png`). É texto na tela cortado, mas secundário (o número 47 está no HUD e na torre).
- **L2. Textos pequenos demais no celular**: "foto" (0:35–0:38, ~12 px), "EM CAIXA" menor (0:18), "FGC" na caixa verde (0:55), "2010: R$ 4 BI" e "MASTER: R$ 47 BI" nas placas (~14 px de altura). Os valores principais repetem no HUD grande, então só o "foto" e o "EM CAIXA" perdem sentido.
- **L3. "PANAMERICANO" truncado** no prédio do fundo (0:38–0:48, `carteiras`): o prédio de "OUTRO BANCO" cobre as últimas letras ("PANAMERICAN…").
- **L4. Espinhos verdes (lucro) atravessam a fachada e o letreiro "LUCRO"** (0:26–0:28, `banco`; quadros 2 a 4 de `sheet04.png`): decorativo, mas parece erro de modelagem.
- **L5. Antena preta fina** saindo do telhado do prédio no início do plano `btg` (quadro 96,9 s, `sheet13.png`, 2º): resíduo do cenário.
- **L6. Prédio com o letreiro "BANCO PAN" a partir do pagamento de jan/2011** (`btg`): as fontes dizem "atual Banco Pan" (source-16); não há fonte que dê a troca de nome naquele mês. Inofensivo, mas é uma data não ficha.
- **L7. "JEQUITI" empilhado como garantia na tela** (1:32–1:36): nenhuma fonte lista a Jequiti pelo nome (L12 do autor; só "fabricante de cosméticos", source-05#E14, e source-22#E11 diz que a Jequiti é a empresa de cosméticos). O autor disse que a Jequiti "aparece só como parte do grupo", mas na tela ela está na balança junto com SBT e Baú.
- **L8. "O banco vendeu cerca de 35% para a Caixa"** (0:48–0:58): source-05#E15 diz que "teve… 35% do capital total vendido" (passivo, sem sujeito) e source-08 diz que "a Caixa comprou"; a fala dá o sujeito ao banco. Quem vendeu foi o controlador, não o banco emissor (a fonte não afirma qual). Trocar por "a Caixa comprou cerca de 35%".
- **L9. Fecho "SÉRIE COMPLETA NO PERFIL" / "EP. 1 a EP. 5"** (2:03–2:07): promete os outros episódios no perfil; só vale se os quatro anteriores estiverem publicados na hora do post. A descrição também diz "Veja os outros episódios no perfil".
- **L10. Primeira frase**: "15 anos antes do Banco Master" e "o mesmo FGC" dependem do ep. 1 (não reabertos pelo autor; ver "não consegui conferir").

## O que passou
- **Selo "DRAMATIZAÇÃO" com data** está em todos os 15 planos com HUD, inclusive nos 4 com o Silvio Santos: `garantia` (NOV/2010), `emprestimo` (NOV/2010), `garantia2` (NOV/2010), `btg` (JAN/2011). O plano `carro` usa "EXEMPLO HIPOTÉTICO" (correto). `compara` usa "COMPARAÇÃO: 2010 × 2025" e `convite` usa "SÉRIE: 5 ESCÂNDALOS".
- **Número do Master é "uns R$ 47 bi" em todo lugar**: narração (Whisper: "uns 47 bilhões"), legenda ("uns R$ 47 bilhões", cue 73), HUD ("~R$ 47 BI"), placa/torre ("MASTER: R$ 47 BI"), `descricao.txt`. Nenhum "50" no vídeo, legenda, roteiro ou descrição.
- **Números em algarismos nas legendas**: tudo certo, exceto a falha G1 ("2010oito"). "15 anos", "R$ 4,3 bilhões", "R$ 2,5 bilhões", "R$ 100 milhões", "R$ 450 milhões", "44", "7", "35%" estão em algarismos.
- **Legenda dentro da zona segura** (y ≈ 71% da altura), nenhuma sobreposta a outra, cada cue com 1–4 palavras.
- **Sincronia da legenda**: os começos de cue batem com a volta da voz dentro de ±0,2 s nos pontos medidos (9,43; 25,00; 29,6; 34,2 s etc.). Os tempos vêm da Whisper (aproximados), então não conferi a boca da palavra em cada cue.
- **Cortes**: 16 cortes detectados em 9,46; 15,0; 21,75; 25,0; 28,67; 38,25; 48,5; 58,08; 63,08; 71,54; 78,92; 87,13; 95,96; 104,33; 110,0 e 121,25 s, todos na emenda dos planos da `timeline.json` (a diferença de 0,13–0,25 s entre as falas é a pausa normal). Sem quadro preto, sem quadro duplicado visível, sem quadro em branco.
- **Visual**: os 17 planos têm cenário e câmera diferentes (banco, balança, cofre, prédios, torre de comparação); não é um visual único do início ao fim.
- **Fatos conferidos contra `fontes.md`/`alteracoes-factuais.md`** (17 falas e os textos de tela): 11 passam sem ressalva (`garantia`, `socorro`, `banco`, `carro`, `carteiras`, `bonus`, `raiox`, `rombo`, `garantia2`, `btg`, `moral`; `convite` é só convite). Com ressalva: `pista` (L10), `truque` ("diretores vendiam dívidas": fonte do Banco Central fala do banco; o autor já listou o ponto), `emprestimo` (M2, M3), `condenados` (G1, M4), `compara` (M2), `bolsa` (L8). Opinião: nada vira dado na tela; o "diretores levaram mais de R$ 100 milhões em bônus" está atribuído a "a acusação diz" (F08), correto.
  - Observação de checagem (CONEXÃO): a frase `garantia` (0:09) diz que Silvio pôs o SBT como garantia sem dizer de quê; a explicação só chega no `emprestimo`/`garantia2` (1:19). Funciona como gancho, mas quem ouve só entende no fim.

## Ritmo (Tarefa 2)
- **Pausas mortas > 1 s: não há.** Silêncios da voz (`silencedetect` a −38 dB, ≥ 0,25 s): o maior é 0,85 s (2:03,8–2:04,6, entre "mais te chocou" e "e salva"), depois 0,7 s (31,9–32,6), 0,6 s (33,7–34,3 e 36,2–36,8) e 0,48 s (8,9–9,4, troca do plano 1 para 2). Nenhum chega a 1 s. Pausa na emenda de planos: 0,13–0,25 s.
- **Trechos que se arrastam**: M5 acima (1:19–1:27 e 1:53–1:57, mais o 2:03–2:07 final). O resto tem movimento de 0,2 a 2,8.
- **Duração**: 127 s contra ~118 s do roteiro; o autor já avisou. Nenhum plano passa de 10,1 s.

## O que não consegui conferir
- **O som e a boca da voz com a legenda**: não ouvi o vídeo; a sincronia vem da transcrição Whisper de `palavras.json` e dos silêncios medidos, sem escuta humana. Não conferi o tranco da cabeça de cada boneco quadro a quadro (a 24 q/s só vi quadros parados em ~12 instantes); defeito de movimento só aparece em reprodução.
- **"Quinze anos antes do Banco Master" e "No Master, o FGC pagou uns R$ 47 bilhões"**: dependem do ep. 1; o autor não conseguiu abrir os PDFs do FGC (HTTP 403) e eu não tive acesso ao ep. 1 nem rede.
- **"Dívida de cerca de R$ 4 bilhões"** tem uma só origem (Estadão), como o próprio `fontes.md` diz.
- **A escolha final do número do Master** (47 ou outro) é decisão pendente do dono; só confirmei que está igual em todo o vídeo.
- **`previa-bloco1-15s.mp4`**, `licencas.md` e a licença das peças 3D não foram revisados nesta tarefa.
- Não conferi os 3.054 quadros um a um; dependi de 68 quadros em folhas + cerca de 30 quadros de detalhe + as medições do ffmpeg acima.

---

# Rodada 2 (arquivo novo: 128,08 s, sha256 `74b8b539f2fc13b60116b75cb9c527abd9dfa2fd7d08310143aed5a9afdcf4d9`, conferido com `sha256sum`)

Só os 8 pontos pedidos. Método igual ao da rodada 1: 18 planos × 4 quadros, quadros em tamanho cheio nos pontos de correção, `signalstats`/`freezedetect`/`blackdetect`/`silencedetect`, corte detectado por `scene`. Provas em `/tmp/rev5c/` (`sheetNN.png`, `carro.png`, `chars.png`, `misc.png`).

**Resultado: nenhum achado GRAVE novo. Os 2 graves da rodada 1 (G1 e G2) estão resolvidos.**

| # | Pedido | Resultado | Prova |
|---|---|---|---|
| 1 | Legenda 1:44 "Em 2018," | **Resolvido.** A legenda gravada diz "Em 2018, a Justiça" (quadro a 104,6 s) e o HUD diz "2018". `legendas.srt` cue 67: "Em 2018, a Justiça". A voz (Whisper) também diz "2018". | `sheet14.png` 1º quadro; `legendas.srt` |
| 2 | Selo não cobre "SUA GARAGEM" (0:37–0:38) | **Resolvido.** O visto agora é uma placa verde com um "✓" desenhado, acima do telhado; o letreiro aparece inteiro em 31,5; 33; 35,5; 36,8; 37,5 e 38,05 s. A câmera também não empurra mais a garagem para a borda. | `carro.png` |
| 3 | Selo do HUD de R$ 4,3 bi "FEV/2011" | **Resolvido em parte, o que importa foi corrigido.** O "NOV/2010" sumiu de todo plano com R$ 4,3 bi. Só o plano `rombo` (1:11–1:19) tem o selo literal "FEV/2011" (quadros 3 e 4: "ROMBO REAL R$ 4,3 BI"). Nos planos `pista`, `garantia` e `socorro` o HUD "ROMBO REAL R$ 4,3 BI" continua e o selo agora é "2010–2011" (faixa que inclui fev/2011), não "FEV/2011". Se a ordem era "FEV/2011 em todo lugar com 4,3", isso não foi feito; é MÉDIO/LEVE, não grave. O `emprestimo` ficou melhor do que pedido: HUD "R$ 2,5 BI" ("EMPRÉSTIMO DO FGC") e muda para "~R$ 4 BI" ("DÍVIDA COM O FGC") junto com a fala, selo "2010–2011". | `sheet00/01/03/10/11.png` |
| 4 | Condenação "em primeira instância" | **Resolvido.** Fala (Whisper: "condenou, em primeira instância, sete ex-dirigentes"), legenda gravada ("em primeira instância," a 108,3 s) e `legendas.srt` cue 69 dizem. O HUD "7 CONDENADOS" continua sem "1ª instância", mas a fala e a legenda dizem. | `misc.png` (topo); `legendas.srt` |
| 5 | Peça que atravessava boneco | **Resolvido.** `truque` (18,0 e 18,8 s): o bloco verde fica na porta, abaixo do ombro; `bonus` (60,5 e 62,0 s): a maleta fica ao lado, sem cobrir tronco nem rosto; `carro` (31,5 e 33,0 s): o vizinho fica junto do "OUTRO BANCO" e o carro para antes dele, sem passar pelas pernas; `btg` (101,0 e 102,5 s): as moedas passam abaixo do rosto do Silvio. | `chars.png`, `carro.png`, `misc.png` |
| 6 | Trechos parados mais rápidos | **Resolvido.** Movimento médio por segundo no recorte da cena: 1:19–1:27 foi de 0,06–0,08 para 0,59–1,23; 1:53–1:57 foi de 0,00–0,06 para 0,47–0,70 (`compara` agora 112–119 s); o final `convite` (2:03–2:08) foi de 0,06 a 0,34 (parado ~4,5 s) para 0,34–0,97. O `freezedetect` (−60 dB, ≥ 1 s) não acha mais nenhum trecho parado no recorte da cena. Ainda baixos, mas já eram assim e não foram pedidos: início do `btg` (96–98 s, 0,06–0,19) e `condenados` (105–111 s, 0,11–0,43). | `signalstats` |
| 7 | Nenhum R$ 47 bi na tela nem na legenda; o número é R$ 50 bi | **Resolvido.** HUD "~R$ 50 BI" (planos `compara`, `moral`, `convite`), torre/placa "MASTER: ~R$ 50 BI", legenda gravada "uns R$ 50 bilhões;", `legendas.srt` cue 73, `descricao.txt` ("cerca de R$ 50 bilhões") e voz (Whisper: "uns 50 bilhões"). Nenhum "47" em tela, legenda ou descrição (busca no `.srt`, `.txt`, `scenes.json`, `legendas.json`, `cenas5.py`, `quadro5.py`; os "47" que sobram em `ENTREGA.md`, `alteracoes-factuais.md`, `fontes.md` e `facts.json` são a nota que registra o número do ep. 1; os do próprio relatório da rodada 1 acima ficam como histórico). **Ressalva, sem ser novo:** o autor registra que nenhuma das 22 fontes sustenta R$ 50 bi (lacuna L06) e o ep. 1 publicado diz 47: os dois episódios ficam com números diferentes. A decisão é do dono; não é defeito de imagem. | `sheet16.png`, `sheet17.png`, `legendas.srt` |
| 8 | Nota do letreiro "SUA GARAGEM" corrigida nos arquivos | **Resolvido.** `ENTREGA.md` (item 8 de "O que mudou") e `alteracoes-factuais.md` ("Correção de nota anterior") dizem que o letreiro não era cortado pela borda e que o que o cobria era o selo "✓" e o ajuste de letreiros. Isso bate com o que medi na rodada 1. A frase antiga ("cortado pela borda esquerda") não aparece mais em `ENTREGA.md`, `alteracoes-factuais.md`, `fontes.md`, `licencas.md`, `revisao-som.md` nem na descrição. | `grep` |

**Conferências de passagem (nada novo grave):**
- Cortes (16, nas emendas da `timeline.json`: 9,46 … 112,04; 122,67 s), sem quadro preto e sem quadro duplicado visível. Duração 128,08 s.
- Pausas na voz montada: o maior silêncio é 0,85 s (2:05,2–2:06,0), nenhuma pausa ≥ 1 s.
- Legendas: números em algarismos; "uns R$ 50 bilhões;" legível; cue 69 na hora certa ("primeira" a ~107,7 s no Whisper, cue de 107,58 a 109,04 s).

**Ainda não resolvido (MÉDIO/LEVE, nenhum novo grave):**
- Selo literal "FEV/2011" só no plano `rombo` (ponto 3 acima).
- "BANCO MASTER" ainda sai pela borda direita (1:59–2:02, plano `moral`: "ANCO MASTER", "CO MASTER"); é o L1 da rodada 1.
- Um ponto verde de 3–4 px aparece acima do telhado da garagem a 36,8 s (quadro `carro.png`, 4º); some em seguida.
- O "SÉRIE COMPLETA NO PERFIL" e os "EP. 1 a EP. 5" (L9) seguem como estavam.
- R$ 50 bi do Master sem fonte aberta e diferente do ep. 1 (decisão do dono; ver ponto 7).

**Não consegui conferir nesta rodada:** o áudio (não ouvi; a voz foi lida pela transcrição Whisper do `palavras.json`, que pode não ter sido refeita para o arquivo novo; confirmei o áudio só pelos silêncios de `voz/montada.wav`, que é a voz que o autor diz ter usado), tranco de cabeça em reprodução, e todo o resto do vídeo fora dos 8 pontos.

---

# Rodada 3 (arquivo final: 128,08 s, sha256 `ec90cabd07ae54c83f0f117236fc9590df72809d5b8bf502074c6a6766c7d6f4`, conferido com `sha256sum`)

**Resultado: sem achado grave novo. O L1 (rótulo "BANCO MASTER" cortado) está resolvido.**

1. **"BANCO MASTER" inteiro (1:52–2:05): resolvido.** Quadros a 112,5; 114; 115,5; 117; 118,5; 119,5; 120,5 e 121,5 s (planos `compara` e `moral`): o prédio cinza e o rótulo "BANCO MASTER" ficam inteiros, nunca atrás da torre vermelha nem fora da borda direita. No arquivo da rodada 2 o rótulo saía por ali ("ANCO MASTER", "CO MASTER") nos quadros de 119 a 121 s. No fecho (`convite`, 122,7; 124; 126 e 127,8 s) o rótulo não aparece (só os prédios EP. 1 a EP. 5, o cofre e "SÉRIE COMPLETA NO PERFIL", todos dentro do quadro). Prova: `/tmp/rev5c/r3_sheet.png` e `/tmp/rev5c/moral_cmp.png` (em cima o novo, embaixo o antigo).
2. **Nada mudou de forma que cause grave novo.** Comparei 4 quadros por plano (18 planos, mesmas posições da rodada 2) com os da rodada 2: os 15 primeiros planos (`pista` a `condenados`, 0:00–1:52) têm diferença média de pixels **0,00**, ou seja, são idênticos aos de antes. O `convite` mudou 0,05–0,09 (câmera/prédios, imperceptível). Só `compara` (diferença 1,9–2,3) e `moral` (2,3–19,5) mudaram: a câmera agora enquadra o prédio do Master e ele ficou inteiro; o HUD "~R$ 4 BI" / "~R$ 50 BI", a torre "MASTER: ~R$ 50 BI", a legenda "uns R$ 50 bilhões;" e as legendas do fecho continuam iguais. Sem quadro preto (`blackdetect`), sem trecho parado ≥ 1 s na cena (`freezedetect`), duração 128,08 s igual à da rodada 2.

**Fica como estava (não é novo):** R$ 50 bi do Master sem fonte aberta e diferente do ep. 1 (decisão do dono); selo literal "FEV/2011" só no plano `rombo`; "SÉRIE COMPLETA NO PERFIL" depende dos 4 episódios anteriores estarem publicados.

**Não conferi:** o áudio (não ouvi; não era o pedido), nem quadro a quadro os planos já idênticos.
