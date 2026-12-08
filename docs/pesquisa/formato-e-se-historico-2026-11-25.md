# Formato "E se…?" histórico: como o nicho faz e como ficaria o nosso roteiro

Data: 2026-11-25. Pedido do dono: ver como ficaria o roteiro da opção 2 (história alternativa, canal novo).
Amostra pequena (4 vídeos), lida pela transcrição automática do YouTube. Serve para a forma, não para a demanda.

## Amostra

| Vídeo | Canal | Views | Duração |
| :--- | :--- | ---: | ---: |
| E se a França tivesse colonizado o Brasil? (`brDzv-Bc994`) | Histórias Alternativas | 96.929 | 7:19 |
| E se o Brasil tivesse sido uma colônia de povoamento? (`XTLbyItDNYo`) | Histórias Alternativas | 66.915 | 9:13 |
| E se o Brasil tivesse se tornado Integralista? (`SlRZVl_BCWg`) | Imperio MagmaBR | 45.675 | 10:19 |
| E se o Brasil tivesse ficado independente como uma república? (`ZxQxmaNiPA8`) | Mundo Histórico | 30.178 | 8:56 |

Views em 2026-11-25, pelo yt-dlp. Transcrições em
`/tmp/claude-1000/-home-viniciusk-projetos-auto-play/9fa5c91b-41ce-4992-b561-6ab43f859847/scratchpad/denzetsu/ref/`
(scratchpad, pode sumir).

## Os dois moldes que aparecem

**A. "E se" explicado** (Histórias Alternativas, Imperio MagmaBR). O narrador fala com o público e argumenta.
1. Gancho (0:00–0:30): um fato real pouco lembrado ("os franceses estiveram muito perto de colonizar o Brasil")
   ou uma queixa comum ("o Brasil só está ruim porque a colonização foi ruim"), e depois a pergunta.
2. A história real (até ~2:00): o que aconteceu, para o público saber de onde parte.
3. O ponto de divergência (~1:30–2:00): **uma** mudança declarada ("vamos fazer uma pequena mudança no Tratado de
   Tordesilhas"). O narrador assume que está mexendo.
4. Consequências em cascata: cada passo se apoia num **caso real comparável** (Quebec, Haiti, Argélia, Treze
   Colônias). É isso que faz a especulação parecer pensada.
5. Bifurcações honestas: "provavelmente perderiam do mesmo jeito", "acho bem difícil Napoleão vencer".
6. O presente alternativo: como seria o país hoje (língua, riqueza, cultura).
7. Fecho: "e você, o que acha que teria acontecido?" mais o pedido de inscrição.

**B. Crônica alternativa** (Mundo Histórico). Narrada como se tivesse acontecido, data a data, com o mapa animado
e o ano no canto, até "chegamos aos dias atuais". Tem menos argumento e mais mapa. Exige mais animação e
convence menos: as datas inventadas soam como fato.

**Tela.** A: bonequinho de palito reagindo, countryballs, pintura antiga com rótulo e mapa com regiões nomeadas.
B: só mapa animado. Nenhum dos dois depende de obra protegida: é pintura em domínio público, mapa e desenho próprio.

**Pontos fracos do nicho** (onde dá para fazer melhor):
- transcrição cheia de tropeço, com narração improvisada;
- nenhuma fonte mostrada (só o Imperio MagmaBR diz "as fontes estão na descrição");
- fato e especulação misturados no mesmo tom: o público não sabe onde acaba a história real.

## Como ficaria o nosso roteiro (molde A, ~8–10 min)

Regras do projeto que entram:
- a parte real leva `claims` com fonte (§2.2);
- a especulação vai como leitura do narrador (ADR 019: "na minha leitura", "o mais provável é");
- cada passo da cascata se apoia num caso real fichado, porque é isso que pesa;
- na tela, um sinal fixo separa "aconteceu" de "e se" (por exemplo, o mapa muda de cor ou ganha uma borda
  tracejada quando entra a especulação). Nenhum concorrente faz isso.

Esqueleto em `beat` (ADR 061), com um tema de exemplo só para mostrar a forma. **Os fatos abaixo não foram
fichados**: no episódio real, cada um vira ficha com fonte antes do roteiro.

| Tempo | `beat` | O que acontece | Exemplo (tema: "E se o Brasil tivesse continuado monarquia depois de 1889?") | Tela |
| :--- | :--- | :--- | :--- | :--- |
| 0:00–0:30 | `promise` | Fato real surpreendente + a pergunta + o que o vídeo entrega | [fato a fichar sobre a queda do Império] → "e se o golpe tivesse dado errado? Vou seguir a linha até hoje, passo a passo." | mapa do Brasil, data |
| 0:30–2:00 | — | A história real, curta, só o que a divergência precisa | [3–4 fatos fichados: quem governava, quem derrubou, por quê] | pintura DP + mapa, cor "real" |
| ~2:00 | `turn` | A divergência, declarada | "Aqui eu mudo uma coisa só: [mudança]. O resto do mundo segue igual." | o mapa troca para a cor "e se" |
| 2:00–3:00 | `rehook` | A primeira consequência, a mais inesperada | "e a primeira coisa que muda não é a política, é [X]" | personagem do kit reagindo |
| 3:00–7:30 | — | Cascata de 4 a 6 passos, cada um "causa → caso real comparável → o mais provável" | "Na minha leitura, [consequência], porque quando [país real] passou por algo parecido, [fato fichado]." | mapa com a data, comparação lado a lado |
| no meio | — | Uma bifurcação honesta | "Aqui tem dois caminhos, e eu acho o segundo mais provável, por [motivo]." | mapa dividido |
| 7:30–8:30 | — | O presente alternativo, concreto | língua, capital, bandeira, dinheiro: coisas que o público imagina | mapa de hoje alternativo |
| 8:30–9:00 | — | Fecho: pergunta dos comentários + chamada do estágio (ADR 026) | "Você acha que [ponto da bifurcação] teria ido para o outro lado? Escreve aí, e se inscreve para a próxima linha do tempo." | personagem |

O que conta mais para o desempenho, pelo que a amostra mostra: a divergência precisa ser **uma só e plausível**,
e a cascata precisa de casos reais. Sem isso vira fanfic, e fanfic sem personagem famoso não tem a procura do
Denzetsu.

## O que o pipeline já tem e o que falta

- Já tem: o motor `explainer`, os personagens do kit, o Commons/DP, o `vp check` com `claims` e a ADR 019 para a
  leitura do narrador.
- Falta: um componente de **mapa histórico animado** (regiões que mudam de cor, com o ano no canto), que é a base
  da tela do nicho. Precisa conferir no MCP `motion-kit` se já existe algo parecido.
- Falta decidir: um sinal de tela para "e se" e um formato de `claims` para a especulação (hoje a ADR 019 cobre a
  opinião, mas não diz nada sobre "consequência provável").
