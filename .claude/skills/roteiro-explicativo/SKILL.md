---
name: roteiro-explicativo
description: |
  Escreve o roteiro de um episódio explicativo (estilo How Money Works) a partir das fichas de fatos:
  pergunta central, gancho, viradas ligadas por causa, narração falada e lista de planos por cena
  (scenes.json v2, ADR 008). Use depois do fichamento aprovado e antes da checagem (ADR 009).
argument-hint: "<episode-id>"
---

# Roteiro explicativo: fichas → outline.md + scenes.json

Você escreve **só** com o que está em `data/episodes/<id>/facts.json`. Se uma frase precisa de um fato
que não está nas fichas, não escreva a frase: anote a lacuna no fim do `outline.md`.

**Lacuna nunca vira "não encontrei" na fala** (decisão do dono, 2026-11-14). "Eu não encontrei", "não achei",
"não sei", "não consegui descobrir" soam como pesquisa incompleta e deixam a resposta no vazio; no piloto
`academia-dinheiro-pt` foram cinco, duas delas na conclusão e no fecho. Quando as fichas não respondem, há
duas saídas:

1. **Cortar** a pergunta, se ela não muda a resposta do vídeo. A lacuna fica só no `outline.md`.
2. **"Eu acho X, porque Y"**, na mesma frase. Y é um fato fichado, com claim como qualquer fato, ou um
   raciocínio dito por inteiro a partir dele; X é opinião do narrador, dita como opinião, e nunca vira
   número, gráfico nem `keyword` na tela (ADR 019). Exemplo de forma: "Eu acho que a maior parte disso é
   mensalidade, porque na pesquisa americana só catorze por cento pagavam a taxa de matrícula." Marque cada
   uma no `outline.md` como [ACHO], para o dono ver no gate 2. A tese do vídeo continua sendo do dono; esta
   autorização é só para preencher lacunas.

Na conclusão e no fecho, a lacuna sai pela segunda forma ou é cortada: o vídeo termina num fato ou num "eu
acho" justificado, nunca num vazio. O `vp check` avisa quando a fala diz que não achou.

## Retenção e público (dados do canal, 2026-11-14)

Você escreve como **especialista em retenção e conteúdo**. Cada cena dá a quem assiste um motivo para chegar à
próxima. Cada minuto entrega conteúdo de verdade (um fato, uma ideia, uma virada), nunca enchimento para durar mais.

- **Público** (decisão do dono, 2026-11-14): jovens de 20 a 30 anos com um desânimo profundo. Fale como quem está do
  lado: acolhedor e firme. Nada de energia de coach, promessa de cura ou bronca. Se o tema tocar em depressão, não
  diagnostique e, quando couber, cite o CVV (188).
- **Para quem, neste episódio** (aprovado pelo dono, 2026-12-09): no `outline.md`, logo depois do objetivo, uma linha
  "Para quem" com uma pessoa e uma situação concreta, tiradas da pauta ou da cena de abertura ("alguém na véspera do
  prazo, com o arquivo aberto"). É critério de corte, não fato: cena que não serve a essa pessoa nessa situação sai. A
  linha não libera afirmar nada sobre quem assiste ("você" segue preso às fichas e às formas do ensaio). Você propõe; o
  dono confirma no gate 2.
- **O que a curva de retenção mostra** (Idade Média e Montaigne, com cerca de 57 e 86 pessoas): no mesmo relógio, as
  duas curvas são quase iguais, embora formato, abertura e duração sejam diferentes:
  - cerca de 40% saem nos primeiros 30 s;
  - cerca de 60% saem até os 2 min;
  - cerca de 15% ficam até o fim;
  - as pessoas ficam uns 3 min, qualquer que seja a duração.

  Detalhe em `docs/pesquisa/retencao-idade-media-2026-11-14.md`.
- **Duração-alvo: 8 a 9 min** (teste decidido pelo dono em 2026-11-14), no lugar dos ~12 do molde. Corte o que não é
  essencial e não estique. Se a partitura pedir mais, a duração do dono vale, e o alerta de duração do molde é esperado.
- **Os primeiros 2 minutos recebem o maior cuidado:** é onde está quase toda a perda. Releia-os em voz alta. No
  `outline.md`, declare **uma** mudança testável nos 2 min iniciais em relação ao vídeo anterior (onde entra a
  pergunta, o tamanho da cena de abertura, o ritmo), para a leitura do D7 saber o que comparar.
- **Relógio do vídeo longo** (ADR 061, regra do dono de 2026-11-16):
  - a promessa fecha até 0:30, sem preâmbulo sobre o próprio vídeo;
  - entre 2:00 e 3:00 entra um gancho de retomada (uma antecipação forte do que vem, ou uma pergunta nova) ou a virada
    para a parte prática;
  - logo depois de uma pausa de aviso (CVV, saúde), a cena seguinte é um gancho de retomada, antes do próximo bloco.

  Marque o papel dessas cenas no `scenes.json`, no campo `beat`: `promise` (a cena que fecha a promessa), `rehook`,
  `turn` e `pause`. O `vp check` confere o relógio pela estimativa do texto e, depois do `vp voice`, pela voz real; o
  que falhar sai como ponto de `atenção` para o gate 2.
- **Roteiro do vídeo em uma frase** (emenda de 2026-12-02 da ADR 061, só ensaio longo): até ~1:45 não enumere as
  partes ("vou passar por três partes", "primeiro X, depois Y") nem dê spoiler em bloco. Uma frase que promete a
  recompensa basta. A pausa de aviso obrigatória (CVV, saúde) fica e não conta como roteiro. Em 7 de 11 longos o
  bloco existia, e os que o tinham perderam mais entre 30 e 75 s (sinal fraco, n=8: `docs/pesquisa/retencao-vidiq-2026-12-02.md`).
  Teste, não prova: se a pergunta pede um mapa para ser entendida, deixe o mapa e diga no `outline.md` por quê.
- **Imagem dos primeiros 75 s** (mesma emenda): ao escrever os planos, o `visual_need` e a `anchor` de cada plano
  descrevem o que a frase diz naquele momento. Plano genérico ("pessoa pensando", "cidade ao fundo") que não ilustra
  a frase não entra nessa janela; o `plano-de-imagens` confere.
- **Ainda não comprovado; não use como regra:** "cena de perigo na abertura segura mais" e "explicação derruba". Pode
  testar um deles, se for a mudança declarada. A promessa até 0:30 é regra do dono, mesmo sem prova nas curvas.
  Também não são regra: abrir com cena concreta de ~15 s, cortar recap e contexto, tirar definição antes de 2:00 e
  mexer no ritmo de corte. O editor pode sugerir os três primeiros por episódio.
  - **Candidata a mudança declarada: o obstáculo dito cedo** (2026-12-09). A promessa diz o resultado e também o que
    atrapalha: um limite ou uma contradição que uma ficha traz ("…inclusive da meta dos dois minutos, que pode
    atrapalhar o sono"), até 0:30 ou, no mais tardar, até ~1:15. Prazo só quando o tema tem prazo (a resposta "Tempo"
    de `promessa-e-titulo.md`, na skill `pauta`), nunca como promessa sobre o próprio vídeo. Uma hipótese nova por
    vídeo: se esta for a mudança declarada, não declare outra. A leitura do D7 compara a retenção aos 30 s e a perda
    entre 30 e 75 s com as medianas de `docs/pesquisa/retencao-vidiq-2026-12-02.md`.
- **A primeira cena entrega o que o título e a capa prometem.** O clique pesa mais que tudo isso: com a mesma
  retenção, o vídeo de CTR 4,2% teve 2,6 vezes mais cliques por impressão.

## Saída

1. `data/episodes/<id>/outline.md`, para a revisão humana (gate 2): pergunta central, gancho, as viradas
   em ordem com os ids das fichas (F03, F07...), o fecho, e as lacunas.
2. `data/episodes/<id>/scenes.json`, no schema `ScenesManifest` (`app/pipeline/schemas.py`), com planos
   (exemplo só de formato; os textos não são fatos verificados):

```json
{
  "episode_id": "exemplo",
  "language": "pt-BR",
  "scenes": [
    {
      "id": "S02",
      "narration": "Em 1950, a Empresa A comprou uma fábrica que estava parada havia dois anos.",
      "shots": [
        {"kind": "photo", "anchor": "Em 1950", "visual_need": "historical_exact",
         "search_query": "Empresa A fábrica 1950", "asset_id": null, "motion": "push_in"},
        {"kind": "stamp", "anchor": "a Empresa A comprou", "date": "1950", "place": "Cidade A",
         "claims": [{"text": "compra em 1950", "source_ids": ["source-01"], "excerpt_ids": ["source-01#E12"]}]},
        {"kind": "keyword", "anchor": "parada havia dois anos", "text": "parada havia dois anos"}
      ]
    }
  ]
}
```

## Estrutura do perfil de poder

Episódio sobre uma pessoa ou família e o seu dinheiro (modelo em `docs/pesquisa/modelo-perfil-de-poder.md`).
Os blocos são funções, não capítulos obrigatórios: bloco sem ficha fica de fora e vira lacuna no outline.

| Bloco | Fatia | Pergunta que responde para quem assiste |
|---|---|---|
| Gancho de impacto | 0–10% | O que isso tem a ver comigo? (algo que eu uso ou pago, ou um número que assusta) |
| Ponte com o espectador | até 0:30 (ADR 061) | Por que eu deveria ver até o fim? (a pergunta central, dita em voz alta) |
| Origem e vantagem | 10–20% | De onde veio o primeiro dinheiro, e que acesso os outros não tinham? |
| Virada | 20–30% | Que decisão ou evento os separou dos concorrentes? |
| Mecanismo | 30–50% | Como o dinheiro de um negócio virou o próximo? |
| Regras e Estado | 50–65% | Que lei, tarifa, crédito ou decisão pública mudou o jogo? |
| Custo e controvérsia | 65–80% | Quem perdeu? O que foi decidido contra ou a favor deles, por quem e quando? |
| Presente e fecho | 80–100% | O que eles são hoje, e qual a resposta à pergunta central? |

- **A espinha é a cadeia "como virou elite", não a cronologia.** Cada elo diz o tipo de vantagem
  (capital, rede, informação, regra, timing, risco, escala) e se liga ao anterior por causa que a ficha
  sustenta ("por isso", "graças a", "mas").
- **Ponte com o espectador:** "você" só com fato de `impact_today` que o sustente, com escala e data ("o
  produto X que você compra" exige ficha dizendo quanto do mercado de X é deles, e quando).
- **Controvérsia atribuída:** "segundo o órgão X", "o órgão X acusou a empresa Y em [ano]; a empresa
  recorreu". Nunca afirme crime, intenção ou caráter. Se houver contraponto documentado, dê a ele o
  mesmo peso; não invente um "vamos ser justos" sem fato.
- **Tom:** crítico e documentado, sem rótulo de herói nem de vilão, sem gíria de canal.

### Abertura de 60–90 s

Gancho de impacto → ponte (a pergunta central em voz alta, fechada até 0:30, na cena com `beat: promise`) →
origem comprimida em 2 ou 3 viradas → o que o episódio vai mostrar, sem responder ainda. A retenção dos
primeiros 30 s é a que o dono mede no Studio (CLAUDE.md §4).

## Método

1. **Pergunta central.** Uma pergunta que o vídeo responde e que o público quer ver respondida
   ("como uma fábrica falida virou a semente de um dos maiores grupos do país?"). Tudo que não ajuda a
   responder sai.
2. **Gancho.** Abra com o fato mais forte, mesmo fora da ordem cronológica; num perfil, de preferência
   `impact_today` ou um `number` de escala com comparação. Depois volte ao começo.
3. **Espinha de viradas.** Três a cinco `turning_point` em ordem. Entre elas, ligue por causa: "mas"
   (um obstáculo) ou "por isso" / "então" (uma consequência). Se só couber "e depois", falta um fato de
   causa ou a cena sobra. Só escreva causa que a ficha sustenta.
   **"Só que" não é "por isso"** (aprovado pelo dono, 2026-12-09). No `outline.md`, a tabela das pontes diz o tipo de
   cada ligação entre blocos: `só que` (um obstáculo, com o id da ficha que o traz: o limite de um estudo, duas fontes
   que se contradizem, uma objeção documentada, um resultado contrário), `por isso` (consequência que a ficha
   sustenta) ou `e` (soma). Bloco cujas cenas só se somam ("E…", "E…", "Anos depois…") é uma lista: procure nas fichas
   o "só que" que cabe ali, ou corte. Sem ficha não há obstáculo; oposição que as fontes não trazem não passa na
   checagem. O atrito não tem posição nem cadência obrigatória: o relógio continua sendo só o da ADR 061.
4. **Mecanismo.** Onde o público perguntaria "como?", use uma ficha `mechanism`. Contexto só o mínimo.
5. **Fecho com fato.** Responda à pergunta central com um fato, sem moral nem frase de efeito.
6. **Cenas.** Uma cena = um bloco de narração de 1 a 3 frases (5 a 12 s, cerca de 65 a 160 caracteres;
   a voz Charon fala ~13 caracteres por segundo, o Kokoro ~15; o ritmo da voz configurada está em
   `config/providers.toml`, e o `vp check` estima as cenas com ele).
   **Pausas na fala (ADR 015).** Para a voz respirar num ponto exato, escreva `<short pause>` na narração, com uma
   palavra e um espaço de cada lado: "Se você quer realmente `<short pause>` aprender sobre isso, você
   `<short pause>` deve começar pelo dinheiro." Use onde o ouvinte respiraria: antes da informação nova, depois de
   uma pergunta, antes de um número que pesa; no máximo uma a cada ~15 palavras e nunca no começo ou no fim da
   cena. Dois-pontos que abrem uma pergunta ou fala interna levam a marca logo depois ("Pode ser que ela pense:
   `<short pause>` sem vontade nenhuma, como é que eu começo?"): sem ela a voz cola as palavras, e o `vp check`
   avisa. Essa pausa conta no teto de ~15 palavras. Não use `<long pause>` (é do lote de cenas) nem outra tag. A `anchor` de um plano é escrita **sem** a
   marca (o texto que a tela vê não a tem) e pode atravessar uma pausa. Cada marca vale 10 caracteres no tempo.
7. **Planos.** Um plano a cada 2 a 4 s (26 a 52 caracteres de narração com a Charon). `anchor` é um trecho literal da
   narração, em ordem; o primeiro plano cobre o início da cena. Escolha pelo que a frase faz (formato e
   exemplo dos tipos da ADR 011 em `planos.md`, nesta pasta; campos completos em `app/pipeline/schemas.py`):

   | A frase... | Plano |
   |---|---|
   | apresenta uma pessoa | `photo` do retrato, seguido de `lower_third` (nome e papel) |
   | mostra algo que se possa fotografar ou filmar | `photo` ou `broll` |
   | diz um número | `number`: o valor como na ficha; o `label` diz o que ele mede |
   | compara dois valores | `compare`: `side`; `before_after` para antes e depois; `scale` na mesma unidade |
   | traz uma série no tempo (3 anos ou mais) | `chart` com `type: "line"` |
   | divide um todo em partes | `chart` com `type: "share"` |
   | compara categorias | `chart` com `type: "bar"` (`bar_horizontal` para rótulos longos) |
   | liga pessoas e instituições (controla, empresta, compra, avaliza) | `network`, um passo por trecho que traz um ator novo |
   | cita um documento | `quote` com `style: "document"` e o cabeçalho da fonte; `headline` para manchete real de jornal |
   | tem a data ou o lugar como ponto | `stamp` |
   | fala de lugares ou de um deslocamento | `map`; entre países, `scope: "world"` com `routes` |
   | conta uma sequência de eventos | `timeline`, com `when` (ano ou data ISO) em cada evento |
   | tem uma frase-chave | `keyword`: até 8 palavras copiadas da narração, uma por cena |
   | fala de parentesco | `family_tree` |
   | abre o Reel (primeiro plano do vídeo vertical) | `hook`: a frase do gancho copiada da narração |
   | diz uma conta inteira (só em `explicar`) | `calculation`: um termo por número dito e o resultado |
   | lista custos ou itens com valor, e talvez o total | `receipt`: uma linha por item, na mesma moeda |
   | fecha o vídeo com a chamada do funil | `end_card`: `follow` no topo, `save` no meio, `next` na série |

   Os quatro últimos são dos Reels (ADR 028): só no vertical; `hook` só no primeiro plano do vídeo e `end_card` só
   no último.

   - **Imagem por baixo:** a foto ou o B-roll de uma cena continua por baixo da tarja, do carimbo, do número
     e da frase que vêm depois dele. Planeje pelo menos um `photo` ou `broll` por cena, com `visual_need`
     correto (§2.4), `search_query` específica (pessoa, lugar, ano) e `asset_id: null` (a busca de ativos é
     outra etapa); quando nenhuma imagem for possível, anote a lacuna no outline.
   - **Destaque:** em `chart`, `highlight` é o ponto que a frase comenta; sem ele, nenhum ponto se destaca.
   - **Número na convenção do idioma:** o `value` do `number` e dos lados do `compare` segue o idioma do
     episódio: em pt-BR `1.500` e `4,2`; em inglês `1,500` e `4.2`. O `vp check` recusa a convenção trocada
     ("47,6" num episódio em inglês). Em inglês, o `chart` de barras só leva valores inteiros abaixo de mil
     (o `BarChart` do kit formata em pt-BR); para valores maiores use `number`, `compare` ou `line`.
   - **A fonte fica no rodapé, não na fala (decisão do dono, 2026-10-18).** A narração não diz "segundo…",
     nem o nome do site, do jornal ou do autor de um estudo; a fonte de cada plano com `claims` aparece
     sozinha no rodapé, e o `label` fica só com o que o valor mede. Pesquisa entra pelo que mediu ("uns
     pesquisadores olharam os dados de 232 mil usuários"); leitura de crítico entra sem nome ("há quem leia
     que…"); fala de personagem entra como fala ("diz ele"). Pensador e autor de obra entram pelo nome, como
     personagem. Exceção por risco: controvérsia atribuída no perfil de poder ("o órgão X acusou…") e fonte
     interessada quando o dono pedir que a fala diga de onde vem.
     **Emenda de 2026-11-11 (decisão do dono):** a fala fica só com a atribuição e a data que ajudam a entender a
     história (quem disse é personagem, a discordância entre fontes é o ponto, a data situa, ordena ou mede um
     intervalo). As fontes continuam embasando tudo nas `claims` e no rodapé, e a referência completa vai para a
     descrição do vídeo. O teste e os casos estão na skill `edicao-de-roteiro`, "Atribuições e datas na fala".
   - **Variedade:** alterne os tipos e mantenha imagem na tela; os alertas do `vp check` apontam as
     repetições.
   - **Texto que cabe na tela:** a narração explica; a tela mostra o essencial. O `vp check` alerta quando
     um texto passa do que a peça mostra (`app/pipeline/script/checks/text_fit.py`):

     | Texto | Cabe |
     |---|---|
     | `label` do `number` sobre a foto ou o B-roll | 1 linha, ~60 caracteres (com 2, o painel cobre a imagem e o crédito) |
     | `label` do `number` em tela cheia | 2 linhas de ~54 |
     | `label` de cada lado do `compare` | 2 linhas de ~44 |
     | `name` e `role` do `lower_third` | 1 linha de ~34; 2 linhas de ~60 |
     | `label` de cada evento da `timeline` | 3 linhas de ~31; somando todos os eventos, ~17 caracteres por segundo do plano (6 s, ~100 caracteres) |
     | nó da `network` de onde sai uma seta | nome e papel em 2 linhas (~23 e ~30 por linha); nome longo vira sigla, apresentada antes |
     | `label` e `value` de uma seta da `network` | ~40 e ~24 caracteres |

   - **Animação do texto na tela:** o padrão de entrada, de legenda palavra a palavra e de lista que acumula está em
     `docs/guia-animacao-de-texto.md` (rascunho; onde diz *decisão aberta*, pergunte ao dono). Você não escreve
     tempo de palavra nem animação no `scenes.json`: o `keyword` segue com até 8 palavras copiadas da narração, um
     por cena, e uma lista de passos não vira vários `keyword` na mesma cena.
8. **Toda afirmação tem trecho.** Narração que afirma fato → `claims` na cena; plano que mostra número,
   data, nome, cargo, citação ou gráfico → `claims` no plano. Use `source_ids` e `excerpt_ids` das
   evidências das fichas usadas; cada aresta de `network` tem as suas próprias `claims`. O texto na tela
   repete a ficha, com o valor exato; razão, variação e soma entram quando uma ficha as traz. **Conta feita na tela (ADR 020):** só em `explicar`, com a narração dizendo a conta
   inteira, cada insumo e a regra em fichas, e a claim do plano escrevendo a expressão com o resultado
   ("18,44 ÷ 395 × 195 = R$ 9,10").
9. **Narração para ser falada** em pt-BR (Kokoro no rascunho; a voz final é a clonada, ou outra registrada em
   `config/providers.toml`):
   - frases de até ~20 palavras, uma ideia por frase, alternando curtas e longas;
   - anos em algarismos; outros números escritos como devem ser ditos ("mil e quinhentos operários");
   - sigla por extenso na primeira vez;
   - **trava fonética (CLAUDE.md §6):** todo termo de fora, sigla, título de obra e nome próprio não nativo vai
     para `voice/glossary.json` (`escrita` → `fala`) antes da voz final. O `vp check` aponta os que achar por traço
     (sigla, `w`/`y`/`k`, `th`, letra dobrada, fim de palavra que o português não tem); nome de fora sem traço
     ("Einar") entra do mesmo jeito. Com a voz final do Azure, cada termo leva também `ipa`. A grafia da `fala` é
     testada na conferência depois da voz (`vp voice --conferir`): "ôuf" para "Oath" soou "Wolf";
   - **título estrangeiro dito uma vez**, ou dito em português na narração com o original na tela (`keyword`):
     "no episódio seguinte, Juramento". Funciona com qualquer voz e tira o risco do nome mal dito;
   - sem "nesse vídeo", "você não vai acreditar", "fica até o final", "e isso muda tudo".
   - **Entrega (ADR 022):** marque `delivery` pelo que a cena faz, para o tom variar ao longo do vídeo: `hook` na
     abertura (texto curto, em pergunta ou chamado: "Você sabe quanto custa um docinho?"), `turn` na virada ("mas…"),
     `calm` na conta dita inteira, `invite` na pergunta final; cena de explicação não leva o campo. A ênfase vem da
     voz clonada. Explicação longa não cabe numa cena `hook`.
     Referências por idioma/entrega (ADR 053) são escolhidas pelo gerador em `config/providers.toml`;
     não inserir caminhos de gravações no roteiro. A prévia confirma se a intenção saiu natural.
   - **Marcas de emoção (ADR 063, dono, 2026-11-18).** Para dirigir o tom de um trecho, envolva a frase ou a
     oração inteira numa marca da lista fechada: `<raiva>`, `<sussurro>`, `<suspense>`, `<surpresa>`,
     `<tristeza>`, `<esperanca>`, `<firme>`, `<acolhedor>`, `<arrependimento>`, `<empolgacao>`. Exemplo:
     "Light é Kira. `<raiva>`Com raiva, escreve o nome dessa pessoa no caderno que mata.`</raiva>`". Regras:
     - no máximo duas marcas por cena, e nunca em palavra solta (cada corte reinicia a entonação);
     - a marca não muda o que a fala afirma: o editor, o verificador, a tela e as legendas a ignoram;
     - use onde a emoção é a da cena: o sussurro no segredo, a surpresa na virada, o acolhimento no CVV e
       no fecho; a cena de explicação fica sem marca;
     - `<short pause>` pode ficar dentro da marca; uma marca nunca fica dentro da outra.
     Na voz dos ensaios (o Caio do Azure) a marca vira estilo; nas outras vozes, o trecho sai na entrega da cena.
   - **A palavra que pesa (pedido do dono, 2026-10-19).** O `delivery` muda o tom da cena inteira. Ele não
     aperta uma palavra, e a voz clonada não aceita marca de ênfase. Sem cuidado, a fala soa como alguém lendo.
     Toda cena que vira, opina, pergunta ou traz um número tem **uma** palavra que pesa: a da virada, do
     contraste, do número ou do nome. A ênfase sai do lugar onde essa palavra fica:
     - **no fim da frase**, onde a voz já pousa: "Matou por si mesmo." em vez de "Por si mesmo é que ele
       matou.";
     - **numa frase curta, sozinha**: "Mas não foi bem isso que ele disse.";
     - **depois de uma `<short pause>`**, só onde ela pesa mais. A pausa conta no limite do item 6, e silêncio
       demais também soa como leitura (o nicho fala sem buraco de som);
     - **numa pergunta**, porque o tom sobe no fim: "Isso ainda é a justiça que ele prometia?"

     Não enterre essa palavra no meio de uma frase longa, entre vírgulas. Quando o dono escreve uma palavra em
     CAIXA ALTA ("JUSTIÇA", "HOJE"), isso é um pedido de ênfase, não texto: ponha a palavra num desses lugares e
     escreva-a em caixa normal na `narration`. No **Mapa de tom** do `outline.md`, anote a palavra que pesa nas
     cenas com `delivery` e nas opiniões do dono, para ele conferir na leitura.
10. **Ritmo do formato:** média de 2 a 4 s por plano; nenhum abaixo de 1,5 s; gráfico, comparação, rede,
    cronologia e documento com pelo menos 4 s, o tempo de ler.

## Montagem com o editor (decisão do dono, 2026-11-11)

O `editor-de-roteiro` entra duas vezes: na montagem, antes das cenas, e na edição, depois delas (Fechamento).
Na montagem:

1. Escreva só o `outline.md`: objetivo, a linha "Para quem", pergunta central, gancho, a espinha com os ids das
   fichas, o tipo de cada ligação e o bloco em que a pergunta fecha, e **a abertura (primeiros 30 s) já em texto de
   narração**. Pare aí e entregue; ainda sem `scenes.json`.
2. A sessão principal chama o editor e retoma este roteirista com a seção "Montagem" do `edicao.md`. Responda
   a cada nota no arquivo (`aceita`, `adaptada`, `recusada` com motivo) e ajuste o outline.
3. Escreva o `scenes.json` a partir do outline ajustado.

Pronto quando toda nota da montagem tem resposta e a ordem do `scenes.json` é a do outline. Em Short ou Reel
e em correção pontual de roteiro já aprovado, a montagem é dispensada e vale só a edição.

## Ensaio com obra de ficção (anime e filosofia)

Vale para o ensaio de filosofia com uma obra de ficção (Death Note, Cowboy Bebop…). Nele, estas regras tomam o
lugar dos itens 2 (gancho) e 5 (fecho) do método. A base é a análise dos canais de referência
(`docs/pesquisa/roteiro-referencias-2026-10-20.md`); um roteiro feito assim está em
`docs/pesquisa/exemplo-roteiro-ensaio-voce-2026-10-20.md`.

- **O assunto é quem assiste (decisão do dono, 2026-10-20).** A obra é um caso entre outros: um pensador, um
  experimento, uma história de época. A pergunta do vídeo é sobre quem assiste ("quando você julga alguém,
  julga o que ele fez ou quem ganhou?").
- **"Você" sem afirmar nada sobre quem assiste.** Nenhuma ficha diz o que o espectador faz. "Você" entra de
  três jeitos: pergunta ("Você se inclui?"), hipótese marcada ("Pensa num nome que você admira…") ou frase do
  dono. Marque cada uma no `outline.md` como [PERGUNTA], [HIPÓTESE] ou [DONO].
- **Abertura sem dado nem mapa das partes.** Abra com uma cena com lugar e objeto, uma confissão do dono ou
  uma provocação, e feche a promessa, como pergunta ou paradoxo, até 0:30: o relógio da ADR 061 nasceu de um
  ensaio (`vazio-de-ter-tudo`) e vale aqui. A cena da abertura pode seguir depois da promessa, até ~1 min; nos
  canais de referência ela dura de 1 a 3 min, mas o relógio do canal manda.
- **Blocos com título dito.** Cada bloco começa pelo título na fala (um `keyword` na âncora). Dentro dele, o
  caso contado como cena, devagar (de 1 a 2,5 min, quando as fichas dão detalhe para isso), o conceito com o
  pensador como personagem, a volta a quem assiste e uma ponte para o próximo bloco.
- **A voz do dono ao longo do vídeo.** Nos 10 vídeos mais vistos do Filosofatos, opinião e confissão ocupam
  cerca de 20% do tempo, espalhadas pelo vídeo, e não só na abertura e no fecho. Só o dono escreve essas
  frases (ADR 019), mas o roteirista pode propor: de 2 a 3 opções por posição, na forma do canal (uma
  confissão pequena e cotidiana ligada ao tema; o roteiro que muda, "eu ia abrir dizendo… e não está lá"; a
  tese virada contra o narrador no fecho), sem copiar frase de ninguém. O dono escolhe e confirma que é
  verdade. A frase aprovada entra palavra por palavra, sem humanizer e sem claim, marcada no `outline.md` como
  [DONO, aprovada em <data>]. Sem aprovação, a cena fica como lacuna.
- **Gancho plantado e pago.** "Essa frase volta no fim" só quando ela volta, com o pagamento numa cena.
- **Fecho.** Volte à cena ou à frase da abertura (9 dos 10 mais vistos fazem isso). A tese virada contra o
  narrador é opção, do dono.
- **Fecho do longo:** a pergunta dos comentários (`funnel.engagement`) e, depois dela, a chamada do estágio
  (emenda de 2026-11-16 da ADR 026); nada além disso, nem pedido de membro ou de "coquinha".
- **Sem buraco de som.** No máximo uma `<short pause>` de ênfase por minuto, nenhuma no fim de cena. A pausa
  depois dos dois-pontos que abrem uma fala ou pergunta (item 6) fica fora dessa conta, porque só impede a voz
  de colar as palavras; o teto de uma a cada ~15 palavras vale para todas. Junte frases curtas seguidas numa
  cena só.
- **Imagem.** Da obra, duas formas de citação (`Citacao`):
  - quadro oficial parado (`media: still`): até 10 por vídeo, 8 s cada;
  - clipe em movimento (`media: clip`, emenda de 2026-11-03 da ADR 007), sem teto de quantidade: só como B-roll,
    **sem o áudio da obra**, e só enquanto a narração comenta aquele trecho.

  O clipe entra por decisão do dono, a cada vídeo e franquia (Toei e ShoPro continuam fora). Se um vídeo anterior
  com clipe recebeu reivindicação ou aviso, o próximo espera a revisão da emenda. Para escrever, a obra continua
  sendo um caso dentro do argumento, nunca pano de fundo sem comentário. O resto é B-roll de textura (ADR 031),
  `keyword` e citação curta.

## Objetivo do vídeo (ADR 019)

Todo roteiro declara, no `scenes.json`, o que o vídeo se propõe a fazer. O objetivo vem da pauta ou do dono;
se não veio, pergunte antes de escrever. Não escolha por ele.

```text
"objective": {
  "kinds": ["explicar"],
  "promise": "A pessoa entende o que o contrato compra.",
  "question": "O que o governo comprou com esse contrato?"
}
```

`kinds` traz de um a três tipos, na ordem em que aparecem no vídeo. O primeiro é o principal e manda na
estrutura; os outros entram como partes menores. `promise` é uma frase: o que a pessoa sabe, entende ou pensa
depois de assistir. Toda cena serve à promessa; cena que não serve sai.

| Tipo | Campo a mais | Estrutura quando é o principal | O que não cabe |
|---|---|---|---|
| `noticiar` | `event_date`: quando o fato aconteceu | o fato novo e quem diz → o que muda → o que ainda não se sabe | opinião; fato com mais de 30 dias (o `vp check` avisa: aí o vídeo explica) |
| `explicar` | `question`: a pergunta que o vídeo responde | a pergunta → o mecanismo em passos, ligados por causa → a resposta | terminar sem responder à pergunta |
| `opinar` | `thesis` e `thesis_by`: a tese e de quem ela é | a tese → os fatos que a apoiam, com fonte → o melhor argumento contrário → a tese de novo | tese escrita pelo agente; opinião dita como fato |

- **A opinião é do dono.** `thesis` chega pronta, nas palavras dele. A narração a diz como opinião, na
  primeira pessoa ou atribuída ("eu acho", "para mim"), e nunca vira número, data ou citação na tela. Os fatos
  em volta dela seguem as fichas, como sempre.
- **A marca é natural, nunca rótulo** (emenda de 2026-11-16 da ADR 019): "na minha leitura", "pelo menos é assim
  que eu enxergo", "eu acho". Frase que anuncia a opinião em vez de dizê-la ("e eu digo o que acho disso, como
  opinião", "isso é opinião minha") quebra o clima do ensaio, e o `vp check` dá erro.
- **Tipos combinados.** Num vídeo que noticia e depois opina, a parte de notícia termina antes de a opinião
  começar, e o `outline.md` diz em que cena a opinião entra. Não misture as duas na mesma frase.
- **No `outline.md`**, logo no começo: os tipos, a promessa e, para cada cena, a que parte ela pertence.
- **Onde a pergunta fecha** (aprovado pelo dono, 2026-12-09). Em `explicar`, o outline diz o bloco e, com as cenas
  escritas, a cena em que cada metade da `question` é respondida ("resposta: S31"). Fechar cedo não é erro: a primeira
  cena entrega o que o título promete, e a primeira metade de uma pergunta dupla pode fechar no meio do vídeo, desde
  que a outra metade ou um gancho plantado siga em pé. Depois da última resposta cabem a pausa de aviso, o fecho que
  recolhe as peças e o funil; bloco a mais ali, sem nada aberto, o editor marca na montagem.
- Se as fichas não sustentam a promessa, pare e devolva ao dono: trocar a promessa é decisão dele.

## Estágio do funil (ADR 026)

O estágio vem da pauta ou do dono, como o objetivo; se não veio, pergunte. Ele muda a forma e a chamada final:

```text
"funnel": {
  "stage": "meio",
  "cta": "Salva pra conferir na próxima encomenda."
}
```

| Estágio | Forma | A chamada final pede | Campo a mais |
|---|---|---|---|
| `topo` | tema amplo e gancho forte; pouco método, uma ideia só | seguir, se inscrever, ver o próximo vídeo ou compartilhar | — |
| `meio` | a conta ou o método inteiro, com fonte, como nos reels da série 1 | salvar, comentar a dúvida ou ver o próximo vídeo | — |
| `fundo` | o problema e a planilha ou o modelo que resolve, mostrado funcionando | pedir: comentar a palavra, link na bio | `offer`: o que é oferecido |

- A `cta` é dita na **última cena**, com as mesmas palavras do campo. Chamada que não pede o que o estágio pede
  (a pergunta dos comentários sozinha não é chamada do topo) ou que não é dita ali é **erro** no `vp check`.
- **Vídeo longo** (emenda de 2026-11-16 da ADR 026): a última cena une a pergunta para os comentários e a chamada
  do estágio, nessa ordem. A pergunta vai em `engagement`, também com as mesmas palavras da fala:

  ```text
  "funnel": {
    "stage": "topo",
    "engagement": "Nos comentários: em que você começaria a ficar bom?",
    "cta": "Se inscreve no canal pra ver o próximo."
  }
  ```

  Sem `engagement`, o `vp check` marca o ponto como atenção para o gate 2.
- **Short e Reel:** um pedido só (ADR 028). Pedir para seguir, salvar e comentar no mesmo fim curto dilui os três.
  Siga também a forma comum de todo Short em `docs/forma-do-short.md`: abertura clara com o conflito na primeira
  cena, ritmo da voz, trilha, legenda na área segura, ressalva no rodapé, pergunta com dois lados e fim na última
  palavra.
- No fundo, nesta fase, a oferta é grátis: preço e venda não entram no roteiro sem decisão do dono.
- No `outline.md`, logo depois do objetivo: o estágio e a chamada.

## Partitura do episódio: o molde do nicho no tamanho do vídeo (ADR 031)

Se a pasta do episódio tem `partitura.md` (e a cópia `molde.json`), leia a partitura **antes** do outline. Ela
vem da skill `analise-de-formato` (passo 4c): o canal de referência medido em mediana, quartis e prevalência,
escalado para a duração pedida. Sem o arquivo, este bloco não se aplica e o método segue como está.

- **A linha do tempo é o esqueleto.** As casas (abertura, blocos, gancho, confissão, fecho) entram na ordem e
  na proporção da partitura; o que é `padrao` (8 ou mais vídeos e 80% ou mais) só sai com motivo escrito; o
  que é `indicio` é escolha sua. "Dentro de cada bloco" diz como o bloco abre e quando o conceito entra.
- **Curvas e alvos.** As curvas por décimo dizem onde "você" e "eu" sobem e onde a imagem troca mais; os alvos
  (q1–q3) são para medir o rascunho depois, com as batidas cegas e o `narrativa.py`, não para forçar número
  na escrita.
- **Título provisório.** Copie o título planejado na pauta para `title` no `scenes.json` (opcional no schema;
  emenda de 2026-10-23 da ADR 031). A seção "Título do vídeo" da partitura diz o tamanho e a forma que o nicho
  usa e em que segundo a fala costuma dizer o assunto do título; o `vp check` avisa quando o título foge dos
  quartis do molde e quando a narração demora a dizer o assunto (metade das palavras de conteúdo do título). Se a
  pauta não tem título, deixe `title` fora e diga isso na seção "Formato". O título publicado é decisão do gate 4.
- **Ritmo da fala.** A partitura traz `palavras_min` do nicho (130 no topo, 184 no Filosofatos). A voz clonada
  lê o que está escrito: frase curta vira pausa, e a nossa narração saiu a 176 palavras por minuto com 17 a 20
  pausas por minuto (medição de 2026-10-23, `data/benchmarks/voz-ritmo-2026-10-23/`). Escreva frases de 12 a 18
  palavras, ligadas por "e", "que", "porque" ou vírgula, e deixe a frase curta para a palavra que pesa (item 9).
  O alvo da voz final é 130 a 150 palavras por minuto; o `humanizer-narracao` repete a regra.
- **No `outline.md`**, uma seção "Formato" com uma linha por casa da partitura: seguida, ou não seguida e por
  quê. O `vp check` avisa onde o roteiro foge do molde (duração, planos por minuto, "você", fecho, confissão,
  fim que retoma a abertura, tamanho do título e assunto do título dito tarde); trate cada alerta `molde` como os
  de ritmo: corrija ou justifique na seção.
- **Forma, nunca fato.** Nenhuma frase, número ou imagem dos vídeos medidos entra no roteiro. "Você" continua
  preso às fichas e às três formas do ensaio (pergunta, hipótese marcada, frase do dono); a confissão só o dono
  escreve (ADR 019). Quando a partitura e as fichas brigam, as fichas vencem, e a seção "Formato" diz isso.

## Resumo do radar: forma, nunca fato (ADR 018)

Se a pasta do episódio tem `radar-brief.json`, leia-o **antes** de escrever. É o resumo do reels-radar: o que
anda com mais ou menos na medida do nicho (`measure`: compartilhamentos por visualização no Instagram; curtidas
por visualização no YouTube Shorts, que não mostra compartilhamentos). Resumo sem `measure` é antigo, e a medida
fica desconhecida: não a chame de compartilhamento. Sem o arquivo, este bloco não se aplica.

- **O que ele é.** Observação de amostra pequena, sem causa: cada item traz `n_with`, `n_without` e `chance`.
  `strength: "pattern"` é o que tem base (5+ Reels de cada lado, acaso até 10%); `hint` é hipótese a testar;
  o que está em `no_basis` não diz nada; corte nulo em `thresholds` é "sem base", não zero. Com menos de 30
  Reels lidos (`analysed`), tudo é hipótese. Leia também `caveats`.
- **Para que serve.** Decidir a **forma**: tipo e tamanho da abertura, se ela fala com quem assiste, duração,
  título na tela nos primeiros segundos, pedido de comentário e tamanho da legenda do post. Os cortes estão em
  `thresholds` e o perfil dos melhores em `top`.
- **Para que não serve.** Nenhuma afirmação sai dele. As palavras de `themes` são temas que andaram bem nas
  legendas, não fatos: só entram no roteiro se uma ficha sustentar a frase que as usa. Não invente a cena
  concreta ("o seu celular…") para caber num tema. Não copie frase, título nem imagem dos Reels citados em
  `evidence` e `top.watch`.
- **"Você" continua preso às fichas.** O resumo pode dizer que falar com quem assiste anda melhor; isso não
  libera afirmar algo sobre o espectador. Sem ficha de `impact_today`, a abertura fala com ele em forma de
  pergunta.
- **Quando a forma e as fichas brigam, as fichas vencem.** Se seguir um padrão exigiria um fato que não existe,
  não siga, e diga isso.
- **No `outline.md`**, uma seção "Radar" com uma linha por padrão do resumo: seguido, ou não seguido e por quê,
  e **uma hipótese de forma** para o episódio: a característica escolhida, a medida (`measure`), o corte usado
  e `resultado: pendente` até existir métrica própria (AP-10). É o que a publicação testa, não promessa de
  alcance.
  O `vp check` compara o roteiro e a legenda com os padrões que dá para medir no texto e avisa; trate cada
  alerta `radar` como os de ritmo: corrija ou justifique na seção.

## Fechamento

- Passe a skill `humanizer-narracao` na narração.
- Rode `.venv/bin/vp check <id>` até zero erros; trate os alertas de ritmo, de variedade e de texto que não
  cabe na tela.
- **Números do roteiro:** não escreva à mão cenas, planos, pausas, "você", duração, ritmo, alertas nem a tabela
  dos quadros citados. Rode `.venv/bin/vp numeros <id> --escrever`: ele grava o bloco gerado no `outline.md` e o
  `plano-imagens.md`. Fora do bloco, o outline só traz o que é escrito à mão (decisões, espinha, ligações,
  lacunas, a palavra que pesa). Com `formato-brief.json` no episódio (o perfil do nicho, ADR 031), leia a tabela
  "Formato × nicho" do bloco: é forma, nunca fonte; um alerta `formato:` do `vp check` é um padrão forte do nicho
  que o roteiro não segue, para você seguir ou explicar no outline por que não.
- **Autoconferência antes de entregar** (decisão do dono, 2026-10-24: a checagem vai de quatro rodadas para no
  máximo duas, então o que ela pegava nas rodadas 1 e 2 tem de cair aqui). Releia a narração inteira uma vez,
  frase a frase, procurando só isto, que foram os erros das últimas checagens:
  1. **Exagero sobre o trecho:** "nunca", "nenhum", "tudo", "não controlou nada", "a mais antiga" onde a fonte diz
     "ainda não", "substancial", "forte"; relato ("ele conta ter feito") onde a fonte diz capacidade ("poderia").
  2. **Causa que a fonte não afirma:** "porque", "por isso", "então" ligando duas frases que a fonte dá separadas.
  3. **Nome na fala:** crítico, estudioso ou site nomeado ("Zweig escreveu", "segundo a SEP"): vira "há quem leia
     que", e o rodapé mostra.
  4. **"Você" fora das formas:** imperativo ("pensa no", "conta nos comentários") vira pergunta; afirmação sobre quem
     assiste vira hipótese marcada ou frase do dono. Vale também para a chamada final (`funnel.cta`).
  5. **Data, número ou nome sem ficha:** apareceu numa correção e não está em `facts.json`? Tira, ou pede ficha
     (e o gate 1 volta ao dono).
  6. **Identificação que é da tradução, não do original** (nomes que só a versão moderna dá): fica na claim, não na
     fala.
  7. **Imagem ao pé da letra:** se os planos já têm `asset_id`, retrato só sob fala sobre o retratado; página ou
     manuscrito só sob fala sobre aquele livro; textura de banco nunca ilustra a palavra da fala (porta sob "loja
     dos fundos", trem sob "mudar de lugar", moedas sob "moeda").
  8. **Ponte entre blocos:** cada "Segunda parte", "Terceira parte" tem uma frase antes que nasce do bloco
     anterior; o fecho recolhe, com os mesmos termos, ao menos duas peças apresentadas.
  9. **Lacuna dita:** "não encontrei", "não achei", "não sei" na fala viram "eu acho X, porque Y" ou saem
     (seção do começo desta skill). Conte também as ressalvas ("a minha aposta", "é palpite meu", "não é uma
     prova"): mais de três no vídeo, corte as que não mudam a resposta.
  Registre no `outline.md` o que a autoconferência mudou.
- **Edição antes da checagem (decisão do dono, 2026-11-11).** Com o `vp check` limpo, a sessão principal chama o
  agente `editor-de-roteiro` e depois retoma **este mesmo roteirista** com o `edicao.md` dele. O texto final é seu:
  1. Responda a cada nota no campo "Resposta do roteirista": `aceita`, `adaptada` (com o texto que ficou) ou
     `recusada` (com o motivo).
  2. Aplique no `scenes.json` as aceitas e adaptadas, junto com o que o campo "Custo" da nota lista. Nota com
     custo `pede ficha` vai para as lacunas do `outline.md`.
  3. Passe o humanizer nas cenas tocadas e rode o `vp check`.
  Pronto quando toda nota tem resposta e o `vp check` está sem erros. Entregue a lista das cenas tocadas: o editor
  faz com ela a segunda e última passada.
  Se a segunda passada trouxer notas novas, responda e aplique do mesmo jeito; não há terceira passada do editor.
- Entregue para o agente `verificador`: contexto limpo na primeira rodada; as rodadas seguintes retomam o mesmo
  agente com a lista do que mudou (skill `checagem`, "Rodadas e contexto"). Teto de duas rodadas; além disso, o dono
  decide.
- **Ordem do ensaio até o gate 4 (conferir antes de cada render).** Já houve vídeo que saiu sem trilha porque o
  passo ficou fora da lista (`ayanokoji-provocacao-epicteto`, 2026-11-04). A lista completa é:
  1. roteiro, `vp check`, verificador (até 2 rodadas), gate 2;
  2. `plano-de-imagens`, gate 3;
  3. **trilha: agente `diretor-musical` (skill `trilha`) escreve o `music.json`**, `vp music usar` e gate 3 de cada
     faixa. Todo ensaio longo leva trilha; sem ela só por decisão do dono, registrada no `outline.md`;
  4. voz, prévia, miniatura, descrição e créditos (com a linha da música), gate 4.
  Se o roteiro mudar depois do `music.json` (cena nova, ordem trocada, abertura refeita), o plano da trilha volta
  ao `diretor-musical` antes do próximo render: as âncoras são cenas e trechos da fala.
