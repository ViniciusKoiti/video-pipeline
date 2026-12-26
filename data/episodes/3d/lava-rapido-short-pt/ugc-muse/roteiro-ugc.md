# Versão UGC no Muse: lava-rapido-short-pt (2026-12-07)

Pedido do dono: "monte um vídeo como ele indicou" (kit UGC do Adriano Binhara, https://adrianobinhara.com/kit-ugc-muse/).
Método do kit: folha de personagem → foto frontal → um prompt com 3 takes de 10 s (gancho e problema; mostrar; resultado
e chamada) → conferir os quadros → cortar pausas, legenda, música baixa, 1080x1920. O print do produto (passo 1 do kit)
não se aplica: o assunto é o lava-rápido.

O apresentador (Rafa) é uma pessoa gerada por IA que explica o assunto como um amigo. Ele nunca diz que é dono ou
cliente de um lava-rápido: não há depoimento. Pessoa sintética realista: marcar conteúdo alterado no Studio e avisar
na descrição. Lastro das falas: `../fontes.md` e `../storyboard.md` (mesmas afirmações, mais curtas).

| take | tempo | fala | onde |
|---|---|---|---|
| 1 | 0–10 s | Sabe por que tem lava-rápido que cobra tão pouco na ducha? Imagina vender só ela: o pátio lota, e não sobra nada. | na entrada do lava-rápido, carros na espuma atrás |
| 2 | 10–20 s | Isso tem nome: chamariz. A ducha traz o carro pra dentro, e lá a cera, o polimento e a higienização sobem o ticket médio. | andando lá dentro; atrás, um carro recebendo cera e polimento |
| 3 | 20–30 s | A ducha enche o pátio. O extra enche o caixa. E aí, você fica só na ducha ou sai com uma cera? Comenta aí. | ao lado de um carro brilhando, saindo |

66 palavras em ~30 s. "Tem lava-rápido que" segue o "alguns estabelecimentos" do guia do Sebrae.

## Gerações (2026-12-07)

1. Folha de personagem (`ficha-rafa.webp`, prévia 498×332) e foto frontal (`foto-frontal.webp`), conferidas: mesmo rosto,
   sem marca nem texto legível.
2. `muse-v1.mp4` (720×1280, 30,0 s, AAC; sha256 b032ec9b…): imagem boa, sem marca; a fala saiu errada pelo Whisper
   (palavra por palavra, takes separados): o take 2 repete "traz o carro pra dentro"; o take 3 inventa "e você enche o
   caixa" antes da pergunta. Refeito com as falas "palavra por palavra" e "E aí, você" no take 3 (`p4-video-v2.txt`).
3. `muse-v2.mp4` (720×1280, 30,0 s, AAC; sha256 eef007c8…): fala conferida pelo Whisper local, take a take, igual ao
   roteiro ("acera" = "a cera", "istra" = "extra"; "ticket médio" saiu "tick de médio" no reconhecedor: conferir na
   escuta). O Muse disse ter refeito o take 2 sozinho depois de transcrever. Rosto igual nos 3 takes. Defeito: emblema
   oval borrado na traseira do carro polido (take 2, ~15 s) e logo ilegível no uniforme do funcionário (~17 s); o take 3
   está limpo. O próprio Muse avisou de emblema no v1.
4. Depois do v2, o Muse mostrou "You've reached your usage limit" (renova na quinta, 10/12, 14h38). "Upgrade" não foi
   tocado. Ficou pendente na conversa um pedido do Muse para "share information with microsoft.com" (telemetria):
   decisão do dono, sem resposta minha.

Gerações: 4 (folha, foto, v1, v2), dentro do teto de 12 por episódio.

## Montagem (`montar.py`, 2026-12-07)

`saida/v1.mp4`: 1080×1920, 30,0 s, −14,6 LUFS, pico −1,5 dBFS; termina 0,25 s depois da última palavra (29,78 s).
Legenda do texto do roteiro em blocos de até 3 palavras, palavra falada em amarelo, em y=1200; rodapé em duas linhas
acima de y=1420 ("Exemplo ilustrativo, não é dado de nenhuma casa" / "Apresentador e cenas gerados por IA (Muse)").
Tempo por palavra pelo Whisper local (sonda 0,236 s); "lava-rápido", "ticket" e "médio" ficaram estimadas
(o reconhecedor ouviu "tic -timédio"). A música é a que o Muse pôs; o emblema do take 2 não foi borrado.

## Decisão do dono (2026-12-07): sem rodapé e sem "exemplo ilustrativo"

"Acho que podemos tirar esse aviso em baixo pq isso será tagado como IA" e "Retire isso exemplo": o rodapé sai do
vídeo (v2) e a frase "exemplo ilustrativo" sai da descrição. O rótulo de conteúdo sintético do YouTube faz o aviso de
IA. Exceção ao item 7 de `docs/forma-do-short.md` por decisão do dono, só para este vídeo; a fala segue em hipótese
("tem lava-rápido que", "imagina vender só ela").

## Corte do "extra" (dono, 2026-12-07)

"Não gostei da cena que ele fala EXTRA, fica com som de istra"; escolha: "Cortar a frase agora". Saiu "A ducha enche o
pátio. O extra enche o caixa." (20,04 s a 24,50 s do `muse-v2.mp4`): o corte cai na troca do take 2 para o 3 e na música
antes do "E aí". `saida/v3c.mp4`: 1080×1920, 25,7 s, −14,4 LUFS, pico −1,5 dBFS, sem rodapé. O take 2 termina em "sobem o
ticket médio" e o take 3 começa em "E aí, você fica só na ducha…". A frase de lição (f8 do molde) saiu. `v3.mp4` e
`v3b.mp4` ficaram com a legenda errada na emenda ("O TICKET E"): não usar.

## Agendado (2026-12-07)

Dono: "Agende no Cena e Economia em privado". `saida/v3c.mp4` agendado PRIVADO no YouTube Cena e Economia para 08/12 0h
(Postiz post `cmxe30vu6005en16tndwp7ymf`; pacote, dúvida cega "segue" em `parecer.json`). Falta no Studio: marcar
conteúdo sintético (pessoa realista e voz geradas), conferir o emblema do take 2 e o "ticket médio" na escuta, e decidir
se vira público.
