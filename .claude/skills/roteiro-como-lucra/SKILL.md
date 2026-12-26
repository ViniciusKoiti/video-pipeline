---
name: roteiro-como-lucra
description: Roteiro de Short "como lucra" (de onde vem o dinheiro de um negócio, como rodízio, posto ou loja de carro usado), da ideia do banco ao storyboard com falas, telas e lição. Use antes da skill do motor (`short-3d`, `short-flow`) quando o Short explica o modelo de negócio de algo.
---

# Roteiro "como lucra": do negócio à lição em ~45 s

Molde tirado de `data/episodes/3d/rodizio-short-pt/` (E04, "RODÍZIO SÓ DE CARNE CARA QUEBRA?", storyboard v3 aprovado
pelo dono em 2026-12-06). É o molde de um vídeo só, ainda sem leitura de 7 e 28 dias: quando ela vier, revise as
batidas com o que a curva mostrar.

O Short põe quem assiste no lugar do dono e mostra **um** mecanismo de lucro, com o nome técnico dele. A forma comum
de todo Short (`docs/forma-do-short.md`) vale inteira; encenação, voz, ritmo e render são da skill do motor.
O agente `roteirista-shorts` (modelo leve) segue esta skill para escrever o storyboard, as falas e o post.

## Passos

1. **Pergunta-mito.** Parta de uma ideia "como lucram" do banco (`docs/pesquisa/banco-de-ideias-cena-e-economia.md`,
   série E). Escreva a crença comum sobre o negócio como pergunta de sim ou não, com o extremo que dá errado:
   "RODÍZIO SÓ DE CARNE CARA QUEBRA?". Ela vira o título (caixa alta, força nas duas primeiras palavras) e a
   primeira fala. Pronto quando a pergunta cabe em seis palavras e o vídeo responde a ela.
2. **Mecanismo e nome técnico.** Leia as fontes (perguntas da pauta) até achar o mecanismo que responde ao mito e o
   **termo de gestão** que o nomeia ("engenharia de cardápio", "venda adicional"), confirmado numa página aberta, com
   a URL em `fontes.md`. O nome que o mercado usa vence o apelido didático (o dono trocou "camadas" pelo termo
   técnico). Pronto quando cada termo da fala tem página lida.
3. **Lastro.** Separe o que as fontes confirmam do que o exemplo supõe. O confirmado vai como afirmação; o suposto vai
   como decisão do dono hipotético ("imagina que", "você começa", "tende a"), e o rodapé diz "Exemplo ilustrativo de
   como um dono pode montar <negócio>. Não é dado de nenhuma casa." Número sai de `conta.py`. A tela fica sem número
   por padrão: no rodízio o dono preferiu a versão simples, e a conta ficou como lastro em
   `storyboard-v1-com-numeros.md`; conta na tela é decisão dele, escrita no storyboard. Pronto quando cada fala tem
   fonte, termo lido ou marca de hipótese.
4. **Batidas.** Escreva as falas na ordem da tabela abaixo, com cerca de 120 palavras para ~45 s. Pronto quando cada
   batida tem a sua fala e a f1 traz o conflito.
5. **Storyboard e post.** Grave em `data/episodes/<motor>/<id>/`:
   - `storyboard.md`, com a lição em uma frase, o título, os elementos fixos, a tabela do motor (no 3D, a do passo 2
     do `short-3d`) e a seção "Cuidados com o que se afirma" (o que é fonte, o que é exemplo);
   - `post.md`: título e duas alternativas, descrição (o gancho, o mecanismo com os termos, a ressalva ilustrativa, a
     pergunta), aviso de voz sintética e 3 a 4 hashtags. Modelo: o `post.md` do rodízio.

   Mostre ao dono e espere o "pode montar". Pronto quando ele aprovou; voz e cena seguem na skill do motor.

## As batidas

| # | Papel | O que a fala faz | No rodízio | Na tela |
|---|---|---|---|---|
| f1 | gancho | você abre o negócio fazendo o óbvio que quebra; a consequência em poucas palavras | "Imagina que você abriu um rodízio e só serve carne cara. Não sobra nada." | o negócio iluminado no quadro 0; o medidor cai ao vermelho |
| f2 | regra do jogo | o que torna o negócio difícil, numa frase | "O cliente paga um preço fixo, e come o quanto aguenta." | o cliente fazendo isso |
| f3 | virada | o que o dono faz de diferente e o efeito no cliente | "Então você começa pelos cortes mais baratos. Quando a nobre chega, ele já está cheio." | a ação e a reação |
| f4 | nome | "Isso se chama <termo>: <o que é, numa frase>." | "engenharia de cardápio: decidir o que passa pela mesa, e em que ordem" | etiqueta com o termo; o mecanismo como sequência visível (as mesas numeradas, vistas de cima) |
| f5–f6 | passos | dois ou três passos curtos; o último traz o segundo termo, se houver | "O barato enche. A carne nobre vem aos poucos." / "venda adicional: a bebida, a sobremesa…" | etiquetas "1 · …", "2 · …", "3 · …" |
| f7 | conta | a soma dos passos, com "tende" | "Passo a passo, a conta tende a fechar." | os passos lado a lado; medidor no verde |
| f8 | lição | a regra em duas frases curtas que se espelham, e quem fecha a conta | "O preço é fixo. O apetite, não. Quem fecha a conta é quem planeja o que chega à mesa." | a regra em texto grande |
| f9 | pergunta | dois lados, do ponto de vista do cliente (forma, item 8) | "Você enche o prato logo no começo ou guarda espaço pra picanha? Comenta aí." | balão "COMENTA AÍ"; fim na última palavra |

**Elementos fixos:** o **medidor** "SOBRA", sem número (cai no gancho e sobe a cada passo); as etiquetas numeradas dos
passos; o rodapé ilustrativo; a legenda em blocos.

## O que já deu errado (rodízio, 2026-12-06)

| Erro | Como evitar |
|---|---|
| v1 com conta, três números e fontes na tela: o dono preferiu a versão simples | uma ideia só, e números como lastro fora da tela |
| Nome inventado ("camadas") | o termo técnico do mercado, com página lida |
| Afirmação que só aparecia em resumo de busca (Teknisa) era falsa; o custo da carne só existia em blog colaborativo | fonte é página aberta; o resto vira hipótese do dono |
| A ordem dos espetos só dita, sem imagem (o dono pediu a cena de cima) | o mecanismo aparece como sequência visível na f4 |
| Frase que generaliza o setor ("os rodízios fazem assim") | o dono do exemplo é você: "imagina que", "você começa", "tende" |
