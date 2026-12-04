# Teste de estilos do Azure MAI-Voice-2.1 (2026-11-18)

As 6 falas do Short do Light, niveladas a −16 LUFS, em sequência:

1. `1-atual-chatterbox.wav` — a voz clonada atual (referência).
2. `2-caio-com-estilos.wav` — Caio (MAI-Voice-2.1) com estilo por trecho.
3. `3-luana-com-estilos.wav` — Luana (MAI-Voice-2.1) com os mesmos estilos.
4. `4-caio-sem-estilo.wav` — Caio sem estilo, para ouvir o que o estilo acrescenta.

Estilos por trecho (SSML `mstts:express-as`): s01 fearful; s02 "Light é Kira." sem estilo + "Com raiva…" angry;
s03 "Era uma armadilha do L." determined + "…e Kira mora lá." whispering; s04 "…chamo de ego." regretful +
"Mas não foi o pior." surprised; s05 sad; fecho hopeful. SSML de cada fala em `<voz>/geracao.json`.

Observações: a região do recurso (brazilsouth, camada F0) não lista as vozes MAI, mas o serviço as aceitou pelo nome
(nome inventado dá HTTP 400). O MAI-Voice-2.1 está em prévia ("not recommended for production"). Ninguém ouviu antes do dono.

## Antonio (pt-BR-AntonioNeural), pedido do dono

5. `5-antonio-simples.wav` — Antonio como o projeto usa (velocidade 1,05, sem estilo: a voz não tem `express-as`).
6. `6-antonio-com-prosodia.wav` — Antonio com prosódia por trecho (velocidade, altura e volume) imitando a emoção:
   raiva mais rápida e aguda; "e Kira mora lá" lento, grave e baixo; "Mas não foi o pior" lento e mais agudo;
   a pergunta lenta e grave. Planos em `plano-antonio-simples.json` e `plano-antonio-prosodia.json`.
