# Partitura do episódio

Parte da skill `roteiro-explicativo`. "Item N", "Método" e "Fechamento" são do `SKILL.md`.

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
