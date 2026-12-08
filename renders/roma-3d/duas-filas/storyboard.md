# DUAS FILAS: Short 3D de Roma (v2, 02/12)

Short 9:16 em 3D low-poly (three.js, CPU local), voz do Caio (Azure) e SFX Kit CC0. Base: `../storyboard.md` (aprovado pelo dono
em 02/12: "Sim ok"). A v1 (`storyboard-v1.md`, `short-v1/saida/v1.mp4`) foi refeita porque a fala não fazia sentido: perdia o
"você"/"seu pai" e não dizia a tese. A v2 segue o roteiro e a direção de câmera que o dono mandou em 02/12.

**Lição:** um rico de Roma tinha duas filas, a que esperava na porta dele e a porta onde ele esperava. Quando a casa for sua, serão as suas.
**Para que serve:** gancho do longo "Como era ser rico na Roma antiga?" (S33–S35). O "você" é o filho; o rico é o seu pai.
Rodapé fixo: "RECONSTRUÇÃO · ROMA, CERCA DE 100 D.C." Sem inscrição, posto, imperador, nome, castigo, corrente, marca, sangue ou rosto de quem sofre.

## Falas (6 falas, ~37,6 s com a abertura sem voz e a cauda)

| # | Tempo | Fala | Tela (câmera) | Som |
|---|---|---|---|---|
| 1 | 0,5–3,3 | "Em Roma, ser rico não livrava ninguém da fila." | Plano baixo por trás da fila: sandálias e barras das togas, fundo desfocado, câmera sobe devagar | impacto grave na primeira palavra, vento frio |
| 2 | 3,6–11,5 | "Antes do sol, uma fila de homens de toga espera na porta da casa do seu pai. Cada um pede um favor, e volta amanhã." | Câmera baixa avançando por trás da fila até a porta que se abre rangendo, luz quente derramando na rua; um homem ajeita a toga (corte de ação) | ranger, murmúrio abafado, tecido |
| 3 | 11,9–16,4 | "Mas o seu pai também está numa fila: de toga, na porta de alguém mais poderoso." | Do alto e de longe: o pai pequeno, de costas, diante de um pórtico enorme; selo "SEU PAI" | nota grave sustentada |
| 4 | 16,8–27,7 | "O dinheiro dele não segura o fogo da casa vizinha, nem o Tibre quando sobe. E também não segura um homem poderoso que, um dia, deixa de gostar dele." | Três cortes secos: moeda de ouro com fogo atrás e fumaça; mosaico visto de cima coberto por água barrenta; por dentro do pórtico, a porta pesada vem fechando | fogo, água, depois silêncio abrupto em "E também não segura" |
| 5 | 28,1–33,8 | "Quando a casa for sua, serão duas filas: a que espera na sua porta e a porta onde você vai esperar." | Por cima do ombro do filho na soleira, olhando a fila que espera; corte para ele de costas, entrando na fila do pórtico; selo "VOCÊ" | passos lentos, como um relógio |
| 6 | 34,3–36,0 | "A casa inteira está no canal." | A câmera atravessa a soleira até o átrio com o compluvium aberto; cartão "CENA E CONCEITO · VÍDEO COMPLETO NO CANAL" | passos no mármore, eco, nota grave |

## O que mudou da direção recebida (e por quê)
- **Sem rosto de cansaço, de dor ou de senador.** O storyboard aprovado e o `outline.md` proíbem rosto de quem sofre e posto. Os planos de rosto viraram costas, sandálias e barras de toga; o senador de perfil virou a porta pesada que fecha.
- **Rosto do filho** (push-in): o boneco Kenney tem sorriso fixo, que destoa da fala. A câmera fica por cima do ombro dele e mostra a fila à frente.
- **Rosto do pai à luz do fogo:** virou a moeda de ouro com a luz do fogo da vizinha nela.
- **Corte de ação da toga**, **mosaico com água barrenta** e **átrio com compluvium** entraram como peças novas modeladas em primitivas.
- Sem imagem de espelho na água do átrio: a água só brilha.

## Fatos
Só o que o `scenes.json` do longo já diz (S01, S04, S05, S33–S35; formato de ficção histórica, ADR 055). Nenhuma data, número ou lei nova.
Ativos 3D: Kenney Mini Characters 2.0, CC0 (`renders/teste-3d/assets/FONTES.md`); casas, portas, pórtico, mosaico, moeda e fogo em primitivas próprias.
Voz sintética (Azure, Caio): avisar na descrição e no Studio.

## Arquivos
`short-v1/`: `voz.py` (falas; v1 em `voz-v1.py`/`voz-v1/`), `ritmo.py`, `cena.js` (v1 em `cena-v1.js`), `render.py`; saída em `short-v1/saida/v2.mp4`.

## Montagem da v2 (02/12)
`short-v1/saida/v2.mp4`: 1080x1920, 30 fps, 37,6 s, −14,1 LUFS, pico −1,3 dBFS, 65 efeitos; render de 62 min (3,3 s/quadro, sonda de CPU 0,136 antes).
Folha de contato `saida/folha-v2.jpg`. Ajustes feitos nos quadros de teste: sol vindo de trás da câmera (o pórtico estava no escuro), moeda sem raios
(parecia uma roda), mosaico mais afastado, selo "SEU PAI" na altura da cabeça dele, e planos de rosto trocados por costas e ombro.
**Pendente do dono:** assistir e ouvir (a pronúncia de "casa for sua" soa "forçua" no Whisper, não conferida de ouvido); moeda lê como ouro, mas escura no fogo;
a água do Tibre é barro liso, sem ondas. Nada aprovado, enviado nem agendado.
