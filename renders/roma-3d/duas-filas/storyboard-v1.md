# DUAS FILAS: Short 3D de Roma (v1, 02/12)

Short 9:16 em 3D low-poly (three.js, CPU local), voz do Caio (Azure) e SFX Kit CC0. Base: `../storyboard.md` (aprovado pelo dono
em 02/12: "Sim ok"; o Short 2, "O nome no ouvido", fica para depois). Método de `renders/pagar-a-vista/short-v1/`.

**Lição:** um rico de Roma tinha duas filas, a que esperava na porta dele e a porta onde ele esperava.
Rodapé fixo: "RECONSTRUÇÃO · ROMA, CERCA DE 100 D.C." Sem inscrição, posto, imperador, nome, castigo, corrente, marca, sangue ou rosto.

## Falas (108 palavras, 40,0 s com a abertura sem voz e a cauda)

| # | Tempo | Fala | Tela |
|---|---|---|---|
| 1 | 0,5–4,9 | "Em Roma, por volta do ano cem, até um homem rico esperava numa fila." | Atrás da fila de togas diante da porta grande, ao amanhecer; seta no homem ("rico") |
| 2 | 5,2–13,1 | "Antes do sol, uma fila de homens de toga espera na porta da casa dele. Cada um pede um favor, e volta amanhã." | Câmera recua pela fila da casa dele; pictogramas (moeda, mão, convite) sobre as cabeças em "pede um favor"; dois homens saem com uma cestinha e a fila avança |
| 3 | 13,5–18,2 | "Mas esse mesmo homem, de toga, espera na porta de alguém mais poderoso." | Atrás do dono da casa, na fila da porta maior; seta nele; a câmera sobe e mostra as duas filas em espelho; selo "MAIS PODEROSO" |
| 4 | 18,5–24,0 | "O dinheiro dele não segura o fogo da casa vizinha, nem o Tibre quando sobe, nem a febre." | Do alto: saco de moedas parado no centro e três mini-cenas (fogo, cheia do Tibre, janela quente que pulsa) |
| 5 | 24,3–29,0 | "E também não segura um poderoso que, um dia, deixa de gostar dele." | Atrás dele, a porta grande fecha devagar; a imagem esfria para cinza; selo "FECHADA" |
| 6 | 29,4–36,4 | "Quando a casa for sua, serão duas filas: a que espera na sua porta e a porta onde você vai esperar." | Câmera sobe até a vista das duas portas, uma em cima da outra, com uma faixa de cor sob cada fila e um selo em cada |
| 7 | 36,8–38,4 | "A casa inteira está no canal." | Cartão "CENA E CONCEITO · VÍDEO COMPLETO NO CANAL" |

## O que mudou do storyboard aprovado
- Falas cortadas para 108 palavras (o storyboard tinha ~118): saíram "empréstimo ou convite para jantar" e "a casa e as terras".
- A fala 3 do storyboard (presente, comida ou moedas) virou só a cestinha na imagem; "volta amanhã" ficou na fala 2.
- Cena das terras, castigo e "fila cinza apagando a casa" saíram (decisão do dono: sem castigo): a porta que fecha e o filtro cinza dizem o mesmo.
- Câmera no fim em vista de cima, com a porta dele em baixo e a maior em cima, em vez de "uma sobre a outra" em espelho vertical.

## Fatos
Só o que o `scenes.json` do longo já diz (S01, S04, S05, S33–S35; formato de ficção histórica, ADR 055). Nenhuma data, número ou lei nova.
Ativos 3D: Kenney Mini Characters 2.0, CC0 (`renders/teste-3d/assets/FONTES.md`); casas, portas, dioramas e a cestinha em primitivas próprias.
Voz sintética (Azure, Caio): avisar na descrição e no Studio.

## Arquivos
`short-v1/`: `voz.py` (falas), `ritmo.py`, `cena.js`, `render.py`; saída em `short-v1/saida/v1.mp4`.
