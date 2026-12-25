# Revisão independente do áudio: 123 Milhas ep. 3 (152 s, 9:16)

Arquivo revisado: `entrega/video-final.mp4` (idêntico byte a byte a `final.mp4`). Nada foi editado, publicado ou agendado.
Método: earshot `measure`, `timeline`, `describe` e `realness`; ffmpeg (`ebur128`, `silencedetect`); correlação cruzada entre a voz do projeto e a faixa do MP4; transcrição Whisper small (CPU) da faixa do MP4.
Limite principal: eu não ouço. Tudo abaixo é medida ou inferência de modelo. A escuta humana continua necessária.

## GRAVE (impede publicar)
**Nenhum achado grave.** Nada mostrou voz ininteligível, clipping audível, silêncio morto ou som com direito incerto.

## MÉDIO
1. **Pico acima de 0 dBTP no MP4 (1:43,06).** O earshot mede true peak +0,2 dBTP e 1 amostra clipada, com o pico em 103,06 s, onde se somam alarme, carimbo e queda-sub com a voz. O `ENTREGA.md` diz "pico −1,4 dBFS". Isso vale para o WAV (`mix.wav` −1,5), não para o AAC. O AAC estourou o teto de −1,5. Prova: `measure` do MP4, `peak_dbfs 0.0`, `true_peak_dbtp 0.2`. Conserto: teto de −2 dBTP antes de codificar.
2. **Efeitos mais altos que a voz em 1:42,3–1:43,6.** Alarme, carimbo e queda-sub ficam de 8 a 12 dB acima da voz (janelas de 0,25 s: voz −19,7 e −22,7 dB, resto −12,1 e −10,6 dB), em cima de "…não fechou **mais**". Antes disso ainda há 3 s de alarme. A correlação entre voz e MP4 cai a 0,72 nesse bloco (0,92 nos demais). A transcrição ainda captou "mais", então é inteligível, mas só por pouco. Baixar os efeitos de 6 a 8 dB ou tirar a queda-sub de cima da última palavra.
3. **"Rewind" em 0:15,75–0:16,25 mais alto que a voz.** Fica de 4,5 a 6,7 dB acima da voz no começo do bloco 2 ("No começo, a ideia da…"). Momentâneo de −8,6 LUFS em 16,3 s contra −14 de média, um salto de uns 5 LU. O `describe` classifica o som como "downlifter" e também com "retro video game / 8-bit" (z 2,8). Soa de videogame, não de rebobinar.
4. **Efeitos no nível da voz no bloco 1.** Em 0:01,0 e 0:03,25–0:03,5 (papel rasgando e portão de metal) o resto fica 0,2 a 2,5 dB acima da voz. A fala "700 mil" continua clara: transcrevi só 0–6 s do MP4 e saiu "setecentas mil". Na transcrição longa o Whisper trocou por "600 mil", e atribuo isso a erro do modelo.
5. **Trilha é só um zumbido constante.** A "base" são senos de 110/165/220 Hz ligados nos 152 s (`mixar.py`). O piso de ruído medido é −25,6 dBFS, 6 dB abaixo do RMS da voz (~−18,5), e `tonal_peak_ratio` é 62 dB. Pelos números fica por baixo da voz, mas não é música: é um drone fixo. A pedido do dono "trilha e efeitos só com licença", a licença está certa (Original). Se o dono espera trilha musical, falta uma. O `timeline` rotulou 0:15–0:40 como "funk music, vocal chop", mas é palpite do CLAP (AST music 0,16 e 0,11; speech 0,70). Não vi música de terceiros e não conto isso como achado de licença.
6. **Aceleração de voz audível; alguns termos frágeis.** O atempo por bloco vai de 1,08× a 1,24× (bloco 5, o maior), e o ritmo fica em 145–166 palavras/min, com a linha "farinha" em ~214 (0:49,8–0:54,8). Medidas: centroide espectral e energia acima de 4 kHz, voz crua contra colocada, mudam menos de 5% em todos os 22 trechos. Nível por trecho varia no máximo ±1,5 dB. Portanto não há chiado nem artefato mensurável. Não consigo medir a fase de atempo, nem entonação ou "voz de desenho". Na transcrição, o Whisper errou "Senacon" ("A cena condiz se que", 1:55), "inviável" ("enviável", 1:25) e "má-fé" (2:11), nos blocos 3 e 4 (1,14× e 1,18×). Pode ser limite do modelo pequeno, mas são os trechos para ouvir com atenção.
7. **Rastreabilidade: o vídeo não vem dos arquivos atuais.** `voz/montada.wav`, `timeline.json`, `legendas.json` e `legendas.srt` foram regravados às 23:16. `video-final.mp4` e `mix.wav` são de 20:44 e 20:33. Os tempos coincidem (lag 0 ms nos 22 trechos), mas o nível da voz no MP4 é cerca de 3,5 dB maior que o de `montada.wav` atual. Rodar `mixar.py` agora geraria um equilíbrio voz/efeito diferente do que foi entregue.

## LEVE
1. **Sincronia voz × legenda: boa.** Comparei 77 cues com a transcrição do MP4. A grande maioria entra e sai a menos de 0,15 s. Os desvios maiores (1:05,0 e 2:10,1, de 0,9 a 1,1 s) são ruído de timestamp do Whisper, sem impacto visível. As legendas usam algarismos ("123 Milhas", "R$ 2,3 bilhões"), a voz diz por extenso, o que é intencional.
2. **Silêncios:** nenhum acima de 1 s. `silencedetect` a −45 dB e 0,5 s não achou nada no MP4. Na voz pura, a pausa mais longa é de 0,67 s (2:11,9–2:12,6, dentro de "má-fé e culpa"), seguida de 0,45 s (1:31,5) e 0,42 s (0:25,1). Entre falas a folga é de só 0,13 s, e 0,24 s entre blocos: ritmo apertado, sem pausa morta.
3. **Fim seco.** A voz termina em 151,84 s e o vídeo em 152,00 s, com um "helicóptero" (ruído marrom a 8 Hz, de 147 s) a cerca de 4 dB abaixo da voz em 149–151,5 s. "Faraó dos Bitcoins" foi transcrito corretamente, mas o final corta sem respiro.
4. **Dois cortes sem batida de som:** earshot aponta 0:15,00 e 1:43,33 (som forte +124 ms e +163 ms depois). Em `mixar.py` o rewind está em 15,9 s e o carimbo em 102,6 s, 0,9 s e 0,7 s longe desses cortes. Não consegui confirmar se o quadro que eles deveriam marcar está em outro tempo. Os outros 22 cortes têm batida em até 100 ms (mediana 33 ms).
5. **Previa-bloco1-15s.mp4** tem áudio igual aos 15 s iniciais do final (correlação 0,9999, mesmo nível).

## Licenças (conferido contra `licencas.md`)
- Voz: Azure pt-BR-Caio, sintética, declarada na descrição. Base, helicóptero: gerados no ffmpeg, Original. Nada de terceiros.
- Os 10 WAVs de efeito (`01`, `02`, `03`, `16`, `29-clique`, `29-moeda`, `72`, `102-*`) dizem vir do banco do earshot (MIT; 15 entradas "fit" são derivadas de gravações CC0 do Freesound, sem amostras embutidas: `docs/CREDITS_FIT.md`). Isso é coerente com a licença Generated. Não achei som com cara de sample de direito incerto: o `realness` dá 5 dos 10 como sintetizados ou incertos e só `02-papel-rasgando` (p_real 0,88) como "real", provavelmente fit de CC0, não prova de sample.
- **Pendência de registro:** `licencas.md` não lista o id do banco, a semente nem o comando de cada efeito (não há `kit.json` nem `sfx_render` salvo no projeto). A afirmação "gerado" não é reproduzível a partir dos arquivos. Registrar qual receita gerou `02-papel-rasgando` e `29-moeda` fecha a dúvida.

## O que não consegui ouvir ou medir
- Entonação, naturalidade e "voz de desenho" da voz acelerada, e artefatos de fase do atempo: não ouço.
- Se cada efeito soa bom (rewind, turbina, portão, alarme, carimbo): só medi nível, espectro e rótulos de modelo.
- Cortes de imagem só pelo detector de diferença de quadro do earshot; não olhei os quadros.
- Transcrição longa com Whisper small, sujeita a erros em nomes próprios. Só 0–6 s foram refeitos para checar "700 mil".
- Não abri os autos nem fontes: fora do escopo de áudio.
