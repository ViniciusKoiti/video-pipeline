# A ONÇA ENXERGA NO ESCURO: UMA NOITE NUMA CHOÇA DE PALHA (storyboard v1, 02/12)

Short 3D (three.js, CPU local) a partir da direção por cena trazida pelo dono em 02/12 (5 cenas, ~55 s). Método da
skill `short-3d`; base de código: `renders/pagar-a-vista/short-v1/` (`cena.js`, `voz.py`, `ritmo.py`, `render.py`).
Nada de voz, render ou commit ainda. Os tempos reais saem da voz (`tempos-final.json`); os tempos abaixo são os da direção.

Lição: **o que parece esconderijo pode ser o lugar onde você é visto**. Sem número, sem dado e sem fonte: é relato
em primeira pessoa, sem data, lugar nem nome próprio. Voz sintética: avisar na descrição e no Studio.

## Elementos fixos

- Legenda por palavra no terço de baixo (texto do roteiro). Sem contador e sem rodapé de hipótese.
- Choça redonda de palha num pasto limpo, sem árvore. Noite azul, luar frio, névoa baixa.
- Peão: personagem novo (Kenney `character-male-a`/`d`, CC0, em `chars/`), chapéu de aba e camisa de algodão, sem
  relação com o mascote ruivo. A onça (adulta e filhote) é feita por primitivas, manchas em textura de canvas.
- Paleta escura e fechada; as cores quentes só existem no facho da lanterna.
- Vignette e névoa de chão em 2D sobre a cena (3D de fumaça parece balão).

## Cenas

| # | Tempo | Fala | Tela (câmera, luz, ação) | Som |
|---|---|---|---|---|
| 1 | 0–8 s | `<sussurro>` "Eu achei que uma parede de palha ia me esconder. Só esqueci que a onça enxerga no escuro." | Close no rosto (FOV 32°), dolly in de 0,25 m, tremor de respiração. Luar `#1b3b6f` pelas frestas recorta a aba e o suor; poeira em `Points` nos feixes. Em "esconder"→"enxerga" (~4 s) uma sombra larga cruza as frestas uma a uma (sombra real da onça passando, `castShadow`). Ele congela. | respiração presa; capim roçando na palha |
| 2 | 8–20 s | `<sussurro>` "Ela tinha matado meu gado na noite anterior. Nove da noite. O pasto ficou mudo. Ninguém escuta a pisada de uma onça… <short pause> o único aviso que eu tive foi o rabo dela batendo no capim seco. E o estalo." | Over-the-shoulder direito (FOV 42°): buraco de palha no centro, mão com lanterna apagada embaixo. `FogExp2` densa; rack focus da mão para a névoa (duas camadas, fundo borrado). ~14 s: um tufo de capim balança rápido. ~17 s: tremor seco e o polegar encosta no botão. | grilos que cortam para silêncio absoluto; tshhh no capim; estalo de osso na palavra "estalo" |
| 3 | 20–32 s | `<sussurro>` "Quando acendi a lanterna, ela já estava olhando direto pra mim. Apaguei a luz no susto… e aí o barulho parou." | POV pelo buraco (FOV 40°→28° no susto). `SpotLight #ffd580` com cone aditivo corta a névoa e varre o capim. Trava a ~15 m na silhueta agachada; olhos emissivos + bloom, opacidade pelo ângulo do facho. Luz apaga de golpe na palavra "luz" (~29 s) e fica escuro **3 s**. | clique da lanterna; boom grave no impacto dos olhos; clique de volta; silêncio |
| 4 | 32–45 s | `<sussurro>` "Ela não fugiu. Ela saiu do pasto… e veio rodear a choça. Tão perto que eu sentia o bicho farejando do outro lado da palha." | Plano médio (FOV 35°), órbita de 45° ao redor do peão. Luar nas frestas; sombras vão da direita para a esquerda conforme a onça contorna a choça; a luz pisca no rosto. Vignette fecha. ~38 s: parede de trás cede para dentro (deslocamento de vértices), cai poeira e fios de palha no chapéu. Só os olhos dele se mexem. | passos em estéreo circulando; farejo na palha; batimento acelerando |
| 5 | 45–55 s | `<sussurro>` "Ela foi embora porque quis. E quando eu tive coragem de acender a luz de novo… vi que ela não estava sozinha." | POV pelo buraco (FOV 42°), mão tremendo. ~47 s: lanterna acende e varre pasto vazio e névoa espessa. Acende o par de olhos grandes; 0,5 s depois, o par menor e mais baixo ao lado. ~54,5 s: corte seco para tela preta. | clique; rosnado grave e distante; corte seco, silêncio |

## Ajustes sobre a direção recebida

| Proposta / ponto | Como entra | Motivo |
|---|---|---|
| Sombra "bloqueando as frestas uma a uma" | Sombra real: luz direcional com `castShadow` e a onça cruzando fora da palha. Sem keyframe por fresta | Fica certo sozinha e acompanha qualquer mudança de tempo |
| Cone volumétrico da lanterna | Cone aditivo falso + `SpotLight` | Volumétrico real não roda em CPU |
| Rack focus (cena 2) e foco no fundo | Duas camadas, fundo borrado (já usado no `pagar-a-vista`) | Desfoque real pesa ~4 min a mais |
| Olhos da onça | Esferas emissivas com glow aditivo; brilho só dentro do cone do facho | Dá o "brasa" só quando a luz bate, como o bicho real |
| Close do rosto (cena 1) | Testar num quadro; se o boneco não segurar, só olhos e aba do chapéu na luz | O rosto do Kenney é simples (lição do `pagar-a-vista`) |
| Tempo da luz que apaga (cena 3) | Presa à palavra "luz"; os 3 s de escuro contam a partir dela, até 32 s | A voz manda no ritmo (passo 5 da skill) |
| Som: respiração, capim, grilos, passos, farejo, batimento, rosnado, estalo de osso | **Não existem** no kit nem no banco do earshot (só UI e cinema). Gero por `sons.py` (ruído filtrado, seno modulado, sub), ativo `Original`, e uso do kit só no clique (`toggle/off`, `click/thock`) e no boom (`boom-hit-soft`, `bass-rumble-short`) | Efeito inexistente aborta o mix; síntese própria não tem licença a registrar além de `Original` |
| "ela" → "a onça" na fala 1 | **Aplicado (dono, 02/12).** "Só esqueci que a onça enxerga no escuro." | O espectador só ouviria "onça" na cena 2; o gancho ganha sujeito |
| Narração sussurrada | `<sussurro>` em cada cena (Azure: `whispering`), no máximo uma marca por cena | ADR 063; o `vp check` exige ≥ 3 palavras por marca |

### Decisões do dono (02/12)

1. **"a onça" na fala 1:** aplicado.
2. **Frase do gado** ("Ela tinha matado meu gado na noite anterior."): aplicada, no começo da cena 2.
3. **Fecho no preto,** sem cartão de convite (Short: nenhum pedido ao espectador).

## Orçamento de fala

125 palavras (com a frase do gado). Na voz real: 60,9 s no total, sem acelerar (`TEMPO = 1,0`), pausas fixadas por `ritmo.py`. As cenas 2 e 4 são as mais cheias (31 e 25 palavras); `ritmo.py` acelera 1,10 e a duração real vem do `ffprobe`.

## Som

Sem música: a tensão fica com silêncio, grilos que somem e batimento. O `sons.py` gera os efeitos já ancorados às palavras (`[tempo, nome, dB, fim]`), incluindo o silêncio absoluto de 3 s da cena 3 e o corte seco na cena 5. Conferir o catálogo antes: `toggle/off`, `click/thock` (lanterna), `boom-hit-soft` e `bass-rumble-short` (boom e rosnado de base).

## Direitos e rótulos

- Kenney CC0 (peão): `FONTES.md` e `SHA256SUMS` na pasta do Short. Onça, choça, capim e luz: código próprio (`Original`).
- Voz sintética do Caio: aviso na descrição e no Studio. Imagem é estilizada (low-poly), sem divulgação de conteúdo alterado exigida como em foto realista.
- Título (CAIXA ALTA, força nas duas primeiras palavras): **A ONÇA ENXERGA NO ESCURO: UMA NOITE NUMA CHOÇA DE PALHA**.

## O que mudou na montagem (`short-v1/`)

- **Voz:** Caio (Azure), `<sussurro>` em cada fala, 5 falas, 63 s brutos → 60,9 s com pausas ajustadas (abertura de 1,4 s sem voz; 2,4 s de silêncio depois da última fala, com o preto no fim). Conferência pelo Whisper: texto igual ao roteiro, salvo "o meu gado" no lugar de "meu gado" na F2 (a ouvir).
- **Cenas por tempo real:** cena 1 0–8,0 s · cena 2 8,0–26,4 s · cena 3 26,4–36,2 s · cena 4 36,2–49,7 s · cena 5 49,7–59,0 s, depois preto até 60,9 s. A cena 2 ficou mais longa que na direção (18 s contra 12 s) por causa da frase do gado e das pausas do sussurro.
- **Escuro da cena 3:** a luz apaga na palavra "luz" (~32,2 s) e fica escuro até o corte da cena 4 (~4 s, não 3 s), com a voz dentro do escuro.
- **Proporção:** o peão tem ~1,5 m; a choça foi reduzida (raio 2,3 m, parede 2,6 m) e a fresta fica na altura do rosto.
- **Rosto de medo:** o rosto sorridente do modelo CC0 foi coberto por uma placa com olhos arregalados, sobrancelhas e suor (desenhada por nós, `Original`). Fica reto e "de papel" quando a cabeça gira (cena 4).
- **Frestas:** o luar passa por fendas que apagam uma a uma quando a sombra larga passa (cena 1 e 4); a sombra é real (a Lua projeta), os feixes e o brilho das frestas são planos aditivos.
- **Render:** a cena é desenhada em 810x1440 e ampliada para 1080x1920 (legenda, vinheta e bloom em 2D); sombra da Lua só é recalculada nas cenas 1 e 4.
- **Sons:** 13 efeitos sintéticos em `sons.py` (`sons/*.wav`, ativo `Original`), 22 eventos ancorados às palavras, mais o clique da lanterna (`interface/click-latch-*`) e o boom (`booms-and-bass/boom-hit-soft`, `bass-rumble-short`) do kit. Mix de teste sobre vídeo preto: 60,93 s, AAC estéreo, pico −1,4 dBFS.
- **Pendente:** render completo (não rodado), escuta do dono e conferência dos sons (as sínteses não foram ouvidas por mim; o earshot descreve, mas não substitui a escuta).

