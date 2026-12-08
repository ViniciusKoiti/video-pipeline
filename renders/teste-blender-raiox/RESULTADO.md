# Teste de raio-x no Blender local — 2026-12-07

Plano de 5 s em 9:16 (1080×1920, 24 fps) no estilo "raio-x vivo", para saber se o Blender serve aos vídeos de sono
(`@sonocomfonte`). Pedido do dono depois de um tutorial de "Claude + Blender" visto no X. O dono ainda não avaliou o
vídeo; as leituras abaixo são minhas.

## O que foi feito

- **Motor:** Blender 4.5.17 LTS em `~/.local/opt/blender-4.5.17-linux-x64/` (pacote oficial, sha256 conferido), sem
  interface e sem MCP: `blender -b --python cena_raiox.py -- [--quadro N] [--escala PCT] [--amostras N]`. A máquina não
  tem GPU, então o render é Cycles em CPU (10 threads).
- **Cena (`cena_raiox.py`):** corpo de vidro deitado (modificador Skin sobre um esqueleto de 18 pontos), ossos de
  primitivas, cérebro e coração que pulsam, seis pontos de luz que descem do cérebro ao coração, relógio "03:00", dois
  rótulos com linha branca e câmera que aproxima do corpo inteiro até o peito.
- **Direitos:** tudo é geometria gerada pelo script (`Original`); nenhum modelo, textura ou fonte de terceiros além da
  Inter do sistema. O zip do tutorial não foi baixado nem usado.
- **Saídas:** `raiox-v1.mp4` (fora do Git, `*.mp4` é ignorado), `folha-v1.png` (cinco momentos), `quadros/` (PNG),
  `testes*/` (quadros soltos das rodadas de ajuste).

## Medições

Sonda de CPU antes do render: 0,046 s (válida).

| Configuração | Tempo |
| :--- | :--- |
| Emissão e transparência, 12 amostras, sem redução de ruído, 1080×1920 (a final) | 11,2 s por quadro; 120 quadros em 22 min 22 s |
| Com luz de área, 48 amostras e redução de ruído, 540×960 | 42 a 51 s por quadro (inclui abrir o Blender) |
| three.js do `short-3d`, outra cena (medição de 2026-11-26) | 1,05 a 2,4 s por quadro |

O que derrubou o tempo de 45 s para 11 s foi tirar a única luz da cena: sem luz não há ruído, e 12 amostras bastam
para o serrilhado. O preço é o visual ficar só de brilho de borda e emissão.

## Leitura

- **Neste visual o Blender não mostrou ganho sobre o three.js.** Brilho de borda, emissão e bloom o three.js também
  faz, de 5 a 10 vezes mais rápido. Não fiz o lado a lado com a mesma cena; a comparação usa a medição antiga.
- **O limite foi o modelo, não o motor.** Costelas são anéis, o coração é um disco, o cérebro é uma bola com textura.
  Lê como esquema, não como o raio-x dos canais de referência. Um modelo anatômico de licença aberta (CC0 ou CC-BY)
  mudaria mais o resultado do que trocar de motor.
- **Onde o Blender ganha de fato é em luz e material** (sombra suave, luz que rebate, pele, tecido), e é justamente
  o que esta CPU não aguenta em animação: a estimativa para resolução cheia com luz é de cerca de 3 min por quadro
  (4× os pixels da medição em meia resolução; não medido).

## Como usar nos vídeos de sono

Ordem pedida pelo dono: cenário, material, tempo. A ideia central é separar o que é caro e parado do que é barato e
se mexe: o Blender faz o cenário iluminado **uma vez, como quadro parado**, e a animação vai por cima em emissão
(11 s por quadro no Blender, ou mais rápido no three.js).

### 1. Cenário: um quarto só, feito uma vez

Quase toda cena de vídeo de sono acontece no mesmo lugar. Hoje cada clipe do Muse recria o quarto, e ele muda (no
teste de 05/12 o relógio trocou de cor entre clipes).

- Construir um quarto fixo: cama, travesseiro, criado-mudo, relógio, celular, abajur, janela.
- Renderizar com luz de verdade só as **variações de luz**, cada uma como um quadro parado: luar pela janela, abajur
  aceso, tela do celular iluminando o rosto, amanhecer. São poucos quadros, cada um na casa de minutos (estimativa),
  e valem para todos os vídeos.
- Movimento de câmera sobre o quadro parado sai do zoom em 2D (render maior que a tela) ou de 2 a 3 camadas com
  paralaxe; não precisa renderizar cada quadro.
- A hora do relógio e os rótulos entram como camada de emissão, então mudam sem refazer o cenário.

### 2. Material: três famílias

| Família | Para quê | Custo |
| :--- | :--- | :--- |
| Vidro de raio-x (medido aqui) | O que acontece dentro do corpo: zonas que acendem, órgão que pulsa, sinal que percorre | Barato: 11 s por quadro |
| Massinha ou fosco, com luz | O boneco e o quarto, para casar com a identidade atual do canal | Caro: só em quadro parado ou laço curto |
| Emissão pura | Rótulo, relógio, linha de gráfico, fonte no rodapé | Desprezível |

O corpo de vidro encaixa direto em temas do banco de ideias do sono:

- **Truque militar (S03):** as zonas do corpo acendem e apagam na ordem do relaxamento (rosto, ombros, braços,
  pernas). É o mesmo corpo deste teste com uma lista de zonas e tempos.
- **Acordar às 3h (S02) e madrugada (S01):** cérebro e coração em destaque, com o relógio na cena.
- **Respiração:** o peito que sobe e desce com um contador.

O que o Blender **não** substitui: a atuação do boneco de massinha do Muse (gesto, expressão). O manequim daqui não
atua. A divisão que faz sentido é o boneco para as cenas de situação e o corpo de vidro para as de explicação.

### 3. Tempo

Medido: 11,2 s por quadro. Um plano de 5 s a 24 fps custa 22 min; um de 10 s, 45 min.

| Atalho | Efeito estimado (não medido) |
| :--- | :--- |
| Renderizar em 720×1280 e ampliar no ffmpeg | cerca de metade do tempo; o brilho difuso tolera |
| Animar a 12 fps e dobrar os quadros | metade do tempo; serve a pulso e rótulo, não a câmera em movimento |
| Câmera parada com `use_persistent_data` | menos, pois a cena não é remontada a cada quadro |
| Mesmo plano no three.js | 5 a 10 vezes menos, pela medição de 26/11 |

Orçamento para um longo de ~9 min: 4 a 6 planos de raio-x de 5 s (20 a 30 s de 3D) dão de 1 h 30 a 2 h 15 de render
na configuração medida, um de cada vez, com a máquina livre. O render do longo no Remotion hoje leva de 53 a 63 min,
então o 3D mais que dobra o tempo de máquina por episódio, a menos que entrem os atalhos.

O ganho de tempo de verdade é no trabalho, não no render: o corpo e o quarto ficam prontos, e cada plano novo é uma
lista de parâmetros (zonas, rótulos, câmera, duração), no mesmo espírito do `cena.json` por camadas do `short-3d`.
Mudar um rótulo ou a ordem das zonas refaz só aquele plano, com resultado igual a cada vez, o que o Muse não garante.

### Onde entra no vídeo

- **Abertura (até 0:30):** um plano de raio-x como imagem da promessa.
- **Bloco de explicação (1:00 a 3:30):** é onde a retenção dos longos mais cai (leitura do vidIQ de 02/12); o corpo de
  vidro ilustra a fala em vez de banco de imagem.
- **Retomada (2:00 a 3:00)** e **primeiro quadro dos Shorts.**

### Regras que continuam valendo

- Rótulo que afirma algo sobre o corpo precisa de ficha (`claims` com `source_ids`). Os deste teste só nomeiam.
- O raio-x é ilustração (`visual_need` correto), nunca exame; o ativo entra como `Original` com `generation`.
- Modelo anatômico de terceiros só com licença da lista da ADR 007 registrada antes do render.
- Render só com pedido do dono, com a sonda de CPU antes.

## Plano do truque militar (corpo parametrizado) — mesmo dia

O dono achou o caminho adequado e pediu o plano. O corpo virou uma cena lida de um JSON:

- `cena_corpo.py` + `plano-truque-militar.json`: lista de zonas (`rotulo`, `ate`, `entra`, `sai`), câmera, respiração
  e queda dos pés. Cada ponto do corpo tem uma "ordem" (0 testa, 2 mandíbula, 3 ombros, 5 mãos, 6 peito, 7 barriga,
  8 perna direita, 9 perna esquerda, 10 pés), calculada no material pela posição. Uma frente percorre essa ordem: o
  que ficou para trás é azul (solto), o que falta é âmbar (tenso), e a frente é uma faixa clara.
- A ordem das zonas vem das cenas S15 a S18 do roteiro aprovado de `sono-truque-militar-pt`. Os rótulos só nomeiam
  a parte do corpo. A barriga sobe e desce uma vez e os pés caem para os lados, como na fala.
- `cena_raiox.py` passou a servir de base (materiais, corpo, esqueleto, rótulo, brilho) para a cena nova.
- Saída: `truque-militar-v1.mp4` (8 s, 1080×1920, 24 fps), `folha-truque-militar-v1.png`, `quadros-corpo/`.

| Medição | Valor |
| :--- | :--- |
| Sonda de CPU | 0,05 s (válida) |
| Quadro solto em resolução cheia | 7,95 s (inclui abrir o Blender) |
| 192 quadros em resolução cheia | 22 min 04 s, ou 6,9 s por quadro |

Ficou mais rápido que o primeiro plano (11,2 s por quadro) porque saíram o cérebro de malha fina, o coração e os
pontos de luz.

Limites desta versão:

- **Os tempos são de demonstração.** As oito zonas passam em 8 s; na voz do Caio, S15 a S18 duram bem mais. Para
  entrar no vídeo, `entra` e `sai` de cada zona vêm da duração real dos WAVs, e o render cresce na mesma proporção
  (a 6,9 s por quadro, cada 10 s de vídeo custam 28 min).
- **O rótulo está pequeno para Short** e fica no topo, fora da faixa em que a legenda costuma ir; precisa de ajuste
  de tamanho e posição conforme `docs/forma-do-short.md` antes de qualquer uso.
- **Direita e esquerda são as da pessoa deitada** (a perna direita aparece à esquerda da tela).
- As tíbias não acompanham os pés quando eles caem.
- Não é substituto do episódio já agendado: ele está aprovado no gate 4, e trocar plano pede reabertura.

## Cinco conceitos em quadro parado — mesmo dia

O dono pediu outros exemplos úteis. `exemplos.py` gera um quadro de cada (`--exemplo <nome>`), em `exemplos/`
(folha: `exemplos/folha-exemplos.png`). São rascunhos de enquadramento, não planos prontos.

| Exemplo | O que mostra | Render em 1080×1920 |
| :--- | :--- | :--- |
| `quarto` | Quarto à noite com luz de verdade: janela com luar, cama, boneco fosco deitado, relógio 03:00, celular aceso | 213,6 s (96 amostras + redução de ruído) |
| `relogio` | Mostrador de 24 h com o arco da noite, a marca das 3h e o corpo no centro | 3,8 s |
| `celular` | Celular em vista explodida, com as cinco camadas nomeadas | ~4 s |
| `barras` | Gráfico de barras em 3D com a última em destaque (números de exemplo, marcados na tela) | 4,1 s |
| `respiracao` | Corpo de lado, com as barras "inspira" curta e "solta mais longo" comprida (S17 do roteiro) | 7,0 s |

O `quarto` troca a estimativa da seção anterior por medição: **um quadro iluminado em resolução cheia custa
3 min 34 s**. Como quadro parado isso é barato (meia dúzia de variações de luz saem em uns 20 min e servem a todos
os vídeos); como animação segue inviável (5 s seriam cerca de 7 h).

Defeitos conhecidos: no `quarto` a coberta é um bloco e o boneco mal aparece, falta textura e o enquadramento é
frouxo; no `celular` as camadas saem um pouco do quadro à esquerda; no `respiracao` as pernas ficam fora; os textos
não estão na área segura de Short.

## Próximos passos possíveis (nenhum decidido)

1. O dono assiste a `raiox-v1.mp4` e diz se o visual serve ao canal.
2. Medir o quarto: um quadro parado iluminado em resolução cheia, para trocar a estimativa por número.
3. Parametrizar o corpo de vidro (zonas, rótulos, câmera) e fazer o plano do truque militar.
4. Refazer este mesmo plano no three.js para o lado a lado que faltou; só então decidir o motor e abrir ADR.
5. Procurar modelo anatômico de licença aberta.
