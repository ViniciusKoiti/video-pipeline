# ROMA EM 3D: dois Shorts (storyboard v1, 02/12)

Dois Shorts 9:16 em 3D low-poly no three.js (CPU local), voz do Caio (Azure) e SFX Kit CC0, método de
`renders/pagar-a-vista/short-v1/` (copiar a pasta, não reescrever). **Nada de voz, cena nem render ainda.** Cada um tem ~40 s
e ~95 palavras (os tempos reais saem da voz). São histórias novas em formato 3D, não cortes do longo.

## Elementos fixos (os dois)

- **Cenário:** rua de Roma com a fachada de uma casa rica (porta alta, átrio ao fundo), tons de barro e pedra, luz fria antes
  do sol. Mesmos bonecos low-poly de toga e túnica creme; o "você" é o jovem de uns 20 anos do longo.
- **Rodapé pequeno:** "RECONSTRUÇÃO · ROMA, CERCA DE 100 D.C." (o longo declara a reconstrução na S02).
- **Legenda por palavra** no terço de baixo. Sem inscrição legível, sem posto (toga lisa, sem faixa), sem imperador, sem nome.
- **Não mostrar** (decisão do dono e `outline.md`): castigo, corrente, marca, sangue, doença, rosto de quem sofre.
- Fato só do que o `scenes.json` do longo já diz (formato de ficção histórica, ADR 055); nenhuma data, número ou lei nova.
- **Voz sintética:** avisar na descrição e no Studio. Ativos 3D só com licença registrada (Kenney CC0 ou peças próprias, com
  `FONTES.md` e `SHA256SUMS`); personagens e casa a modelar em primitivas, como no `pagar-a-vista`.

## Short 1. DUAS FILAS (fonte: S01, S04, S05, S33–S35 do longo)

**Lição:** um rico de Roma tinha duas filas, a que esperava na porta dele e a porta onde ele esperava.

| # | Tempo | Fala | Tela | Som |
|---|---|---|---|---|
| 1 | 0–4 s | "Em Roma, por volta do ano cem, até um homem rico esperava numa fila." | Primeiro quadro: a porta aberta ao amanhecer, uma fila de togas na rua, e um homem de toga entre eles, de costas | gongo grave, passos |
| 2 | 4–10 s | "Antes do sol, uma fila de homens de toga espera na porta da casa dele. Cada um pede um favor, um empréstimo ou um convite para jantar." | Câmera recua pela fila; sobre cada cabeça aparece um pictograma (favor, moeda, convite) | pops |
| 3 | 10–15 s | "E sai com um pequeno presente, comida ou algumas moedas, e volta amanhã." | Cada homem sai com uma cestinha ou um saquinho; a fila se refaz | moedas |
| 4 | 15–21 s | "Mas esse mesmo homem, de toga, espera na porta de alguém mais poderoso." | Corte: o dono da casa de toga, de costas, numa fila diante de uma porta maior; a câmera sobe e mostra as duas filas em espelho | sting |
| 5 | 21–28 s | "O dinheiro dele não segura o fogo da casa vizinha, nem o Tibre quando sobe, nem a febre." | Três mini-cenas em 3D no horizonte da rua, lado a lado (casa vizinha com fogo estilizado, água subindo, janela quente); o saco de moedas no centro não faz nada | fogo, água |
| 6 | 28–34 s | "E também não segura um poderoso que, um dia, deixa de gostar dele. Quem cai em desgraça pode perder a casa e as terras." | A porta maior fecha devagar na cara dele; a fila atrás dele vira cinza; a casa e as terras (miniaturas) apagam | porta, silêncio |
| 7 | 34–40 s | "Quando a casa for sua, serão duas filas: a que espera na sua porta e a porta onde você vai esperar. A casa inteira está no canal." | Câmera sobe até a vista das duas portas, uma em cima da outra; cartão final com o nome do canal | brilho |

**Palavras:** ~118 nas falas acima; precisa cortar para ~95 (tirar "empréstimo ou um convite" e a frase das terras) na hora do
`voz.py`. A fala 4 reaproveita a S04 ("de toga, esperando ser chamado por alguém mais poderoso"). O fecho (um pedido só) é o
`invite`: "A casa inteira está no canal."

## Short 2. O NOME NO OUVIDO (fonte: S07, S08, S09, S12 do longo)

**Lição:** o homem sai achando que você lembrou dele; quem lembrou foi uma voz baixa. O Short abre a pergunta e o longo responde.

| # | Tempo | Fala | Tela | Som |
|---|---|---|---|---|
| 1 | 0–4 s | "Todo homem dessa fila sai achando que você lembrou dele." | Primeiro quadro: close no velho de toga gasta diante do jovem; uma sombra de alguém fica um passo atrás do jovem | passos, tecido |
| 2 | 4–11 s | "Antes de cada um abrir a boca, uma voz baixa diz o nome dele no seu ouvido." | Câmera nos ombros do jovem; um balão de som sobe do vulto atrás dele até o ouvido, com um pictograma de pessoa por homem da fila | sussurro (SFX), pops |
| 3 | 11–18 s | "O primeiro é um velho que já esperava na porta do seu avô. Ele pede dinheiro emprestado para o casamento da filha." | Velho dá um passo à frente, pictograma de anel e de moedas | moedas |
| 4 | 18–25 s | "Você ainda não pode dizer sim a ninguém. Diz que o seu pai vai ver, e o velho agradece como quem já sabia." | O jovem de mãos abertas, a cadeira do pai vazia ao fundo; o velho se curva | pop, respiro |
| 5 | 25–32 s | "A voz continua no seu ouvido, e só agora você repara em quem fala." | Câmera gira devagar para trás do jovem, **sem mostrar o rosto**: só uma sombra comprida no chão e o contorno do vulto de pé, meio passo atrás | sting |
| 6 | 32–40 s | "Está de pé desde antes do sol e não sentou nem uma vez. Quem é? A resposta está no canal." | O vulto fica parado, a fila ao fundo some; cartão final | brilho |

**Palavras:** ~110; cortar para ~95 na hora do `voz.py` (tirar a frase do velho do casamento ou a da cadeira). O Short **não**
revela que a voz é um escravizado: é a S12 do longo e fica como gancho. Se você preferir o corte direto do trecho (corte D da
`shorts-pauta.md`), este Short 3D vira só o gancho.

## Duas decisões para você

1. Os dois Shorts, só o 1 ou só o 2? Recomendo começar pelo 1 (usa só desenhos e cenas já ditas, e o fecho é o mais forte).
2. O Short 2 deixa a voz sem rosto e sem nome, como gancho para o longo. Pode ficar assim?

## Do storyboard ao render (custo e ordem)

Pasta de trabalho `renders/roma-3d/short-v1/` copiada de `renders/pagar-a-vista/short-v1/`. Passos: `voz.py` (Azure, só com
seu OK), `ritmo.py`, `cena.js`, quadros de teste, render (`cpu_probe()` ≤ 0,3 s; ~17–30 min por Short, depois dos renders do
longo), conferência de loudness e folha de contato. Nunca aprovo, agendo ou publico.
