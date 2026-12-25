# Ep. 5 (Banco Panamericano): revisão independente do som

Arquivo revisado: `entrega/video-final-9x16.mp4` (12:36, 127,25 s, sha256 `9a923636…`). Só som: nada de imagem, número ou texto da tela. Nada foi editado, publicado ou agendado.

**Resultado: nenhum achado GRAVE.** Há 2 achados MÉDIOS e 4 LEVES. Não ouvi o áudio; as conclusões vêm de medida (earshot, ffmpeg) e de uma transcrição independente (whisper-small) do áudio do MP4.

## Aviso sobre versões
Durante a revisão, o outro worker começou o novo render. Às 13:14–13:20 foram reescritos `voz/*.wav`, `voz/montada.wav`, `roteiro.tsv`, `timeline.json`, `legendas.json`, `entrega/legendas.srt`, `audio/registro-sons.json`, `audio/mix.wav` e `mixar5.py`. O MP4 revisado é o antigo (12:36). Por isso:
- Usei os tempos antigos dos efeitos (tabela de `licencas.md` e a leitura do registro que fiz antes da reescrita).
- O `legendas.srt` de hoje já é a versão nova e não serve para conferir o MP4 antigo depois de ~105 s (ver LEVE 4).

## MÉDIO
1. **Motor do carro mais alto que a voz (00:29.0–00:31.6).** `motor-gerado.wav` (volume 0,5). Mistura antes da normalização: base+motor −20,6 dBFS RMS contra voz −24,0 (3,4 dB acima da voz). Acima de 1,5 kHz o chiado do motor (−32,9) tem o mesmo nível do agudo da voz (−31,8). Em 2,6 s a voz fica por baixo. O earshot descreve o arquivo como "buzina de erro / aspirador" (z 3,3 e 2,5), não como motor; é dente de serra + ruído branco (`mixar5.py`). A fala "Pensa assim: você vende o seu carro pro vizinho" saiu correta na transcrição, então ainda se entende. Mesmo assim, quebra a regra "efeito por baixo da voz". Sugestão: baixar uns 8 dB, filtrar acima de ~2 kHz ou trocar o som.
2. **Efeitos graves sobre a fala, contra o aviso do próprio kit.** `sounds.json` marca "não usar por cima de fala" para `cinematic-metal-big`, `bass-sub-drop-medium` e `impact-deep-soft`, e dá `under_voiceover_db` de −8, −8 e −7. O que foi aplicado: −5,2, −5,2 e −8 dB.
   - 00:00.2: metal sobre "15 anos antes do Banco" (leito 4,6 dB abaixo da voz).
   - 01:15.4 (75,45): sub drop de 2,1 s cobre "4 bilhões e 300 milhões", o número central. Leito 4,0 dB abaixo da voz, mas só em graves (acima de 1,5 kHz: −75,9 dBFS). Provavelmente não atrapalha a dicção; confirmar ouvindo.
   - 01:57.6: impacto sobre "Balanço bonito", leito só 1,6 dB abaixo da voz na janela.
   Sugestão: subir o corte de graves da voz (ou baixar mais 3 dB) nesses três pontos.

## LEVE
1. **Salto de nível em "O socorro veio do mesmo FGC" (00:21.8–00:24.8).** A voz bruta dessa fala tem −18,1 LUFS; as outras ficam entre −19,3 e −21,4. Soma moedas (`money-coins-pour`). Pico de curto prazo −11,7 LUFS contra −14,1 do vídeo. Salto ~2,4 LU, dura 3 s. Os outros blocos variam só ±1 LU (−13,0 a −15,0).
2. **Pausas entre frases curtas.** Folga de 0,13–0,25 s entre as falas (`montada`), e pausas internas maiores que 0,44 s são cortadas por `montar_voz5.py`. Nenhum silêncio morto: a maior pausa é 0,85 s (02:03.8–02:04.6, "…chocou | e salva…"), e o fim tem 0,6 s de rabo. Só que o ritmo é contínuo, sem respiro (~2,1 palavras/s). Decisão de escuta do dono.
3. **Sem trilha musical.** O "fundo" é uma base de 55 + 82 Hz (−8,8 LU abaixo da voz), quase inaudível em celular. O earshot rotulou como "hip-hop/funk" por engano; trate como dado fraco. É uma escolha, não defeito. Pico verdadeiro −1,2 dBTP depois do AAC (a meta era −1,5): dentro do aceitável.
4. **Legendas.** Conferido no MP4 antigo por transcrição: de 00:00 a 01:45 as legendas começam na mesma palavra falada com mediana 0,01 s de diferença e pior caso +0,39 s (00:53,3, "vendeu cerca de 35%"); texto igual à fala. Depois de 01:45 não consigo conferir, porque o `legendas.srt` atual é o da versão nova (diz "R$ 50 bilhões", "em primeira instância", termina em 02:08) e o áudio antigo diz "47" e "sete ex-dirigentes". Não é defeito do MP4 antigo; é para quem renderizar de novo.

## O que está bom (com prova)
- (a) Inteligibilidade: a transcrição do áudio final bate com o `roteiro.tsv` frase por frase (só números por extenso viram dígitos). Nenhuma troca de palavra, inclusive na fala com motor (28,7–32 s). Zero amostras estouradas; pico bruto da voz entre 0,58 e 0,95 do fundo de escala (`rombo` 0,95, sem clipping).
- (b) Cortes de imagem: 16 cortes, 100% com um evento sonoro a menos de 100 ms (mediana 28 ms), 69% a menos de 1 quadro (acaso 39%). Dado fraco, pois o leito é denso. Efeitos vs fala: "empréstimo" (80,2) em "2,5 bilhões", "44 empresas" (88,0) em "ele deu", "450 milhões" (97,4) em "banco ao BTG": 0,2–0,8 s antes do número. Aceitável, e precisa ser conferido com a imagem.
- (c) Volume: −14,1 LUFS, LRA 3,0 LU, true peak −1,2 dBTP, 0 amostras estouradas, ruído de fundo −24,3 dBFS (leito, não chiado). Por fala no vídeo: −13,0 a −15,0 LUFS (exceto o LEVE 1).
- (d) Nenhum trecho abaixo de −45 dB por mais de 0,7 s (`silencedetect`).
- (e) Licença: ver abaixo.

## Licença dos sons
- 21 efeitos do SFX Kit by Wyzowl, todos em `licencas.md` e em `audio/registro-sons.json` com arquivo, caminho no kit, URL e sha256. Conferi o sha256 de cada um contra o arquivo da pasta e contra a cópia do kit em `data/sfx/kit/sounds/`: todos iguais. Licença do kit: CC0-1.0 (`LICENSE`, `sounds.json`, `README.md`). Nenhum efeito sem origem ou com direito incerto.
- `motor-gerado.wav` e `base-gerada.wav`: gerados em numpy (`mixar5.py`), "Generated" pela ADR 007. Sem arquivo de terceiros.
- Nenhuma faixa da Biblioteca de Áudio do YouTube, nenhuma trilha de terceiros.
- Falhas de registro, todas leves: o JSON dos dois sons gerados não traz o campo licença/URL (só `origem`); `licencas.md` diz "campo license" por som, mas o `sounds.json` traz a licença só no topo (CC0-1.0) e não por som; e o `registro-sons.json` está em `../audio/`, não em `entrega/audio/`, e hoje já traz os tempos novos (ex.: martelo 106,8 s contra 104,55 s no MP4 antigo).

## Não consegui ouvir nem medir
- Não ouvi nada: entonação, robotização, voz "de desenho", clique ou emenda nas junções dos blocos. A checagem de "voz real" do earshot (p_real 0,93 em 38–62 s) é de pouco valor para voz sintética.
- Chiado e sibilância da voz Azure Caio: só medi nível e transcrição, não ouvi a folha de escuta.
- Timbre de cada efeito do kit (só conferi pelo nome, sha e uso; o kit é CC0 e tem notas de uso próprias).
- Sincronia exata com a imagem dos efeitos ("martelo" em "Em 2018" a 104,55 s, 2 s antes de "condenou"; "contador" a 72,7 s): depende do quadro, que é de outro revisor.
- A voz e a mistura novas (13:14–13:20) não foram revisadas.

---

## Rodada 2 (arquivo novo, sha256 `74b8b539…cf4d9`, 128,08 s)

Só som, só os 4 pontos pedidos. Método: reconstruí a mistura (voz + cada efeito com o atraso e o volume do `mixar5.py`/`registro-sons.json`) e conferi contra `audio/mix-pre.wav`: diferença de −59,8 dB, ou seja, a reconstrução é fiel. O ganho do loudnorm do MP4 sobre a mistura é +6,1 dB, correlação 0,994 com o áudio do MP4. Comparei efeito e voz em janelas de 100 ms (RMS, antes do loudnorm; a diferença em dB vale também depois dele). "Fala ativa" = janela dentro de 12 dB da mediana da fala. Continuo sem ouvir nada.

### 1. Efeitos sobre a voz: RESOLVIDO em 3 de 4; o motor melhorou muito, mas não passa de 15 dB
| Efeito | Antes (rodada 1) | Agora, nas janelas com fala | Janelas piores |
|---|---|---|---|
| Metal, 0,2 s | 4,6 dB abaixo | mediana −18,6 dB, RMS total −19,0 dB | pior −11,0 dB |
| Sub drop, 75,45 s ("4 bilhões e 300 milhões") | 4,0 dB abaixo | mediana −19,6 dB, RMS total −18,5 dB | 2 janelas de 100 ms entre palavras a −4 e −2 dB (efeito a −38 dBFS, voz em pausa a −34/−37); fala contínua: 13 a 27 dB abaixo |
| Impacto, 118,7 s | 1,6 dB abaixo | mediana −32,5 dB, RMS total −22,7 dB | pior −18,3 dB. O golpe cai na pausa antes de "Balanço" (118,8 s), então não cobre palavra |
| Motor, 29,0–31,6 s | 3,4 dB ACIMA | mediana −11,6 dB, RMS total −9,7 dB | durante palavras: −6 a −21 dB; nas pausas (29,2–29,5 s e 30,7 s) ele aparece sozinho, até +6 a +15 dB |
- Corte do motor: volume 0,10 (era 0,5) e filtro passa-baixa em 1,2 kHz. O chiado acima de 1,5 kHz caiu de −32,9 para −83 dBFS, bem abaixo da voz (−31,9). Isso resolve o ponto de chiado da rodada 1.
- O pedido do worker era "mais de 15 dB". Isso vale para metal, sub drop e impacto (medianas e RMS), **não** para o motor: ele fica ~10–12 dB abaixo da voz, com janelas a −6 dB perto de 29,6–30,0 s. Pela minha medida, o worker superestima o motor; é "bem abaixo" no uso real, mas não >15 dB. Pico do efeito contra pico da voz: −16,9 dB.
- Outros efeitos que ainda chegam a menos de 8 dB da voz em 1 janela de 100 ms (não pedidos, não eram achados na rodada 1): martelo 106,8 s (−6,3 dB), `digital-scan-clear` 63,3 s (−5,5 dB), `money-coin-stack` 80,2 s (−5,8 dB), `mechanical-slider-heavy` 0,55 s (−6,9 dB), `foley-paper-slide` 38,4 s (−8,5 dB). São transitórios curtos; escuta humana decide.
- O martelo foi para 106,8 s e agora cai em "condenou" (transcrição: "condenou" a 106,7 s). Isso corrige a observação da rodada 1 (efeito 2 s antes da palavra).

### 2. Salto em "O socorro veio do mesmo FGC": RESOLVIDO (resta um salto equivalente em outro ponto)
- Recorte de 0,79× na voz e moedas a 0,14 (era 0,30) entre 21,7 e 24,9 s. Nível da fala no MP4: −13,0 LUFS contra mediana −13,95 das 18 falas (+1,0 LU; antes +2,4 LU). Curto prazo nessa janela: −12,9 a −14,9 LUFS. Moedas: mediana 32 dB abaixo da voz.
- O novo máximo de curto prazo do vídeo é **−11,9 LUFS a 1:32,5 (92,5 s)**, em "garantia2" ("as 44 empresas… SBT e Baú"). A fala bruta é mais alta (−19,3 LUFS) e no MP4 fica em −13,1 LUFS; fica 2,3 LU acima da mediana de curto prazo (−14,2). Dura ~2 s e é a própria voz, não efeito. Mesma ordem do salto antigo do socorro, mas em outro lugar. Achado LEVE novo (já existia na mistura antiga, mascarado pelo socorro).
- Faixa das 18 falas no MP4: −15,2 a −12,7 LUFS (rodada 1: −15,0 a −13,0).

### 3. Nível geral e pico: CONFIRMADO
−14,1 LUFS integrado, true peak −1,3 dBTP, pico de amostra −1,3 dBFS, 0 amostras estouradas, LRA 2,8 LU, curto prazo máximo −11,9 LUFS. Igual ao que o worker declara. A banda larga caiu de 20,5 para 12,9 kHz porque o ruído do motor saiu; a voz é limitada a 12 kHz de origem.

### 4. Falas regravadas (`condenados`, `compara`)
- **Nível: bate.** Voz bruta: condenados −20,3 LUFS (pico −1,8 dBFS), compara −21,3 (−1,7); as outras 16 falas ficam entre −19,3 e −21,4 (exceto socorro, −18,1, já tratada). No MP4: −14,0 e −14,8 LUFS contra mediana −13,95; fora do salto, dentro de ±1 LU.
- **Texto no áudio:** a transcrição independente confirma as regravadas no MP4 ("Em 2018, a Justiça Federal condenou, em primeira instância, sete ex-dirigentes do banco. No Master, o FGC pagou uns 50 bilhões. Aqui, a dívida chegou a cerca de 4 bilhões."). Inteligível. Não avalio o conteúdo.
- **Timbre:** `compara` bate com as demais (centroide 845 Hz, média das outras 822 ±136; faixa 3–6 kHz −11,0 dB contra −13,7 ±2,5; >6 kHz −17,5 contra −17,5). `condenados` é **mais brilhante** que as outras falas de entrega "firme": centroide 1070 Hz (outras "firmes" 645–743 Hz), 95% da energia até 6,1 kHz (outras "firmes" 2,0–2,9 kHz), faixa >6 kHz −12,7 dB (média das outras −17,5 ±2,5, ~+1,9 desvios). Está dentro da faixa de `convite` (1125 Hz, 6,3 kHz), mas destoa das vizinhas ("firmes"): pode soar mais sibilante/aberta no meio da série. É a medida mais perto de um defeito nas regravadas. Achado LEVE; só escuta humana diz se incomoda. Estimativa de altura (f0) foi grosseira (erros de oitava); não usei.
- Não medi a emenda (clique) entre regravadas e vizinhas; os fades de 180 amostras do `montar_voz5.py` ficaram iguais.

### Resumo da rodada 2
- **Resolvido:** metal, sub drop e impacto abaixo da voz (>15 dB na mediana), chiado do motor, salto do socorro (+2,4 → +1,0 LU), nível e pico gerais, nível das regravadas, martelo agora sobre "condenou".
- **Não resolvido ou novo:** motor só ~10–12 dB abaixo da voz (não >15; janelas a −6 dB e aparece sozinho nas pausas); fala "garantia2" em 92,5 s com salto de +2,3 LU; `condenados` mais brilhante que as outras falas firmes; efeitos curtos a −5 a −9 dB da voz em 1 janela (martelo, scan, coin-stack, slider, paper-slide).
- **Continua sem grave.** Ficam para escuta humana: entonação, robotização, sibilância da `condenados`, e os efeitos curtos acima.

---

## Rodada 3 (ajuste final, sha256 `ec90cabd…c7d6f4`, 128,08 s)

Mesmo método da rodada 2 (reconstrução da mistura com `audio/voz-mistura.wav`, resíduo −59,8 dB contra `mix-pre.wav`; áudio do MP4 contra `mix.wav`: correlação 0,9997; janelas de 100 ms). Não ouvi nada.

1. **Motor: abaixo da voz em todas as janelas com voz, mas a pior janela é −7,8 dB (não −12,1 dB).**
   - RMS total do motor contra a voz no trecho 29,0–31,7 s: −18,7 dB (antes −9,7). Mediana das janelas com voz: −18,1 dB (antes −11,6). Nenhuma janela com voz passa de −7,8 dB (antes +6,5).
   - Pior janela com voz (voz acima de −45 dBFS): **−7,8 dB, a 31,2 s**, onde a voz é a cauda de uma palavra a −37,5 dBFS (13 dB abaixo da fala média). Se contar só fala ativa (dentro de 12 dB da mediana, 22 janelas): **−9,3 dB, a 30,5 s**. O critério "abaixo de −8 dB" passa com fala ativa e falha por 0,2 dB com a definição mais larga. O −12,1 dB do worker não saiu em nenhuma das duas medidas; não sei qual janela ele usou.
   - Nas pausas (29,3–29,5 s e 30,7 s, voz abaixo de −47 dBFS) o motor aparece sozinho, mas em −43 a −54 dBFS, ~20 a 30 dB abaixo da fala. O trecho ficou audivelmente baixo por medida, não por escuta.
   - Metal, sub drop e impacto não mudaram desde a rodada 2 (medianas −18,6, −19,6 e −32,5 dB).
2. **`condenados`: a prateleira aproximou o timbre, sem igualar.** Mesma medida das outras falas "firmes" (pista, socorro, raio-x, rombo, garantia2).

   | Medida | Antes | Depois (voz da mistura) | Outras firmes (faixa) |
   |---|---|---|---|
   | Centroide | 1070 Hz | **776 Hz** | 645–743 Hz |
   | 95% da energia até | 6100 Hz | **2944 Hz** | 2042–2827 Hz |
   | Energia >6 kHz | −12,7 dB | **−16,9 dB** | −17,3 a −20,7 dB |

   Ainda fica ligeiramente acima da faixa das firmes (centroide +33 Hz, roll-off +117 Hz, >6 kHz +0,4 dB), mas dentro do conjunto de todas as falas (645–1100 Hz; 2042–6296 Hz). Distância à média das firmes: de +9 e +12 desvios para +2,1 e +1,6. No MP4 final, com efeitos e base (passa-altas 200 Hz): 848 Hz e 3233 Hz, contra 694–880 Hz e 2305–3174 Hz das firmes. Parecido com as outras; só escuta humana diz se a sibilância ficou natural. Não medi inteligibilidade depois da prateleira.
3. **Nível e pico: confirmados.** −14,1 LUFS, true peak −1,3 dBTP, 0 amostras estouradas, LRA 2,8 LU, curto prazo máximo −11,9 LUFS (o de 92,5 s em "garantia2", LEVE da rodada 2, sem mudança).

**Fechamento:** nenhum grave. Resolvido: nível e pico, timbre de `condenados` (quase). Pendente: o motor tem uma janela de 100 ms a −7,8 dB (31,2 s) sob a cauda de uma palavra; a cauda de `condenados` fica 33 a 117 Hz acima das firmes; e seguem os pontos de escuta humana (entonação, robotização, sibilância, efeitos curtos).
