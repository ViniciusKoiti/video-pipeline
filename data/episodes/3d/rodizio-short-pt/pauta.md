# Pauta: rodizio-short-pt (Short 3D, Cena e Economia)

> **Atualização de 2026-12-06 (v3):** a pedido do dono, o Short ficou simples: ~47 s, sem número e sem fonte na tela, uma ideia só
> ("engenharia de cardápio" + "venda adicional"), dita como exemplo ilustrativo de dono. O que está abaixo (60–75 s, conta com
> números) é a pauta original; os números ficam como lastro em `fontes.md`, `entradas.json` e `conta.py`. Vale `storyboard.md`.

Ideia **E04** do banco (`docs/pesquisa/banco-de-ideias-cena-e-economia.md`): "Quanto custa para o restaurante cada
cliente do rodízio?". Escolhida pelo dono em 2026-12-06, depois de ele ver a forma de um canal de Shorts 3D de
"como lucrar com X" (análise de 2026-12-06: 3D low-poly, narração contínua, etiquetas de dinheiro sobre os objetos,
conta que fecha no fim). Sem parecer do `validador-de-tema` ainda. A demanda do banco foi medida em vídeo longo
(referência do nicho: 545 mil views, 12,7× a mediana do canal dela); que valha para Short é hipótese.

**Nada neste arquivo é fato.** Todo número e toda afirmação de como o rodízio ganha dinheiro vêm de fonte lida
depois (passo 1 da skill `short-3d`); aqui estão as perguntas e a forma.

## Público e promessa

- **Público (hipótese, o dono confirma):** o adulto que já foi a um rodízio e achou que "comeu mais do que pagou".
- **Promessa:** em ~70 s, a conta que mostra o que sobra para a casa em cada cliente, e por que o preço fixo
  funciona para ela.
- **Objetivo:** `explicar` (ADR 019). Funil `topo`. Um pedido só, no fim: a pergunta dos comentários (ADR 026).
- **Lição em uma frase (a fechar com os dados):** a regra de bolso que o espectador leva. Fica em branco até a
  conta rodar.

## Tipo de rodízio (decisão, com padrão)

Padrão: **rodízio de carnes (churrascaria)**. A conta é a mais simples de mostrar: quilos por pessoa × preço do
quilo, contra o que a pessoa paga. Salão, espeto e balança são peças simples em 3D. Alternativas: pizza, sushi
(a referência do nicho já fez os três, então a diferença tem de vir da forma). Se o dono preferir outro, só a
lista de perguntas abaixo muda de números.

## O que as fontes precisam responder

1. Preço médio do rodízio de carnes no Brasil e a data da coleta.
2. Quanto um cliente come em média e quanto come quem "come muito" (gramas por pessoa, fonte do setor ou estudo).
3. Custo da carne por quilo para o restaurante, por corte, e o peso de cada corte no que é servido.
4. Que fatia do preço é carne e que fatia é o resto: bebida, sobremesa, acompanhamento, equipe, aluguel, imposto.
5. O que o restaurante faz para o custo não explodir (ordem dos cortes, buffet, bebida cobrada à parte), com fonte
   de quem opera ou estuda, não opinião.
6. O que acontece com a média quando um cliente come o dobro: a conta do "quem paga o prato de quem come muito".
7. Quanto desperdício há e quem o paga (se a fonte tiver o número; senão, fica de fora).

Fonte primária lida, URL no storyboard. Quem não responder vira hipótese declarada no rodapé. Empresa citada pelo
nome pede ficha (E04 não pede marca: usar "uma churrascaria", sem nome).

## A conta (script `conta.py`, nunca de cabeça)

Entradas: preço do rodízio (1), gramas por cliente comum e por cliente que come muito (2), custo por quilo (3),
fatia da carne e do resto (4). Saídas na tela, no máximo **três números**: o que o cliente paga, o que a carne
custa para a casa, o que sobra. Cenário de "quem come o dobro" mostrado com o mesmo cálculo. Conferir vigência do
dado (preço de carne muda) e dizer a data no rodapé. A conta é um exemplo com hipótese declarada, nunca
recomendação (regra do `short-3d`).

## Forma (`docs/forma-do-short.md`)

- **Primeiro quadro claro:** salão iluminado, a mesa cheia, o espeto chegando. Sem cartão de pergunta.
- **Conflito até ~5 s:** a pergunta concreta (por que a casa não quebra se você come até não aguentar?), antes da
  premissa.
- **Ritmo:** 2,6 a 3,3 palavras por segundo, ~110 palavras para ~40 s; para ~70 s, cerca de 190 palavras. Mais
  longo que os Shorts 3D anteriores (38 a 43 s): o render pesa mais, então a duração é decisão do dono.
- **Legenda:** blocos de até 3 palavras com a palavra falada destacada (item 5), acima de y=1420 (item 6).
- **Etiquetas flutuantes** presas aos objetos com o valor ("R$ …", o gasto), ideia vinda da análise do canal de
  referência; reaproveita `projetar` e `legenda` das cenas atuais. Decoração nova sempre com o texto da conta.
- **Trilha baixa** (item 4), fim na última palavra (item 9), ressalva no rodapé (item 7).
- **Fecho:** pergunta para os comentários, com os dois lados (item 8), por exemplo quem come mais que a média.

## Peças e cenário 3D

- Base: a cena do `pagar-a-vista/short-v1` (a referência atual), copiada e adaptada, não reescrita.
- **Novas:** salão com mesas, espeto, balança, multidão com instâncias (`InstancedMesh`) e contador de dinheiro.
- Elenco de figuras: o já usado nos Shorts 3D (Kenney, CC0). **Não copiar** o personagem de outro canal.
- Voz: Caio no Azure pt-BR, só com pedido do dono na sessão (`CLAUDE.md` §8); avisar voz sintética na descrição.

## Riscos

- Dado do setor pode ser fraco ou desatualizado: nesse caso, o Short vira "exemplo com hipótese declarada".
- Duração de ~70 s, não validada no canal: o painel de 7 e 28 dias compara com os Shorts de ~40 s.
- Humor regional e "você" como protagonista: "você" só como pergunta ou hipótese (item 1 da forma).

## Próximos passos

1. O dono confirma o tipo (padrão: churrasco) e a duração (padrão: 60 a 75 s).
2. Parecer do `validador-de-tema` (opcional, o dono decide).
3. Fontes lidas, `conta.py` e a lição em uma frase.
4. `storyboard.md` com a tabela `# | tempo | fala | tela | contador | som`, e a validação do dono antes de voz e render.
