# Proposta: Short "solta o corpo, da testa aos pés" (3D + cenas do longo)

Rascunho para o dono decidir, de 2026-12-07. Nada aqui está aprovado nem renderizado.

**O que é:** um Short cortado do longo `sono-truque-militar-pt`, que junta três cenas já aprovadas (S15, S16 e S18,
com a voz do Caio que já existe) com o plano 3D do corpo de vidro no lugar do clipe do Muse. O boneco de massinha
abre e fecha, como nos Shorts cortados de um longo.

**Por que este corte:** a fala dessas cenas é exatamente a ordem que o plano 3D mostra, não pede fato novo (fichas
F06 e F07, já no gate 1) e não pede voz nova para o miolo.

## Estrutura

| # | Trecho | Fala | Voz | Imagem | Duração |
| :-- | :--- | :--- | :--- | :--- | :--- |
| 0 | Abertura | "Deitou, e o corpo continua ligado? Faz isso comigo." *(proposta, texto novo)* | nova | Boneco de massinha (`muse-04`) com balão | ~3,5 s |
| 1 | S15 | "Começa pela testa. Está franzida? Deixa soltar. As bochechas. A língua. Agora a mandíbula. Está apertada? Deixa ela amolecer." | existe | Plano 3D A: rosto | 11,1 s |
| 2 | S16 | "Agora os ombros. Estão encolhidos? Solta a tensão. Depois os braços, e as mãos. Deixa tudo soltar." | existe | Plano 3D B: tronco | 12,1 s |
| 3 | S18 | "Agora a perna direita, e a esquerda. Os dedos dos pés estão apontando pro teto? Deixa os pés caírem pros lados." | existe | Plano 3D C: corpo inteiro | 14,7 s |
| 4 | Fecho | "No canal tem o método inteiro, e o que a pesquisa diz dele. Vem ver." *(proposta, texto novo)* | nova | Boneco de massinha com balão | ~4,5 s |

Total: cerca de 46 s. As falas de 1 a 3 são as do `scenes.json` aprovado, sem mudança; as durações são dos WAVs.

**Rodapé com a ressalva**, do início ao fim do miolo: "Relaxamento: apoio pequeno, evidência de baixa qualidade
(AASM, 2021)", da ficha F13 (`source-04`).

## Os três planos 3D, pedidos por camadas

Os três são o mesmo corpo e a mesma frente de relaxamento (`cena_corpo.py`); muda o JSON. A cor continua de um plano
para o outro: o que soltou no plano A já começa azul no B.

### Plano A — rosto (S15, 11,1 s)

1. **Fala:** S15. Quem vê entende que o relaxamento começa no rosto e desce.
2. **Rótulos:** TESTA, ROSTO, MANDÍBULA. Bochechas e língua não existem no manequim; "ROSTO" cobre as duas.
3. **Objetos:** o corpo de vidro deitado, esqueleto fraco, travesseiro.
4. **Animação:** corpo todo âmbar no quadro 0. Faixa na testa em "Começa pela testa"; testa azul em "Deixa soltar";
   faixa desce pelo rosto em "As bochechas. A língua."; faixa na mandíbula em "Agora a mandíbula"; azul em "Deixa
   ela amolecer".
5. **Câmera:** de cima, enquadrando da cabeça ao peito. Aproxima devagar.
6. **Cenário:** vazio escuro com a cama.
7. **Material:** vidro; tenso em âmbar, solto em azul, a frente em branco.
8. **Saída:** 9:16, duração do WAV. Quadros de conferência antes.

### Plano B — tronco (S16, 12,1 s)

1. **Fala:** S16.
2. **Rótulos:** OMBROS, BRAÇOS, MÃOS.
4. **Animação:** começa com cabeça e pescoço azuis. Faixa nos ombros em "Agora os ombros"; azul em "Solta a
   tensão"; a faixa desce pelos dois braços em "Depois os braços" e chega às mãos em "e as mãos"; azul em "Deixa
   tudo soltar".
5. **Câmera:** recua do peito para enquadrar da cabeça ao quadril.

(Camadas 3, 6, 7 e 8 iguais às do plano A.)

### Plano C — corpo inteiro (S18, 14,7 s)

1. **Fala:** S18.
2. **Rótulos:** PERNA DIREITA, PERNA ESQUERDA, PÉS.
4. **Animação:** no primeiro meio segundo a frente passa por peito e barriga sem rótulo (ver a pendência 2). Faixa
   desce a perna direita em "Agora a perna direita", a esquerda em "e a esquerda"; os pés acendem em "Os dedos dos
   pés"; caem para os lados em "Deixa os pés caírem pros lados". Termina com o corpo inteiro azul, parado.
5. **Câmera:** recua até o corpo inteiro e para.

## Custo

| Item | Custo |
| :--- | :--- |
| Quadros de conferência (3 por plano, 9 no total) | segundos |
| Render dos três planos, 37,9 s a 24 fps (910 quadros a 6,9 s) | cerca de 1 h 45 de máquina |
| Voz nova da abertura e do fecho (Caio, Azure) | duas chamadas; provedor com cota, só com pedido do dono |
| Clipes do boneco | já existem (`muse-04`), aprovados no gate 3 do longo |

## Pendências para o dono decidir

1. **Ritmo da voz.** `docs/forma-do-short.md` pede de 2,6 a 3,3 palavras por segundo. As falas guiadas são lentas
   de propósito: S15 tem cerca de 2,2 e S16 cerca de 1,4. Ou o Short assume a exceção por ser "faça comigo" (com o
   motivo escrito), ou o miolo ganha um texto mais curto e voz nova, o que reabre roteiro e gate 2.
2. **Peito e barriga ficam de fora.** A S17 (respiração) tem 31,6 s e não cabe. No plano C a frente passa por essa
   região sem fala. A alternativa é um segundo Short só da respiração, com o exemplo `respiracao`.
3. **Quadro inicial escuro.** A regra pede o assunto iluminado no quadro 0. O corpo âmbar é claro, mas o fundo é
   escuro; a abertura com o boneco resolve o primeiro quadro.
4. **Textos da abertura e do fecho** são proposta minha; a frase do fecho varia a cada Short.
5. **Muse no Short.** Os termos do Muse seguem como estão em `data/benchmarks/termos-muse.md`; se preferir não
   usar, abertura e fecho podem ser o próprio corpo de vidro com o balão.
6. **Legenda e rótulos na área segura**: os rótulos do teste estão pequenos e no topo; mudam de lugar nos quadros
   de conferência.

## Quadros de conferência (feitos em 2026-12-07, depois do "ok" do dono)

- Tempo de cada palavra tirado dos três WAVs com o Whisper local: `palavras-s15-s16-s18.json`.
- Planos: `short-plano-a.json` (268 quadros), `short-plano-b.json` (290) e `short-plano-c.json` (352), lidos por
  `cena_corpo.py`, que passou a aceitar chaves de frente, rótulos presos à câmera e chaves de câmera.
- Nove quadros em `conferencia-short-v2/` (folha: `conferencia-short-v2/folha-conferencia.png`). A primeira rodada
  (`conferencia-short/`) fica como registro dos erros corrigidos: a faixa da mandíbula caía nos ombros, a da perna
  direita vazava para a esquerda e o rótulo ficava sobre a cabeça. O conserto foi dar folga entre as zonas no
  material e baixar o corpo no quadro.
- Vídeo ainda não renderizado: os três planos somam 910 quadros, cerca de 1 h 45 de máquina.

## Voz: o dono não gostou (2026-12-07)

Depois de ver `short-plano-a.mp4`, o dono disse que não gostou da voz do Caio nesse trecho e apontou dois motivos:
**lenta demais** e **pronúncia**. O render dos planos B e C foi parado (A: 268 quadros prontos; B: 97 de 290; C: 0),
porque os tempos deles vêm de uma voz que vai ser trocada.

Por que está lenta: as cenas S15 a S18 foram gravadas para o longo com a entrega `calm` (fator 0,90 sobre a
velocidade), frases curtas com ponto final, `<short pause>` e o estilo `acolhedor`. Juntas, as três cenas têm 63
palavras em 38 s, cerca de 1,7 palavra por segundo; a regra do Short pede de 2,6 a 3,3.

Proposta de texto novo para o miolo, **a aprovar** (só o que já está no roteiro, fichas F06, F07 e F09; sem
`<short pause>`, sem marca de emoção, entrega neutra). Com a folga, peito e barriga voltam a caber:

1. "Começa pela testa. Está franzida? Deixa soltar. As bochechas, a língua, e a mandíbula: deixa ela amolecer."
2. "Agora os ombros. Estão encolhidos? Solta. Depois os braços, e as mãos."
3. "O peito. A barriga sobe e desce com o ar: inspira longo, e solta mais longo ainda."
4. "Agora a perna direita, e a esquerda. E deixa os pés caírem pros lados."

São 59 palavras no miolo e 82 com a abertura e o fecho: perto de 30 s a 2,8 palavras por segundo.

Pronúncia: o reconhecedor ouviu "francida" (franzida) e "botechas" (bochechas) na S15. Falta o dono dizer quais
palavras soaram erradas; depois da tomada nova roda a conferência (`vp short conferir`) e a folha de escuta.

Consequência para o 3D: os três planos viram quatro (entra o do peito e da barriga, com a respiração), com os
tempos tirados da voz nova. O plano A já renderizado serve de amostra do visual, não entra no Short.

## Voz nova do miolo (2026-12-07, com o "pode gravar" do dono)

- Folha de pronúncia (`pronuncia/folha-pronuncia.wav`, uma chamada): o dono ouviu e disse que as grafias com e sem
  acento soaram iguais. Decisão: sem glossário.
- Quatro falas gravadas com o Caio, entrega neutra, sem pausa marcada nem marca de emoção: `short/voz/f1..f4.wav`
  (texto em `short/voz/falas.json`). Cinco chamadas na camada gratuita; uma caiu por leitura incompleta e foi repetida.
- **A entrega neutra não resolveu a lentidão:** 34,1 s para 60 palavras, 1,76 palavra por segundo. A voz faz pausas
  de 0,6 a 1,3 s depois de cada ponto e interrogação.
- Ajuste sem nova chamada, em `short/voz/ritmo/`: pausas cortadas para 0,22 s e velocidade +12% sem mudar o tom
  (`silenceremove` + `atempo` do ffmpeg). Resultado: 25,7 s, 2,33 palavras por segundo (f1 1,85; f2 2,24; f3 3,11;
  f4 2,46). Ainda abaixo de 2,6 no conjunto; a f1 é a mais lenta.
- Folhas de escuta: `short/voz/escuta-original.wav` e `short/voz/escuta-ritmo.wav`.
- Conferência com o Whisper local (`short/voz/palavras-ritmo.json`): ouviu "bocheteas" em "bochechas", como já tinha
  ouvido "botechas" na gravação do longo; "deixa" virou "deixe-me" duas vezes. Pode ser erro do reconhecedor, mas a
  repetição em "bochechas" pede a escuta do dono nessa palavra.

## Miolo renderizado com a voz nova (2026-12-08)

O dono ouviu `short/voz/escuta-ritmo.wav` e mandou manter. Quatro planos (`short/plano-f1..f4.json`), 617 quadros,
com os tempos de `short/voz/palavras-ritmo.json`; doze quadros de conferência em `short/conferencia/`.

- Render por `short/render.sh`: 1 h 14 no total (f1 33 min, f2 19 min, f3 14 min, f4 8 min), com 6 amostras em vez
  de 12 (o quadro fechado caiu de ~38 s para ~11 s, com granulado leve; menos camadas de transparência não mudou nada).
- Saída: `short/miolo-v1.mp4` (25,7 s, 1080×1920, voz a −16,2 LUFS, pico −1,2 dBFS) e `short/folha-miolo-v1.png`.
- Ainda **não é o Short**: faltam abertura e fecho (textos a aprovar, voz nova), legenda em blocos, rodapé com a
  ressalva, trilha, nivelamento final e o episódio com os gates.

## Próximo passo, se aprovado

Montar os três JSONs com os tempos das palavras tirados dos WAVs, renderizar os 9 quadros de conferência e mostrar
antes de qualquer vídeo. Como episódio, isso vira `data/episodes/sono-truque-militar-short-1/`, com gates próprios.

## Short montado (2026-12-08)

Pedido do dono: "faça algo assim, utilize o muse para isso e monte o vídeo".

- **Arquivo:** `short/montagem/short-v2.mp4` (1080×1920, 24 fps, 34,95 s, −14,1 LUFS, pico −2,0 dBFS). Montador:
  `short/montagem/montar.py`; `short-v1.mp4` e `short-v1b.mp4` são passos anteriores (volume e corte do fim).
- **Abertura (4,1 s):** `muse-02` (boneco de olhos abertos, balões de pensamento), recorte vertical de 405×720.
  Fala: "Deitou, e o corpo continua ligado? Faz isso comigo."
- **Miolo (25,7 s):** `miolo-v1.mp4`, sem mudança.
- **Fecho (5,0 s):** `muse-03` (boneco dormindo). Fala: "No canal tem o método inteiro, e o que a pesquisa diz
  dele. Vem ver."
- **Voz das pontas:** duas chamadas ao Azure (Caio, camada grátis), com o mesmo ajuste de ritmo do miolo
  (`short/voz/gravar_pontas.py`).
- **Legenda:** blocos de até 3 palavras, texto do roteiro, tempos do Whisper local (`montagem/tempos.json`).
- **Rodapé no miolo:** "Relaxamento para insônia: benefício modesto, evidência de baixa qualidade (AASM, 2021)" (F13).
- **Trilha:** `ytal-spirit-of-fire`, baixa. Licença da Biblioteca de Áudio do YouTube: só vale no YouTube.
- Clipes do Muse novos não foram gerados: a cota semanal só volta em 10/12; os dois usados já tinham o gate 3 do longo.

Em aberto: ritmo de 2,3 palavras por segundo (abaixo de 2,6, com o ritmo aceito pelo dono); recorte do boneco
ampliado 2,7 vezes (fica macio); rodapé pequeno; sem episódio, gates, descrição nem agendamento.

## Versão com animação na montagem (2026-12-08)

Pedido do dono: "coloque animação, com calma". Leitura do agente: movimento suave na montagem, sem novo render 3D.
`short/montagem/short-v3.mp4` (34,95 s, `montar_v3.py`): fusão de 0,5 s entre o boneco e o corpo de vidro nas duas
emendas, aproximação lenta de 6% no boneco, cada bloco de legenda entra com fusão curta subindo 14 px, rodapé com
fusão. A `short-v2.mp4` fica como a versão de corte seco.
