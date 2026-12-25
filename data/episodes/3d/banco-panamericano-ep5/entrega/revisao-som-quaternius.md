# Revisão independente do som: Ep. 5 Banco Panamericano, versão com cenário Quaternius

Arquivo revisado: `entrega/video-final-9x16.mp4`, sha256 `65190197e209c63f010ffb9073d5b9c56bd4782cef64a4cb8082ce8213298845` (conferido, 128,083 s, AAC 48 kHz estéreo). A prévia `previa-bloco1-15s.mp4` (sha256 `fa8b053f…2d10`) tem o mesmo áudio dos 15 s iniciais (diferença −56 dB, só do AAC).
Nada foi editado, publicado ou agendado. **Medir não é ouvir: nada abaixo diz que o som está bom. A escuta é do dono.**

## Resultado em uma linha
**Não há achado GRAVE** (nada que, pela medida, impeça publicar). Há 3 achados MÉDIOS e 5 LEVES, abaixo.

## O que confere e o que não confere nas afirmações do autor
| Afirmação | Medido por mim | Veredito |
|---|---|---|
| −14,1 LUFS | −14,1 LUFS (earshot `measure` e ffmpeg ebur128); prévia −14,0 | confere |
| Pico −1,2 dBTP | −1,2 dBTP; 0 amostras estouradas (clipping) | confere (mas o alvo do `mixar5.py` era −1,5; ver L3) |
| Efeitos ≥ 16 dB abaixo da voz (pior janela −16,1 dB) | **não reproduzido**: ver M1 | NÃO confere |
| Sem trecho parado > 1 s | maior silêncio no áudio: 0,85 s (125,15–126,00 s). Nenhum acima de 1 s | confere (ver M2 sobre 0,7–0,85 s) |

Reconstruí o áudio do vídeo só com `voz/montada.wav` (com o −2 dB em 21,7–24,9 s) + os 21 efeitos de `registro-sons.json`: o resíduo contra `audio/mix-pre.wav` é −81 dB. Ou seja, **o vídeo não tem nenhum outro som além de voz + esses 21 efeitos** (sem trilha, base ou motor). O `timeline` do earshot marca "funk music, vocal chop" nas seções: é palpite do modelo CLAP sobre voz sintética com efeitos, não há trilha (a reconstrução prova).

## MÉDIO
**M1. Efeitos mais altos que o autor declara, e dois deles 3 dB mais altos que a medição dele.**
- Medi janelas de 100 ms com voz ativa (> −30 dBFS) e o efeito (soma) no mesmo trecho, na mistura antes da normalização (a diferença não muda com a normalização). 107 janelas têm efeito sob voz: **16 estão acima de −16 dB, 3 acima de −12 dB, 1 acima de −8 dB.**
- Piores: 106,8 s martelo (`impact-medium-hard` + `foley-wood-touch`, sobre "condenou,"): **−6,8 dB** da voz (cada um sozinho −9,5 dB); 63,4 s raio-x `digital-scan-clear`: −8,5 dB; 1,1 s `slider-heavy`: −9,9 dB (no começo da fala; a soma com o metal em 0,9 s chega a −10,7 dB); 114,3 s `data-bar-grow`: −12,1 dB; 0,4 s `cinematic-metal-big`: −12,9 dB; 124,6 s `notification-success-soft` (sobre "te chocou", o pedido final): −12,9 dB; 15,3 s `digital-glitch`: −12,9 dB.
- Causa de parte da diferença: `medir_som.py` tira a média do RMS do efeito inteiro e trata voz e efeitos como mono. No `ffmpeg` (`mixar5.py`) a voz mono e os efeitos mono sobem a estéreo com −3 dB cada, mas `cinematic-metal-big.wav` e `appear-dissolve.wav` são estéreo e **não** perdem os 3 dB: ficam 3 dB mais altos contra a voz do que o relatório mede (metal: −15,8 → −12,9 dB; `appear-dissolve` em 67,0 s: −19,0 → −14,8 dB). O resíduo de −81 dB da reconstrução confirma o −3 dB.
- Contra o limite do próprio SFX Kit (`under_voiceover_db` de cada som, −2 a −8 dB) tudo cabe. A falha é só contra a barra "16 dB" que o autor escreveu. Se a barra vale, a afirmação está errada; se vale o limite do kit, está tudo dentro. O dono decide pela escuta.

**M2. Pausas dentro da fala de 0,7–0,85 s, sem nada por baixo (sem trilha).**
- Silêncio (< −42 dBFS, janelas de 50 ms) dentro das falas, de 0,7 s ou mais: 2,05–2,80 s (0,75, depois de "Master,"); 11,10–11,85 (0,75, depois de "dono,"); 31,95–32,65 (0,70); 56,35–57,10 (0,75); 115,0–115,85 (0,80 em dois pedaços); 121,95–122,65 (0,70); 125,15–126,00 (0,85, no pedido de "comenta… e salva"). Ao todo 30 pausas ≥ 0,3 s dentro das falas.
- Nenhuma passa de 1 s, mas o dono pediu "sem pausas mortas" e aqui o nível cai a −42 a −50 dBFS sem cama sonora. O `ENTREGA.md` registra só as pausas de 0,13–0,25 s entre blocos como decisão do dono; estas, maiores, estão dentro das frases e não aparecem lá.

**M3. Saltos de nível entre blocos (voz gerada varia ±1,5 dB; mistura varia 2,5 LU).**
- LUFS por bloco (ebur128 sobre o trecho de cada fala): `bonus` −12,7; `garantia2` −13,1; `socorro` −13,1; `bolsa` −13,6 … `btg` −15,0; `carro` −15,0; `compara` −15,1; `moral` −15,2. Maior salto entre blocos vizinhos: `garantia2` → `btg` (95,8 s): **−13,1 → −15,0 LU, 1,9 LU**. Também `bonus` (−12,7) sobe 1,3 LU contra `carteiras`/`bolsa` vizinhos. Curto prazo máximo −12,1 LUFS em 89,5–92,5 s (`garantia2`), 2 LU acima da média.
- A voz sozinha, nas partes com fala, vai de −17,8 dBFS (`socorro`, já com −2 dB aplicado) a −21,1 (`compara`): 3,3 dB entre blocos antes da normalização. O autor corrigiu só o `socorro` (−2 dB) e o `condenados` (agudos).

## LEVE
- **L1. Silêncio digital duro nas emendas.** 17 trechos de zero exato de 0,11 a 0,26 s (0,00–0,17; 9,32; 14,84; 21,62; 24,75–24,99; 28,54; 38,10; 48,22–48,47; 57,94; 62,92; 71,40; 78,63–78,88; 86,97; 95,79; 104,17; 111,78–112,03; 122,51), 3,1% do áudio. Sem som de ambiente, a corrida a zero entre blocos pode soar como corte. É a decisão de pausa do dono; registro só para a escuta.
- **L2. `impact-heavy-soft` (SBT no prato) em 11,30 s cai na pausa depois de "dono,", 0,9 s antes de "SBT" (12,17 s).** Não conferi se casa com a imagem (revisão de imagem é de outro revisor). O `timeline` do earshot acha o ataque em 11,30 s (+3 ms do cue). Também `pop-medium-in` (visto verde, 36,70 s) cai logo antes de "como" (37,26 s) e `foley-paper-touch` (34,60 s) no silêncio antes de "mas": são eventos de imagem, não de fala.
- **L3. Pico verdadeiro −1,2 dBTP, acima do alvo −1,5 dBTP do `mixar5.py` e do ADR 054** (o AAC passou do alvo em 0,3 dB). Sem clipping, abaixo de −1,0.
- **L4. `bass-sub-drop-medium` em 75,45 s cai sobre a palavra "4" (75,09–75,81 s):** 16 janelas com voz, pior −16,6 dB. O kit marca "On top of speech: its low end masks it". Idem `impact-deep-soft` (118,7 s, −21,3 dB, kit: "the bass masks it") e `cinematic-metal-big` (0,2 s, kit: "the bass masks it", 11 janelas de voz, pior −12,9 dB).
- **L5. Documentação:** `licencas.md` arredonda tempos (9,6 e 0,6 s contra 9,55 e 0,55 s do registro); sem efeito prático. As linhas riscadas de motor e base seguem no arquivo; o vídeo não os leva.

## (a) Voz
Medido, não ouvido: pico da voz −3,4 dBFS (sem clipping); voz sintética Azure Caio, rms −20,8 dBFS; sem estouro nem corte (voz termina em 128,058 s, vídeo em 128,083 s). **Não consegui avaliar chiado, robotização ou voz "de desenho"**: isso é escuta.

## (b) Sincronia
- Legenda × voz: os 80 cues de `legendas.srt` começam a 0,00–0,05 s do início real da fala na maioria; as exceções vistas são "fica com o dinheiro" (32,44 s, voz 0,2 s depois), "BTG Pactual por" (97,92 s, +0,11 s), "R$ 450 milhões," (99,70 s, +0,13 s). Nenhum cue começa mais de 0,25 s antes da voz nem fica sem texto na fala. Último cue termina em 128,058 s, igual à voz.
- Efeitos × palavra do roteiro (tempos de `palavras.json` conferidos no áudio): martelo 106,8 s na palavra "condenou," (106,76 s): +0,04 s; barras 114,2 s em "50" (113,93 s): 0,27 s depois; contador 72,7 s em "2011," (72,41 s); raio-x 63,3 s em "2010," (63,19 s); sub drop 75,45 s dentro de "4"; moedas 80,2 s em "emprestou". `earshot timeline` (picos de som contra cortes de imagem): 84% dentro de 100 ms, mediana 39 ms; 20 cues: 90% dentro de 100 ms, mediana 21 ms. Um único corte de imagem sem som: 24,79 s (silêncio entre `socorro` e `banco`, 0,25 s de zero).
- Palavra-a-palavra de `palavras.json` tem desvio de até 0,5 s onde a palavra vem depois de pausa (a janela da palavra inclui a pausa); como a legenda é por bloco de frase, isso só desloca o corte do bloco, e não vi cue começando fora da fala.

## (e) Licenças dos sons
- 21 efeitos em `licencas.md` e 21 em `audio/registro-sons.json`: os dois batem item a item; o sha256 de cada arquivo em `audio/` confere com o registro e com o original do kit em `data/sfx/kit/sounds/`. Fonte: SFX Kit by Wyzowl, https://github.com/wyzowl/sfx-kit; `LICENSE` do kit é CC0 1.0 e `sounds.json` diz `license: CC0-1.0`, crédito não obrigatório.
- Ressalva de direito: o README do kit diz que os sons foram feitos por um modelo de IA da Anthropic, dirigido pela Wyzowl, e liberados em CC0. Dentro da lista fechada da ADR 007 (CC0), mas é som sintético: se o YouTube pedir divulgação de conteúdo sintético, isso já vale pela voz. Nenhum som sem origem; nenhum com direito incerto que eu encontre.
- **Cenário Quaternius: não trouxe nenhum som.** Nenhum arquivo de áudio em `arte/` (só .npz, .jpg, .png, .blend, .ttf, .txt) e a reconstrução (−81 dB de resíduo) prova que o vídeo só tem voz + os 21 efeitos. Não abri o .zip original do pacote (não está no worktree).

## (c)/(d) Resumo de volume e silêncios (earshot `measure`, ffmpeg)
Integrado −14,1 LUFS; curto prazo máx. −12,1; LRA 3,3 LU; pico −1,2 dBTP; 0 amostras estouradas; piso de ruído −55,6 dBFS. Silêncios: 35 quedas (earshot) com a maior de 0,85 s; nenhum > 1 s.

## O que não consegui ouvir ou medir
- Entonação, robotização, chiado, "voz de desenho", naturalidade e se cada efeito soa bem: não ouço.
- Inteligibilidade por transcrição automática (Whisper): tentei com o `whisper-small` em cache, a máquina estava com carga 10 em 12 núcleos e o comando estourou o tempo (9 min); não refiz. Não existe prova por transcrição.
- Se os efeitos casam com a imagem (ex.: SBT no prato, papelão, visto): não vi a imagem.
- `earshot critique`, `describe` e `realness` não foram rodados (carga da máquina e pedido focado em medida); `llm_critique` exige enviar áudio ao Google e não tenho consentimento.
- Pós-publicação (recompressão do YouTube/Instagram) não medido.

Custo aproximado desta revisão: ~45 min de relógio (parte dele esperando o timeout do Whisper e a análise do earshot, ~6,5 min); tokens não medidos aqui, estimo 150–200 mil.
