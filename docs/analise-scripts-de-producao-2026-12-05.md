# Scripts criados dentro da produção: o que se repete e o que abstrair (2026-12-05)

Pedido do dono: documentar os scripts que nascem dentro dos episódios, apontar os duplicados e definir quais devem
virar abstração. **É uma proposta: nada foi movido, apagado ou refatorado.**

**Andamento (2026-12-05):** o dono aprovou guardar os scripts e começar pelo corte de Short. A etapa 0 está feita
(cópia em [`scripts/arquivo/`](../scripts/arquivo/README.md); os originais seguem no lugar). A1 vem em PR próprio.
As decisões 3 a 5 do §9 continuam abertas.

## 1. Como foi medido

Leitura estática, sem executar os scripts:

- **Arquivo idêntico:** mesmas linhas, sem contar comentários e linhas vazias.
- **Família:** arquivos com 60% ou mais de linhas em comum (`difflib`).
- **Função repetida:** mesmo nome em vários arquivos, com a semelhança medida pelo corpo. Nome igual com corpo
  diferente não conta como duplicata.
- Amostra lida por inteiro ou em trechos: um montador de Short cortado de duas famílias, `emendar.py`, `legendas.py`,
  `palavras.py`, e `render.py`, `ritmo.py` e `voz.py` de um Short 3D. O restante vem das medidas.

## 2. Panorama

| Onde | Scripts | Versionado |
|---|---|---|
| `data/episodes/` (28 episódios) | 75 (63 `.py`, 12 `.sh`), 12.302 linhas | **não** (a pasta está no `.gitignore`) |
| `renders/` (`.py`, `.js`, `.sh`) | a maior pilha: Shorts 3D, série da ilha, demos | sim, em boa parte |

Dos 63 `.py` de episódio, 20 importam o `app/`; 43 não importam nada dele. 19 chamam o `ffprobe` por conta própria.

## 3. Achados, do mais grave ao menos grave

1. **Os 75 scripts de episódio só existem nesta máquina.** Estão fora do Git, e vários vídeos publicados ou agendados
   dependem deles para serem refeitos.
2. **O método de criação é copiar o anterior.** Há docstring "Molde de idade-media-short-doenca/montar.py", a skill
   `short-flow` manda usar `historia-v1/montar.py` como molde, e a `short-3d` pede um `voz.py`, um `ritmo.py` e um
   `render.py` por Short sem apontar código comum. As cópias já divergiram.
3. **O pipeline é corrigido por substituição de texto.** Cinco scripts (os três `emendar.py`,
   `cem-reais/kit/montar_short.py` e `trilha_quadro.py`) trocam na saída do `music_mix` o limitador `0.89` (`FfmpegConstants.LIMITER`) por `0.84`, para
   chegar perto de −1,5 dBTP depois do AAC. Se a constante mudar, o `replace` deixa de agir sem avisar.
4. **A voz da cena é achada pelo arquivo mais recente.** Vários scripts usam `glob(...)[-1]` ordenado por data, com o
   provedor fixo no padrão (`chatterbox_modal` ou `azure_speech`). Uma tomada refeita ou copiada muda a escolha.
5. **Scripts dependem de coisas de fora.** 11 citam no código outro episódio, para ler ou escrever; os três `aquario-short-*` leem um
   `timing.json` em `~/projetos/motion-kit-aquario`; os renderizadores de lote assumem o `~/projetos/motion-kit` (ou
   um worktree dele).
6. **Dois atalhos passam por fora da governança.** `confeitaria-*/postiz-rascunho.sh` chama o `postiz` direto, sem o
   `vp postiz` e sem linha no `registro.jsonl` (`CLAUDE.md` §2.8). Criam rascunho, não publicam.
7. **A legenda queimada variou sem decisão registrada:** o estilo `Fala` aparece em `Inter SemiBold` 62 e 60,
   `Inter Display` 60 e `DejaVu Sans` 62, 64 e 78. Parte pode ser proposital; nada diz qual.

## 4. Inventário por família (`data/episodes/`)

| Família | Arq. | Linhas | Onde | Repetição medida |
|---|---|---|---|---|
| Short cortado de um longo | 11 (+ o do Flow) | ~1.700 | `aquario-short-{carro,etanol,paraguai}`, `academia-short-{conselhos,custo-ida}`, `idade-media-{inverno,ter-20-anos}`, `roma-antiga-ser-rico`, `idade-media-short-{comida,doenca}`, `nietzsche-short-camelo` | aquário: 3 **idênticos**; academia: 2 **idênticos**; `montar_short.py`: 3 a 96%; comida, doença e camelo: 76% |
| Vários Shorts de um longo | 5 | 1.062 | `ainda-nao-adulto`, `ser-bom-custa-caro`, `montaigne-antecipacao`, `vazio-de-ter-tudo`, `cem-reais` | mesma tarefa, leiautes diferentes |
| Montadores de lotes/planos do kit | 12 | 5.977 | `kit/montar_lotes.py`, `kit/montar.py`, `kit/gerar_planos.py`, `capivara/*.py` | baixa: entre os três `montar_lotes`, só `fala` e `titulo` (e `fila` em dois) são quase iguais |
| Emenda de lotes + voz + trilha | 4 | 375 | `*/kit/emendar.py` | 3 a 90% (mudam a lista de lotes, o número de cenas e o nome) |
| Legenda por frase | 5 | 287 | `*/kit/legendas*.py` | 3 a 88% |
| Palavras com tempo | 3 | 182 | `*/kit/palavras.py` | 2 a 98% (só o caminho no texto) |
| Linha do tempo do quadro/colagem | 2 | 397 | `cem-reais`, `e-se-bomba-atomica` | 66% |
| Efeitos, trilha e falas do cem-reais | 3 | 321 | `cem-reais/kit/` | um episódio só |
| Miniaturas | 10 | 866 | `*/miniatura/`, `kit/miniatura.py`, `shorts/miniaturas_shorts.py` | um par a 94%, outro a 60% |
| Folhas, provas, gancho, mapa | 5 | 320 | `kit/{folha,gancho,shorts,geo}.py` | baixa |
| Shell: filas, render de lotes, aprovação, rascunho | 12 | 294 | `*.sh` | descartáveis em sua maioria |
| Registro e folhas de imagem IA | 2 | 310 | `idade-media-ter-20-anos/imagens-ia/geracao/` | um episódio só |
| Piloto Flow | 1 (contado também na 1ª linha) | 196 | `flow-piloto-colheita` | — |

### Funções reescritas várias vezes (episódios; `duracao`, `legendas`, `juntar` e `lufs` contam também `renders/`)

| Função | Arquivos | Variantes | Semelhança |
|---|---|---|---|
| `escrever_ass` | 11 | 6 | 89% |
| `corpo` (recorte 9:16 do longo) | 11 | 6 | 87% |
| `ass_tempo` | 11 | 2 | 99% |
| `legendas` | 12 | 6 | 54% |
| `juntar` | 9 | 5 | 77% |
| `duracao` / `duracao_ms` | 15 | várias | o `app/media/probe.duration_ms` já faz isso |
| `lufs` | 8 | 3 | 84%; o `app/media/loudness.integrated_lufs` já faz isso |

## 5. Inventário em `renders/`

| Família | Cópias | Semelhança | Observação |
|---|---|---|---|
| Shorts 3D: `render.py` (`desenhar`, `mixar`, `rebobinar`) | 6 | 90% | `banco-vila-paes`, `causo-onca-teste`, `imposto-janelas`, `onca-na-choca`, `pagar-a-vista`, `roma-3d` |
| Shorts 3D: `voz.py` (com a série da ilha) | 9 | 75%; `aparar` e `nivelar` a 99% | `nivelar` contorna a falha do nivelador em fala curta (ADR 054) |
| Shorts 3D: `ritmo.py` | 7 | 83% | o que muda é a tabela de pausas e o `TEMPO` |
| Série da ilha: `render.py` | 8 | iguais salvo o caminho | 6 saem do `comum/montar.py`, a partir de `cap2/render.py` |
| Série da ilha: `cena.js` | 16 | 78% | 6 geradas por `montar.py` e 6 por `shorts/fazer.py` |
| `onca-na-choca`: `cena-*.js`, `estilos-v*.js`, `personagens-antes-*.js` | 10 antigas | 79% a 94% com a atual | versões antigas guardadas como arquivo; o Git já faz isso |
| `demo/medir.sh` dos Shorts técnicos | 7 | 60% a 74% | cada demo mede uma coisa: repetição aceitável |
| `palavras.py` (cache e HashMap) | 2 | **idênticos** | cabe no comando de palavras (A4) |
| `arte-3d/info.py` e `cena1/info.py` | 2 | **idênticos** | teste encerrado |

Nas cenas 3D escritas à mão, a repetição é pequena (só `hash` e `lerp` aparecem em três pastas): **a cena é conteúdo**.

## 6. O que abstrair, com a definição

Regra proposta para separar: **o que muda por vídeo vira arquivo de dados; o que se repete vira comando em `app/`**
(portas, limite de 200/50 linhas e testes, como no resto). Prioridade pela repetição e pelo risco.

| # | Abstração | Entrada (dados) | Onde ficaria | Substitui |
|---|---|---|---|---|
| A1 | **`vp short cortar <id>`**: Short vertical a partir de um longo | `corte.json` com esquema | `app/pipeline/short/`, `app/render/` | 11 montadores e parte dos 5 de vários Shorts |
| A2 | **Legenda ASS vertical** (tempo, estilos nomeados, cores `{A}`/`{B}`, quebra e junção de blocos) | preset de estilo | `app/media/` | `escrever_ass`, `ass_tempo`, `partes`, `tela` |
| A3 | **`vp subs <id>`** (hoje "não implementado") | `scenes.json` + voz | `app/pipeline/production/` | `legendas*.py`; a conta (ADR 021) já está em `app/media/captions.py` |
| A4 | **Palavras com tempo** (`vp voice <id> --palavras`) | voz por cena | `app/pipeline/voice/` sobre `app/media/word_captions.py` | `palavras.py` de episódios e de Shorts |
| A5 | **Emenda de lotes** (`vp render <id> --emendar`) | lista de lotes, `music.json` | `app/pipeline/production/` | 4 `emendar.py`, `trilha_quadro.py`, 3 `renderizar_lotes.sh` |
| A6 | **Kit do Short 3D** (`vp short3d voz\|ritmo\|quadros\|video\|audio`) | `roteiro3d.json` + `cena.js` | `app/render/` e `app/pipeline/short/` | 22 cópias de `render.py`, `voz.py` e `ritmo.py` |
| A7 | Peças de miniatura (palavra, fonte que cabe, vinheta, salvar) | leiaute segue por vídeo | `app/media/` | trechos dos 10 scripts |

Duas correções de base, pequenas, que as abstrações pressupõem:

- **`wav_da_cena(episódio, cena)`** único, lendo o estado da voz em vez do arquivo mais novo (achado 4).
- **Limitador como parâmetro do `music_mix`** (achado 3). Vale decidir se o próprio pipeline passa a usar `0.84`.
- O ganho direto para fala curta (hoje 9 cópias de `nivelar`) entra em `app/media/voice_level.py`, com emenda da ADR 054.

### A1 em detalhe: o contrato do `corte.json`

Hoje o arquivo existe em 17 pastas com quatro formatos de chaves (`pergunta` e `pergunta_tela`, `fecho` e
`fecho_tela`). Proposta de formato único:

```json
{
  "versao": 1,
  "longo": "roma-antiga-ser-rico",
  "trecho": {"cenas": ["S03", "S04"]},
  "fonte": "final",
  "leiaute": "desfocado",
  "pergunta_tela": "…",
  "fecho_tela": "…",
  "cor_destaque": "#d9a441",
  "legenda": {"estilo": "padrao", "algarismos": [["trinta dias", "30 dias"]]},
  "satisfatorio": null,
  "saida": "short-x-pt.mp4"
}
```

- `trecho` aceita `cenas` (tempos lidos do `episode.json` do longo) ou `inicio` e `fim` em segundos.
- `leiaute`: `desfocado`, `faixa`, `dividida` ou `titulo_fixo`, os quatro que apareceram.
- `fonte`: `final` exige o gate 4 do longo; `preview` só com o motivo escrito (foi o caso de Roma).
- Regras que o comando passa a cobrar: longo só leitura, abertura e fecho com o personagem (`CLAUDE.md` §4),
  legenda na área segura (`docs/forma-do-short.md`), e nunca sobrescrever a saída.

## 7. O que **não** abstrair

- **Montadores de lotes do kit** (quase 6 mil linhas): são direção de arte escrita em código. Só `fala`, `titulo` e
  `fila` justificam um módulo comum, e apenas quando o próximo episódio usar o mesmo estilo.
- **`cena.js` dos Shorts 3D** e as demos dos Shorts técnicos.
- **`aprovar-ativos.sh`**: aprovação é decisão humana; no máximo o `vp approve` aceitar uma lista que o dono leu.
- **Filas `rodada*.sh`**: descartáveis; o caminho é o `vp imagens` (PR #242). `registrar.py` já tem substituto
  planejado (`vp assets gerada`) e `folhas_gate3.py` cabe no `vp gallery` (não implementado).

## 8. Ordem proposta (um PR por etapa)

0. Guardar os scripts de episódio no Git, como estão, numa pasta de arquivo fora do lint.
1. `wav_da_cena`, limitador como parâmetro e A2.
2. A1, provado refazendo um Short já publicado de cada leiaute e comparando quadros e áudio.
3. A3 e A4.
4. A5.
5. A6 e o ganho para fala curta.
6. A7, se ainda fizer falta.

Para não voltar a acumular, uma regra no `CLAUDE.md` e nas skills `short-3d` e `short-flow`: **usar o comando; script
novo só quando não houver; na segunda cópia, vira comando.**

## 9. Decisões do dono

1. **Guardar os scripts de episódio?** Recomendação: sim, uma cópia em `scripts/arquivo/episodios/<id>/`, excluída do
   lint. O repositório é público: conferir ids de canal antes.
2. **Começar por A1?** Recomendação: sim, é a família maior e a que mais divergiu.
3. **Qual estilo de legenda vertical é o padrão?** Recomendação: `Inter SemiBold` 62, o mais usado.
4. **`postiz-rascunho.sh`:** recomendação: aposentar os dois e usar o `vp postiz`.
5. **Versões antigas em `onca-na-choca/`:** candidatas a remover, só com a sua autorização.
