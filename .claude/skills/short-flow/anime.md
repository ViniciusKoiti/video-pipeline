# Luta musical em anime

Receita que funcionou **uma vez** (Keynes x Hayek, 50 s, 24 e 25/12/2026). Parta dela e mude o que o tema pedir. As Regras do `SKILL.md` continuam valendo. Este formato troca o visual PS2, a legenda em blocos e o contador pelo que está aqui.

Exemplo completo: `data/episodes/flow/keynes-x-hayek-pt/` (roteiro cena a cena, letra, tempos medidos e scripts em `des/prod/`). Se a pasta não existir no checkout, leia com `git show origin/ViniciusKoiti/keynes-x-hayek-flow:<caminho>`.

## O que o dono quer ver

- Luta corpo a corpo contínua, a ideia de cada lado virando um poder gigante, música cantada puxando o corte.
- Na tela, quase só a letra cantada, um verso por vez, abaixo do meio; rostos e golpes na metade de cima. A primeira versão, com barra de vida, golpe com nome e legenda explicando, foi recusada.
- Todo símbolo se explica pela ação: um regador sozinho ninguém entendeu; gente despejando dinheiro nele resolveu.
- Cada lado com uma cor, um grito e o seu objeto. A letra equilibra a ordem e não dá vencedor; o fim devolve a pergunta a quem assiste.
- O que a letra simplifica é dito na descrição e no comentário fixado, com as fontes abertas.

## Ordem

1. **Ideia e roteiro aprovados antes de abrir o Flow**, mesmo quando é de graça. Cada cena: o que se vê, a ideia, o som e o tamanho do clipe.
2. **Música antes dos clipes.** Letra com marcas de estilo entre colchetes e coros entre parênteses; nome estrangeiro escrito como se fala (`Quêins`, `Ráiek`). O Suno não obedece ao segundo: gere versões, o dono escolhe, meça tempos e batidas, e só então ajuste as cenas. Para trilha de época, peça um estilo por vez, só instrumentos acústicos, excluindo eletrônico. Confira os termos do Suno antes de publicar e registre a música como ativo.
3. **Desenhos-base aprovados** (rostos e objeto central), usados em todos os clipes.
4. **Teste de 5 cenas** (abertura, um rosto, uma luta, os dois momentos mais difíceis). Só com o ok do dono faça o resto.

## Desenhos

- Desenhe no Flow (de graça). Estilo que funcionou: "pure Japanese TV anime", linha fina, pele lisa, olhos grandes; "caricature" puxa para quadrinho americano. O limite diário do Nano Banana 3 acaba; o 2.1 seguiu grátis e manteve o rosto.
- Pessoa conhecida: compare com fotos da época e mostre o rosto ao dono antes de qualquer cena. Descreva testa, cabelo, olhos e bigode em palavras, sem enviar a foto. O Flow aceitou a caricatura pelo nome; se recusar, pare e avise o dono.
- Recuse gesto que vire "arminha" ou "faz o L" e nariz exagerado.

## Clipes

- Gere em 360p a partir do desenho (3 créditos por clipe de 3 s) e suba para 720p pelo menu da miniatura (grátis, bem mais nítido).
- Peça **só no chat do projeto**: na tela de edição do clipe cada envio cobra 3 créditos.
- Luta: um clipe de 4 s partindo de um desenho dinâmico, com a sequência golpe por golpe (soco, bloqueio, chute, esquiva, gancho). Saiu contínua e com rostos estáveis de primeira.
- Falhas vistas e saída:
  - personagem pequeno em plano aberto vira outra pessoa: desenhe os dois grandes;
  - cambalhota derrete o corpo: queda simples, sempre de frente;
  - o Flow pega um desenho antigo parecido: cite o título exato da imagem e diga qual não usar.
- Confira em cada desenho e clipe: letra ou gravura na moeda, prédio com cara de igreja, forma constrangedora, personagem trocando de lado, rosto perdendo um traço (o bigode).
- Para estimar a autorização: o vídeo inteiro levou 33 clipes e 128 créditos, com 5 refeitos.

## Montagem

- Corte na grade da música; o instante de impacto de cada clipe cai na batida (`picos.py` acha, `cortes.py` alinha com o `H`).
- Tremor curto na entrada do corte e zoom no rosto na batida.
- Silêncio e voz sozinha se fazem no corte.
- Um quadro preto e branco e um clarão por choque; conte os clarões com `clarao.py` (até 3 por segundo).
- Som dos próprios clipes por baixo da música (`efeitos.py`; música 0,93, efeitos 0,38, limitador), mudo onde um rosto canta.
- Antes de mostrar, peça a uma revisão sem o contexto para olhar o vídeo: ela achou o que passou despercebido.
- Entregue a versão cheia e uma leve para celular (720p, ~9 MB).
