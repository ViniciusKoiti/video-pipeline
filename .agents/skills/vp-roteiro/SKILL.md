---
name: vp-roteiro
description: >
  Escreva ou revise outline.md e scenes.json de um episódio a partir de fichas
  aprovadas e do objetivo do dono, com narração e planos rastreáveis. Use na etapa
  de roteiro; não pesquisa fatos, produz voz, renderiza ou aprova gates.
---

# Roteiro que entrega a promessa

Leia [CLAUDE.md](../../../CLAUDE.md), `pauta.md`, `facts.json`, `sources.json` e a decisão
do gate 1 (`.venv/bin/vp status <id>`). Só escreva `outline.md` e `scenes.json` em
`data/episodes/<id>/`. Verifique gate `script` e status das cenas; não sobrescreva
conteúdo aprovado, entregue proposta separada. Sem fichas aprovadas, exponha a pendência
antes de fechar o roteiro.

Use `ScenesManifest` e `Objective` em [schemas.py](../../../app/pipeline/schemas.py).
O dono define tipos e tese. Preserve ordem; notícia requer `event_date`, explicação
requer `question`, opinião requer `thesis` e `thesis_by`. Não transforme opinião em
número ou fato na tela. Se faltarem definições ou evidência para a promessa, devolva
a lacuna ao dono; não troque o objetivo para aproveitar fichas disponíveis.
`Funnel` traz o estágio do dono, a `cta` dita na última cena com as mesmas palavras e,
só no fundo, a `offer`. Uma chamada só; forma por estágio em
[roteiro-explicativo](../../../.claude/skills/roteiro-explicativo/SKILL.md) e
[ADR 026](../../../docs/decisions/026-estagio-do-funil.md).

Para explainer, siga [roteiro-explicativo](../../../.claude/skills/roteiro-explicativo/SKILL.md);
carregue [planos](../../../.claude/skills/roteiro-explicativo/planos.md) só quando escolher
tipos/campos. Para "como era ser X" (ADR 055, `"fiction": true`), siga
[roteiro-ficcao-historica](../../../.claude/skills/roteiro-ficcao-historica/SKILL.md).
Para documentário, use contratos e fixtures de formato em
`tests/fixtures/episodes/pilot-example/`; não transplante tipos incompatíveis.

Abra com pergunta, tensão ou consequência sustentada; desenvolva a resposta em cenas
que acrescentem evidência ou mecanismo e feche cumprindo a promessa. Registre no
outline a função de cada bloco e as fichas usadas. Títulos e legendas não prometem
mais que o vídeo entrega. Não force "você" sem ficha de impacto comprovado.

Regras do dono de 2026-12-09, com o detalhe em `roteiro-explicativo` ("Retenção e
público", item 3 do método e "Objetivo do vídeo"):

- **Para quem:** uma linha no outline, depois do objetivo, com uma pessoa e uma
  situação concreta. É critério de corte, nunca fato sobre quem assiste; o dono
  confirma no gate 2.
- **Ligações:** a tabela das pontes diz o tipo de cada uma: `só que` (obstáculo, com
  o id da ficha), `por isso` (consequência que a ficha sustenta) ou `e` (soma). Bloco
  só de `e` é lista: ache o "só que" nas fichas ou corte. Sem ficha não há obstáculo,
  e o atrito não tem posição nem cadência obrigatória.
- **Onde a pergunta fecha:** em `explicar`, registre a cena que responde a cada
  metade da `question`. Fechar cedo não é erro se a outra metade ou um gancho plantado
  segue aberto; depois da última resposta cabem só a pausa de aviso, o fecho e o funil.
- **Obstáculo dito cedo** (a promessa diz também o que atrapalha, até 0:30 ou ~1:15)
  é hipótese de teste, não regra: use só como a mudança declarada dos 2 minutos
  iniciais, uma por vídeo.
- **Ficção histórica:** só vale a ligação, sem id de ficha: a virada de cada bloco é um
  "só que" da vida no degrau, em forma geral.

Ao revisar um roteiro, as notas seguem
[edicao-de-roteiro](../../../.claude/skills/edicao-de-roteiro/SKILL.md) e, com só o
outline pronto, [MONTAGEM](../../../.claude/skills/edicao-de-roteiro/MONTAGEM.md).

Com radar, registre no outline os padrões relevantes seguidos ou desvios justificados;
`hint` continua hipótese. Registre também uma hipótese de forma (característica, medida
`measure`, corte, resultado pendente); a medida do YouTube é curtidas por visualização,
não compartilhamento, e corte nulo é sem base. Faça planos ancorados na narração, com claims inclusive para
dados, relações e texto na tela. Vertical aceita apenas os tipos do schema.
Não estime `duration_ms` no JSON: timing final vem dos WAVs reais. A duração estimada
pertence ao relatório/outline. Só `<short pause>` é marca de pausa válida.

Passe [humanizer-narracao](../../../.claude/skills/humanizer-narracao/SKILL.md) para
melhorar oralidade preservando força, escopo e atribuição. Execute `.venv/bin/vp check <id>`
após a última edição. Entregue pergunta, promessa, gancho, duração estimada, lacunas e
alertas. Encaminhe a versão final para `$vp-checagem`; não registre aprovação do gate 2.
