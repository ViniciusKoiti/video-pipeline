# Como pedir um plano 3D — pedido por camadas

Cada camada do pedido vira um bloco do JSON do plano (como em `plano-truque-militar.json`), então o que não for dito
no pedido eu preciso inventar. A ordem abaixo vai do que mais muda o resultado para o que menos muda.

## As camadas

| # | Camada | O que dizer | Se faltar |
| :-- | :--- | :--- | :--- |
| 1 | **Fala** | A frase do roteiro que o plano ilustra (ou o id da cena) e o que a pessoa precisa entender ao ver | Faço um plano bonito que não explica nada |
| 2 | **Dados e rótulos** | Cada número e texto na tela, com a ficha (`F12`) ou "exemplo" | Texto sem ficha não entra; fica só o nome das coisas |
| 3 | **Objetos** | O que aparece, quantos e a relação entre eles (empilhado, lado a lado, dentro de) | Escolho a metáfora por conta própria |
| 4 | **Animação** | O que se mexe, em que ordem e em que palavra da fala cada coisa acontece | Tudo entra de uma vez, sem ligação com a voz |
| 5 | **Câmera** | Enquadramento inicial e final, e o movimento (parada, aproxima, gira) | Câmera parada de frente |
| 6 | **Cenário** | Fundo e chão: vazio escuro, grade, mesa, quadro parado iluminado | Vazio escuro |
| 7 | **Material** | Família: vidro de raio-x, emissão pura ou fosco com luz; cores e o que fica em destaque | Vidro azul com o destaque em âmbar |
| 8 | **Saída** | Formato (9:16 ou 16:9), duração, e se quero só quadros de conferência ou o vídeo | 9:16, quadros de conferência primeiro |

Duas regras que economizam ida e volta:

- **Peça sempre os quadros antes do vídeo.** Três quadros (início, meio, fim) saem em segundos; o vídeo custa cerca
  de 7 s por quadro. O erro de enquadramento aparece no quadro parado.
- **Um plano, uma ideia.** Se a fala tem duas ideias, são dois planos.

## Molde para copiar

```
Plano 3D para <episódio>, cena <id>.
1. Fala: "<frase do roteiro>". Quem vê precisa entender que <ideia em uma linha>.
2. Dados e rótulos: <texto 1> (ficha <id>), <texto 2> (ficha <id>). Nada além disso na tela.
3. Objetos: <o que aparece, quantos, como se arrumam>.
4. Animação: <passo 1> em "<palavra da fala>"; <passo 2> em "<palavra>"; termina com <estado final>.
5. Câmera: começa em <enquadramento>, termina em <enquadramento>, movimento <tipo>.
6. Cenário: <fundo e chão>.
7. Material: <família>; destaque em <cor> para <o que importa>.
8. Saída: <formato>, <duração ou "a da voz">. Quero os quadros de conferência antes do vídeo.
```

## Exemplo de economia: "de cada R$ 100, quanto sobra?"

Quadro de referência: `exemplos/moedas.png` (rascunho feito por `exemplos.py --exemplo moedas`; os grupos e as
proporções são de exemplo, por isso o aviso na tela).

```
Plano 3D para <episódio do Cena e Economia>, cena S07.
1. Fala: "De cada cem reais que entram no caixa, a maior parte sai antes de virar lucro."
   Quem vê precisa entender que o lucro é a fatia pequena do topo.
2. Dados e rótulos: "DE CADA R$ 100" no alto; INSUMOS 40 (F12), SALÁRIOS 30 (F13), ALUGUEL 20 (F14),
   LUCRO 10 (F15). Fonte no rodapé. Nada além disso na tela.
3. Objetos: uma pilha de 20 moedas, cada moeda vale R$ 5, em quatro grupos na ordem acima, de baixo para cima.
4. Animação: a pilha inteira desce de uma vez em "cem reais"; os grupos se separam um a um, de baixo para cima,
   em "insumos", "salários", "aluguel"; o rótulo de cada grupo entra junto; em "lucro" as duas moedas do topo
   sobem um pouco e acendem. Termina com os quatro grupos separados e só o lucro aceso.
5. Câmera: começa enquadrando a pilha inteira, de três quartos; termina mais perto do topo. Aproxima devagar.
6. Cenário: vazio escuro, sem chão.
7. Material: moedas em vidro, uma cor fria por grupo de custo; destaque em âmbar para o lucro.
8. Saída: 9:16, duração da voz da S07. Quero os quadros de conferência antes do vídeo.
```

Como esse pedido vira as camadas do plano:

| Camada | No JSON do plano |
| :--- | :--- |
| Fala | `nota` (a frase e a cena de origem) e a duração total em `quadros` |
| Dados e rótulos | `grupos[].rotulo`, `grupos[].valor`, `grupos[].ficha`, `titulo`, `rodape` |
| Objetos | `grupos[].moedas` e a ordem da lista |
| Animação | `grupos[].entra` e `grupos[].sai` (quadros tirados do tempo da palavra no WAV), `destaque` |
| Câmera | `camera.de`, `camera.ate`, `camera.alvo_de`, `camera.alvo_ate` |
| Cenário | `cenario` (`"vazio"`, `"grade"` ou o arquivo do quadro parado) |
| Material | `grupos[].cor`, `destaque.cor` |
| Saída | `formato`, `fps`, e o `--quadro N` para a conferência |

## Outros planos de economia que cabem no mesmo molde

- **Barras que sobem** (`exemplos/barras.png`): comparar valores no tempo ou entre países.
- **Vista explodida** (`exemplos/celular.png`): do que é feito um preço ou um produto, camada a camada.
- **Mostrador** (`exemplos/relogio.png`): quanto do dia ou do mês de trabalho paga cada coisa.
- **Frente que percorre** (o do truque militar): o caminho do dinheiro por etapas, com o que já passou em outra cor.

## O que continua valendo

- Número na tela só com ficha; sem ficha, o plano nomeia e não quantifica.
- No Cena e Economia a decisão do dono é animação com peças do kit e a capivara narrando; plano 3D é uma família
  visual nova e precisa do aceite dele antes de entrar num episódio.
- Render só com pedido do dono, com a sonda de CPU antes.
