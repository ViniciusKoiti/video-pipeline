# Storyboard (rascunho, não validado): loja-roupa-loop-pt

Terceiro Short 3D no formato de 28 s com loop (depois do `rodizio-loop-pt` e do `academia-loop-pt`). Roteiro, HUD e
telas vieram prontos de uma ferramenta, colados pelo dono em 2026-12-16. As falas abaixo são as do dono, só divididas
em oito para a voz e os cortes. Lastro em `fontes.md`.

**Lição:** a loja monta o ambiente (música, arara quase vazia, fila com acessório barato) para você decidir no impulso,
sem fazer conta.
**Título provisório:** MÚSICA ALTA NA LOJA É DE PROPÓSITO (alternativas no `post.md`).
**Duração alvo:** o roteiro colado diz 28 s, mas tem 100 palavras. No ritmo do `academia-loop-pt` (3,0 palavras/s),
devem dar **~33 s**. A duração real da voz manda.
**Loop:** igual aos dois anteriores. A última fala ("…e saiu com sacola cheia. É por isso") corta seco para o quadro 0,
que começa em "que lojas de roupa deixam a música estourando". Na volta, a frase fecha: "É por isso que lojas de roupa
deixam a música estourando de propósito."

## Elementos fixos

- **HUD sem número:** uma barra **DESEJO / IMPULSO** no alto, centrada, dentro da área segura (topo 288 px): verde →
  amarelo/laranja → vermelho; no fim, cheia e brilhando com estrelinhas. No quadro 0 ela já está cheia, como no fim,
  para o loop.
- Cenário: loja de roupa low-poly vista do alto, quase isométrica, com câmera longe e fov 34, como a academia. Ela tem
  3 araras, um balcão de vitrine com camisetas dobradas, 2 caixas de som de parede, um provador, o caixa com uma fila
  de bonecos separada por fita, um expositor lateral de meias e bonés ao lado do caixa e a porta para a calçada. Atrás
  da parede do fundo fica o **estoque**, que a câmera mostra em corte transversal.
- Dois estados de luz: **loja cheia** (quente, música pulsando, ondas saindo das caixas de som) e **loja vazia e
  quieta** (luz fria, caixas paradas, sem ondas).
- Bonecos do Kenney Mini Characters 2.0 (CC0), os mesmos dos dois anteriores. Roupas, araras, caixas de som, calculadora,
  sacolas, placas e etiquetas são feitas em cena (Original). Balões, notas musicais e ondas sonoras são desenhados em
  2D, não como emoji de fonte.
- Legenda em blocos de até 3 palavras, com a palavra falada em amarelo, acima de y=1420 (forma, itens 5 e 6).
- Sem rodapé e sem fonte citada, **se o dono decidir como no `academia-loop-pt`** (ver "Cuidados").
- Câmera troca de enquadramento a cada 2 a 3 s; nenhum plano fica parado por mais de 3 s.

## Tabela

Tempos estimados a ~3,0 palavras/s; a montagem segue o `tempos-final.json`.

| # | tempo | fala | tela | DESEJO / IMPULSO | som |
|---|---|---|---|---|---|
| f1 | 0,0–3,3 | que lojas de roupa deixam a música estourando de propósito. | quadro 0: a loja cheia, vista do alto, com as duas caixas de som pulsando forte (anéis de onda saindo delas) e gente nas araras; a câmera desce até uma caixa de som no "estourando" | cheia, brilhando (casa com o fim do loop) | grave pulsando, whoosh curto |
| f2 | 3,4–8,1 | Se o lugar estivesse vazio e silencioso, você olhava o preço e ia embora. | corte para a loja vazia e quieta (luz fria, caixas paradas). "Você" entra, pega uma camiseta, a etiqueta cresce no "preço"; sobe o balão "CARO DEMAIS"; ele larga a peça e sai de mãos vazias no "embora" | despenca até quase zero | silêncio de loja, passos, porta |
| f3 | 8,2–11,2 | Por isso elas combinam prova social e escassez artificial. | volta a loja cheia; placa "PROVA SOCIAL" cai pendurada no "prova social", placa "ESCASSEZ ARTIFICIAL" no "escassez" | começa a subir | dois toques de placa |
| f4 | 11,3–16,9 | Poucas peças na arara e gente esperando passam a sensação de que todo mundo quer aquela roupa. | corte transversal: a parede do fundo some e mostra o estoque lotado de caixas e pilhas de roupa; uma funcionária tira só 3 peças e pendura na arara ("poucas peças"); no "gente esperando", 6 bonecos se juntam em volta, com olhos brilhando (estrelinhas 2D) | metade, amarelo/laranja | cabides, burburinho |
| f5 | 17,0–21,0 | Já a música alta e acelerada tende a tirar seu foco da conta. | close em "você" segurando uma roupa em cada mão; notas musicais vibram em volta da cabeça; uma calculadora flutuante soma as duas etiquetas, gira tonta no "foco" e some com um pop no "conta" | sobe para o laranja | notas, pop |
| f6 | 21,1–24,1 | Você para de comparar preço e decide no impulso. | plano médio: as duas etiquetas viram "?"; no "impulso", ele joga mais uma peça no braço sem olhar | vermelho, pisca | swoosh de pano, ding |
| f7 | 24,2–29,5 | E na fila lenta do caixa, o golpe final: acessórios baratos bem ao alcance da mão. | fila parada no caixa; placa "COMPRA POR IMPULSO" sobre o expositor lateral; no "alcance da mão", ele pega um par de meias e um boné sem sair da fila | vermelho, quase cheia | fila (murmúrio), dois cliques de pegar |
| f8 | 29,6–33,9 | Você entrou só pra olhar, e saiu com sacola cheia. É por isso | ele sai pela porta carregando três sacolas grandes; no "cheia", a barra bate no topo e brilha com estrelinhas; no "É por isso", corte seco para o quadro 0 | 100%, brilha | acorde de vitória curto, corta seco |

Palavras: 100 (f1 10, f2 14, f3 9, f4 17, f5 12, f6 9, f7 16, f8 13).

## Ajustes sobre a direção recebida

| O que veio colado | O que entrou | Por quê |
|---|---|---|
| Quatro blocos de 5 a 9 s | Oito falas | cortes a cada 2 a 3 s (forma, item 3) e uma fala por ação da cena |
| Abertura "Lojas de roupa deixam…" e fim "É por isso que..." | Abertura "que lojas de roupa deixam…" e fim "É por isso" | mesma emenda escolhida pelo dono no rodízio e repetida na academia: a frase só fecha na volta do loop |
| "olhar... e saiu" | "olhar, e saiu" | o Caio para demais em reticências; a vírgula dá a respiração (receita da academia) |
| 28 s | ~33 s estimados | o texto tem 100 palavras; não cortei nada do dono (ver pergunta abaixo, se quiser os 28 s) |
| HUD "DESEJO / IMPULSO" | igual, sem número | como na academia |

## Exceções a `docs/forma-do-short.md` (a confirmar pelo dono)

| Regra | O que este Short faz | Motivo |
|---|---|---|
| Afirmação sem fonte vira hipótese | "de propósito" e "reduz seu foco para fazer conta" são ditas como fato | roteiro do dono, se ele decidir como na academia |
| Item 7: ressalva no rodapé | sem rodapé e sem fonte na descrição | idem; quadro limpo, como nos dois anteriores |
| Item 8 e ADR 028: pergunta falada no fim | sem pedido falado; a pergunta vai ao comentário fixado | o fim corta para o começo (loop) |

## Cuidados com o que se afirma (detalhe em `fontes.md`)

- **"Reduz seu foco para fazer conta… decide no impulso":** nenhum estudo achado mede isso. O que existe se
  contradiz. Num estudo de campo de 2017, música rápida aumentou a cesta **só com a loja cheia**; com a loja vazia,
  quase não mudou nada. Em 1966, música alta encurtou a visita ao supermercado sem mudar a venda. Em 1982, a música
  **lenta** vendeu mais. Uma revisão de 2024 diz que tempo e volume altos excitam e baixam o controle do impulso, mas é
  argumento, sem dado novo.
  Nenhum foi lido por inteiro (só resumos da busca).
- **"De propósito":** fala da intenção das lojas; não há fonte.
- **Estoque lotado atrás da parede e "escassez artificial":** a cena dramatiza uma suposição que nenhuma fonte
  sustenta, e quem assiste pode tomá-la como fato sobre as lojas em geral.
- **Acessório barato perto do caixa:** prática conhecida de varejo, mas nenhuma fonte foi lida; "fila lenta" não diz
  que a demora é proposital.
- Sem marca, sem nome de loja, sem logo nas roupas e sacolas.

## Voz e ritmo (mesma receita do `academia-loop-pt`)

- Caio (Azure) com `<empolgacao>` na fala inteira, sem `firme`; `velocidade` 1,20, `pausa_ms` 120, 150 ms entre falas,
  60 ms depois da última (sem cauda: o vídeo acaba na palavra e volta ao quadro 0).
- Sem termo estrangeiro nem sigla: nada para o glossário.

## Som

Efeitos do SFX Kit (CC0). Trilha: a "Champion" (Telecasted, Biblioteca de Áudio do YouTube), a mesma dos dois loops
anteriores, ~12 dB abaixo da voz, só no YouTube; o corte para o Reel sai sem ela. Aqui a "música estourando" é parte
da cena: o grave pulsando das caixas de som entra como efeito na loja cheia e some na loja vazia.

## Teste no Muse (2026-12-16)

O dono escolheu a f5 suavizada ("tende a tirar seu foco da conta") e pediu o vídeo no Muse, no lugar da cena do
three.js, "para analisarmos a qualidade".

- **Voz:** Caio (Azure), uma tomada só. Depois do `vp short ritmo`, ficaram 33,86 s, e o vídeo corta 80 ms depois do
  "isso" (33,26 s). O Whisper ouviu "Acessore os" na f7 e "passa uma sensação" na f4: conferir na escuta.
- **Muse:** um pedido (`muse/p1-video.txt`), com 4 takes de 10 s, sem fala, música nem texto. Saiu em ~4 min o
  `muse/muse-v1.mp4` (720x1280, 40 s; registro em `muse/muse-v1.json`).
- **Montagem** (`short-v1/montar.py`, ffmpeg): 11 planos presos às palavras, três deles em velocidade de 0,86 a 0,96;
  barra DESEJO / IMPULSO e placas quadro a quadro; legenda em blocos em y=1270; "Champion" a −17,5 dB. O áudio do Muse
  não entra e não há efeitos sonoros.
- **Prévias:** v1 (nuca desfocada em 9,3 s, placa sobre o queixo e trilha baixa demais), v2 (barra vermelha antes de
  cair, placa cortada, pico −1,4 dBTP) e **v3**, a atual: `short-v1/saida/preview-v3.mp4`, 1080x1920, 30 fps, 33,27 s,
  −14,1 LUFS, pico −1,8 dBTP.

- **Som (v4, pedido do dono: "ok pode fazer isso"):** 47 efeitos do SFX Kit presos às palavras (`EFEITOS` no
  `montar.py`, no ponto de sync de cada som). Um grave pulsa no "estourando" e na "música alta". A trilha some na loja
  vazia (de 3,49 a 7,83 s) e volta na loja cheia. Há um "womp" no "CARO DEMAIS", um impacto e um pop em cada placa, um
  tique de relógio na "fila lenta", um tambor no "golpe final", a caixa registradora na "mão" e um brilho quando a
  barra enche. A imagem é a da v3 (`montar.py audio 3 4`).
  - `short-v1/saida/preview-v4.mp4` (YouTube, com a "Champion"): 33,27 s, −14,1 LUFS, pico −1,8 dBTP.
  - `short-v1/saida/preview-v4-reel.mp4` (Reel, sem música): −14,1 LUFS, pico −1,9 dBTP.
  - earshot (`timeline`): 92% dos cortes com som a menos de 100 ms, sem clipping, o fundo abaixo de −60 dB na loja
    vazia.

## Pendências

- Dono: assistir e ouvir a v4 (e "acessórios" na f7), aprovar título e post (`post.md`) e pedir o agendamento.
