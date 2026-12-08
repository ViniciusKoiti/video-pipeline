# Storyboard (v1, à espera do "pode montar"): ilha-chuva-de-conchas-pt

Short 3D, 9:16, na ilha da série (`renders/serie-ilha/`, E33). Roteiro do dono de 2026-12-08, já com os ajustes
que ele aceitou. Conta a mesma história do Short 2 da série ("Todo mundo rico"), com abertura nova.

**Lição:** mais dinheiro na mão de todo mundo, com a mesma comida, só faz o preço subir.
**Título provisório:** CHOVEU DINHEIRO NA ILHA. E TODO MUNDO FICOU MAIS POBRE?

## Elementos fixos

- Contador de conchas no alto (`+10.000`), dentro da área segura; na banca do peixe entra o par `+10.000` | `PEIXES 10`.
- Rodapé: "modelo simplificado · ilha imaginária" (a ressalva fica aqui, não na fala).
- Legenda em blocos de até 3 palavras, palavra falada em amarelo, base em y=1302 px (abaixo de 1420).
- Elenco e cenário Kenney (CC0); balde, placa, conchas e peixes feitos na cena (`Generated`).

## Tabela (tempos estimados a 2,9 palavras/s; a voz real manda)

| # | tempo | fala | tela | som |
|---|---|---|---|---|
| f1 | 0,0–5,8 | Choveram dez mil conchas na ilha, e todo mundo achou que ficou rico. Até a manhã seguinte. | plano aberto, conchas caindo desde o quadro 0, os cinco pulam, contador sobe a +10.000; em "Até", corte seco para a manhã clara: o Pescador olha uma concha, a areia coberta delas | conchas caindo, corte seco com batida grave |
| f2 | 6,1–11,4 | O pescador encheu um balde de conchas e correu para comprar o sapato que antes custava dez. | enche o balde; corre até a banca do Sapateiro; balão "sandália · 10 CONCHAS" | conchas no balde, passada, pop |
| f3 | 11,7–19,8 | Só que o sapateiro também tinha um balde cheio. Por que ele trabalharia o dia inteiro por dez conchas que agora estão jogadas na areia? | aproxima no Sapateiro, que aponta o próprio balde e nega com a cabeça; "POR 10 CONCHAS?"; corte para a areia coberta, "10" riscado | erro leve, batida |
| f4 | 20,1–25,8 | O sapato pulou para quinhentas conchas. A lenha foi para oitocentas. E o peixe? Mil conchas. | três cortes na placa: SAPATO 10→500 (×50), LENHA 800 (×80), PEIXE 1.000 (×100), conchas jogadas para o alto | contagem e caixa registradora, um tom acima a cada placa |
| f5 | 26,1–34,0 | No fim do dia, todo mundo tinha um balde cheio, e os mesmos dez peixes de ontem. Porque imprimir dinheiro não cria mais comida. | luz de fim de tarde; os cinco cabisbaixos com o balde; corte para a banca com os mesmos 10 peixes; "mais concha, a mesma comida" | batida grave no corte |
| f6 | 34,3–41,0 | Se o governo dobrasse o salário de todo mundo amanhã, você ficaria mais rico, ou tudo só ficaria mais caro? | o Pescador entre a concha e o balde; "SALÁRIO DE TODO MUNDO ×2", "MAIS RICO?" e "OU TUDO MAIS CARO?" entram com a fala; acaba na última palavra | dois pops, sem música de saída |

119 palavras. `hook` na f1, `invite` na f6. `vp short checar`: sem erros.

## Ajustes sobre a direção recebida

| Recebido | Como ficou | Por quê |
|---|---|---|
| 35 s | ~38 a 41 s previstos | 119 palavras em 35 s dariam 3,4 palavras/s, acima da faixa de 2,6 a 3,3 (forma, item 3). Para caber em 35 s, cortar ~10 palavras. |
| "todo mundo era milionário", "ninguém conseguia comprar comida" | "todo mundo tinha um balde cheio, e os mesmos dez peixes de ontem" | texto já trocado pelo dono |
| "imprimir dinheiro não cria mais peixe" | "…não cria mais comida" | texto do dono |
| tela limpa com a frase no fecho | a pergunta sobre o plano do Pescador | o texto entra junto com a fala (item 9) e o plano não fica vazio |
| moradores jogando conchas para o alto | conchas voando de fora do quadro na placa do peixe | boneco de costas na frente tapava a placa |
| "sapato" | sandálias na banca | é o calçado que a série já mostra |

## Som

Efeitos do SFX Kit (CC0), lista em `short-v1/bloco.js`. **Trilha: pendente da escolha do dono** (a "Happy Tails" dos
outros Shorts da ilha é da Biblioteca de Áudio do YouTube, só vale no YouTube, e ele ainda não a aprovou). O mar baixo
da série ainda não entra neste mix.

## O que se afirma

Nada com fonte: é um modelo (ilha imaginária, rodapé). "Imprimir dinheiro não cria mais comida" é a lição do modelo,
com a comida fixa; a pergunta final deixa em aberto o caso real. Números (10, 500, 800, 1.000) são do roteiro do dono.

## Forma (`docs/forma-do-short.md`)

Primeiro quadro claro com a chuva (1); conflito em ~4,6 s (2); legenda e textos na área segura (5, 6); ressalva no
rodapé (7); pergunta com dois lados (8); fim na última palavra (9). Itens 2 e 9 seguidos, para a leitura de 7 e 28 dias.

## Estado (2026-12-08)

- Dono deu o "ok" para voz, duração de ~40 s e render. Voz do Caio (Azure), `ouvido` do Whisper igual ao roteiro
  (f1: "até amanhã a seguinte", só ruído do reconhecedor a conferir na escuta). Ritmo: 1,10x, 2,79 palavras/s.
- `short-v1/saida/v1.mp4`: 43,2 s, 1080x1920, 30 fps, 38 efeitos, −14,1 LUFS, pico −1,2 dBFS (0,3 acima do alvo de
  −1,5; `TP=-2.0` no `render.py audio` corrige sem render novo). Render: 1295 quadros em 29 min. Sem trilha (pendente
  da escolha do dono) e sem o mar da série.
- Defeitos conhecidos: o "10" riscado na areia fica quase todo coberto pelo X; os montes de concha na banca do peixe
  não aparecem; os cinco se sobrepõem um pouco nos planos de grupo.
- Falta: o dono assistir e ouvir; trilha; texto do post; aviso de voz sintética na descrição e no Studio. Nada
  aprovado nem agendado.

## Agendamento (2026-12-08)

O dono pediu "pode postar". `short-v1/saida/v1b.mp4` (o v1 com o pico em −1,7 dBFS, só áudio refeito) agendado como
**privado** no Cena e Economia para 15h30 de 08/12; post `cmxezoc6i005gn16ttejmx4sz`; dúvida cega "segue"
(`short-v1/parecer.json`). Texto em `post.md`. Falta no Studio: conferir que saiu, marcar conteúdo sintético, ouvir a
primeira fala, decidir se vira público. Sem trilha.

## v2 (2026-12-08, pedido do dono: itens 1 a 4)

`short-v1/saida/v2.mp4`: 43,2 s, −14,2 LUFS, pico −1,8 dBFS, 38 efeitos, render de 50 min. A cena do v1 ficou em
`short-v1/saida/bloco-v1.js`.

- **Som:** trilha "Happy Tails" (a dos outros Shorts da ilha; Biblioteca de Áudio do YouTube, só vale no YouTube,
  ficha com `review_status: pending`) 19 dB abaixo da voz, mais o mar da série (`short-v1/fundo.py`, `FUNDO=1` no mix).
  O dono não escolheu a faixa: usei a da série; trocar pede só o áudio (`render.py audio v2 v2b`).
- **Areia:** o "10" fica inteiro e recebe um risco fino; entra a etiqueta "NÃO VALE MAIS NADA".
- **Banca do peixe:** dois baldes cheios na mesa, um de cada lado dos dez peixes; câmera mais baixa.
- **Planos de grupo:** três fileiras vistas de cima, os cinco rostos aparecem; a legenda encosta nos pés do Pescador.

O post privado das 15h30 no Postiz foi feito com o v1b. Falta o dono assistir e ouvir a v2.

**Agendamento da v2 (2026-12-08, 16h05):** `v2.mp4` agendado como **privado** no Cena e Economia para 16h45; post
`cmxf2kbzd005hn16tq9qv3mbh`; dúvida cega "segue" (`short-v1/parecer-v2.json`, `post-v2.json`). A descrição ganhou o
crédito da música. O v1b das 15h30 continua no canal como privado: o dono apaga um dos dois no Studio.
