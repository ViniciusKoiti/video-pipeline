# 061 — Relógio de retenção no roteiro: promessa, gancho de retomada e pausa de aviso

- **Status:** aceito pelo dono em 2026-11-16 ("vamos alterar para seguir esse padrão"), como teste. Os limites
  podem mudar com as leituras do D7 e do D28.
- **Data:** 2026-11-16
- **Pedido do dono:** os pontos levantados no `vazio-de-ter-tudo` (publicado em 15/11): "a promessa central só fecha
  em 00:00:31", "a virada prática só começa em 00:04:18" e "antecipar uma prévia da virada ou um micro-gancho forte
  logo após o bloco do CVV".
- **Relaciona-se com:** ADR 019 (objetivo e promessa), ADR 022 (entrega por cena), ADR 031 (molde e partitura),
  ADR 052 (estado da voz por cena); `docs/pesquisa/retencao-idade-media-2026-11-14.md`,
  `docs/pesquisa/retencao-vidiq-2026-12-02.md` (emenda de 2026-12-02).

## Contexto

As curvas dos dois melhores longos mostram cerca de 40% saindo nos primeiros 30 s, cerca de 60% até os 2 min, e as
pessoas ficando uns 3 min em qualquer duração. No `vazio-de-ter-tudo`, pela voz real: a pergunta S04 termina em
0:34, o aviso do CVV ocupa S20–S21 (2:37–3:00), a cena seguinte abre outro bloco ("A anestesia", 3:00) e a primeira
virada (S41) entra em 5:24. Nada no código sabia que cena fecha a promessa, que cena retoma a atenção ou que cena é
um aviso; o relógio do `vp check` só estimava a duração total, e errava: 7,2 min estimados para 7:47 reais.

## Decisão

1. **Campo `beat` na cena** (opcional): `promise` (a cena que fecha a promessa), `rehook` (gancho de retomada:
   antecipação forte ou pergunta nova), `turn` (virada para a parte prática) e `pause` (aviso: CVV, saúde). O
   roteirista marca; o campo não muda voz, tela nem render. `delivery` continua dizendo só como a voz entrega.
2. **O relógio do `vp check`** (`app/pipeline/retention_clock.py`), só em vídeo de 4 min ou mais:
   - a cena `promise` termina até 0:30;
   - uma cena `rehook` ou `turn` toca a janela de 2:00 a 3:00;
   - depois de uma cena `pause` (ou de uma sequência delas), a seguinte é `rehook` ou `turn`;
   - roteiro longo sem nenhum `beat` pede as marcas.

   Tudo isso sai como ponto de `atenção` para o gate 2, não como erro: a regra é um teste. Cena que fala do CVV
   sem `beat: pause` gera alerta.
3. **Tempo real quando existe.** Com a voz de todas as cenas pronta no `manifest.json`, o relógio usa a duração dos
   WAVs (`app/pipeline/voice_timeline.py`, medida pelo `ffprobe` na linha de comando); antes, estima pelo texto. A
   linha diz qual: "voz real" ou "estimado". Rodar o `vp check` de novo depois do `vp voice` confere o relógio que
   vai ao ar.
4. **Skills.** `roteiro-explicativo` marca as cenas e escreve para o relógio; `edicao-de-roteiro` lê as linhas
   "relógio" e transforma o que falhar em nota `ABERTURA` ou `TENSÃO`. "Promessa mais cedo segura mais" sai da lista
   do que não se usa como regra: o alvo de 0:30 é regra do dono, mesmo sem prova nas curvas.

## Consequências

- `app/pipeline/models/scene.py` (`beat`), `app/pipeline/models/_schemas_types.py` (`Beat`),
  `app/pipeline/retention_clock.py`, `app/pipeline/voice_timeline.py`,
  `app/pipeline/constants/retention_clock_constants.py`; `tests/test_retention_clock.py`.
- A forma do roteiro sai de `check.py` para `app/pipeline/script_form.py` (objetivo em
  `app/pipeline/objective_check.py`), pelo gate de tamanho; o `check_episode` recebe `measure`.
- Roteiros antigos continuam válidos; os longos sem `beat` passam a ter um ponto de atenção.
- Limites em `RetentionClockConstants`: mudar a janela é mudar a constante e esta ADR.

## Emenda de 2026-12-02: roteiro do vídeo e imagem nos primeiros 75 s

- **Pedido do dono:** ler os longos com o vidIQ e levar para todos os roteiros o que for barato e sem risco. A
  evidência está em `docs/pesquisa/retencao-vidiq-2026-12-02.md`: de 48% a 80% da perda (mediana ~63%) cai nos
  primeiros 10% do vídeo, e a promessa até 0:30 já saía a tempo em 7 de 11 episódios sem separar bom de ruim.
- **Regras novas, só em ensaio longo** (ficção histórica, ADR 055, e Shorts ficam de fora: não há dado deles):
  1. **Roteiro do vídeo em uma frase.** Até ~1:45 não se enumeram as partes ("vou passar por três partes") nem se
     dá spoiler em bloco. A promessa de recompensa, em uma frase, fica. A pausa de aviso obrigatória (CVV, saúde)
     fica e não conta como roteiro.
  2. **Imagem que ilustra a fala nos primeiros 75 s.** Cada plano mostra o que a frase diz naquele momento; B-roll
     genérico que não ilustra a frase é trocado por imagem do que ela fala, dentro do teto de 12 imagens geradas
     por episódio (CLAUDE.md §6).
  3. A promessa até 0:30 segue como está.
- **Força da regra:** teste, como o relógio. Nas duas novas a evidência é fraca (bloco de roteiro × perda entre 30 e
  75 s em 8 vídeos; stock genérico × perda, rho +0,64 com n=7), então saem como ponto de `atenção` para o gate 2 e
  nunca como erro. Reavaliar com as leituras de 4 a 5 vídeos feitos com as regras.
- **Fora das regras:** abrir com cena concreta, cortar recap e contexto, evitar definição abstrata antes de 2:00 e
  atalho no comentário fixado são sugestão do `edicao-de-roteiro` por episódio. Ritmo de corte não tem apoio nos
  dados e não é recomendação.
- **Skills:** `roteiro-explicativo` e `edicao-de-roteiro` (regra 1), `plano-de-imagens` e `critica-episodio`
  (regra 2). O `vp check` ainda não confere nenhuma das duas; conferir o bloco de roteiro pelo texto é trabalho
  futuro e, se vier, entra como `atenção` em `retention_clock`.
