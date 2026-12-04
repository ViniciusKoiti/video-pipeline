# Forma de todo Short e Reel (9:16)

Decisão do dono de 2026-12-03, tirada da crítica do `renders/banco-vila-paes/short-v1/` e conferida nos arquivos
dele. Vale para todo vídeo vertical curto, qualquer que seja o motor: Short 3D (`short-3d`), clipes do Flow
(`short-flow`), Short técnico (`shorts-tec`, `short-diario`), Short cortado de um longo e Reel de nicho
(`roteiro-explicativo`). A skill de cada formato detalha como cumprir; onde ela disser o contrário, vale este
arquivo. Exceção só por decisão do dono escrita no storyboard, no roteiro ou no plano, com o motivo.

Os itens 2 e 9 são conselho geral de Shorts, sem curva medida no canal: anote no storyboard que o vídeo os segue,
para a leitura de 7 e 28 dias comparar.

## Abertura

1. **Primeiro quadro claro e legível.** Nada de tela preta, cena escura ou feixe de luz no escuro: o assunto
   aparece iluminado no quadro 0. A primeira frase diz o que está em jogo, de forma concreta, e não uma frase
   abstrata que só faz sentido depois. Base: ADR 028 (o Reel se decide nos 2 primeiros segundos) e os testes de
   abertura do `edicao-de-roteiro`. "Você" continua como pergunta ou hipótese, nunca como fato sobre quem assiste.
2. **Conflito na primeira cena, até ~5 s.** O que pode dar errado é dito antes da premissa; a premissa vem depois,
   só no necessário. Nada de ré, flashback ou "volta um pouco" antes de o conflito aparecer. No v1 da vila, o
   conflito chegava aos 18,9 s de 43,5 s (43%) e a ré entrava aos 2,8 s.

## Voz e som

3. **Ritmo da voz final entre 2,6 e 3,3 palavras por segundo**, a faixa medida nos Shorts do canal (palavras do
   roteiro ÷ tempo entre o início da primeira e o fim da última palavra). Abaixo disso, acelerar a voz ou cortar
   pausa; nunca esticar a cena. Nenhuma fala tem silêncio de 0,5 s ou mais no meio, salvo pausa planejada no
   storyboard (a conferência é a do passo 7 do `short-diario`). No roteiro, o orçamento é de ~110 palavras para
   ~40 s. O v1 da vila ficou em 2,5.
4. **Trilha baixa por padrão**, abaixo da voz e fora dos instantes em que um efeito sonoro pesa (ADR 035). Sem
   música, só com o motivo escrito. Faixa do `data/music/catalog.json` (skill `trilha`), aprovada pelo dono no
   gate 3. Faixa da Biblioteca de Áudio do YouTube só vale no YouTube: o corte para o Reel sai sem ela ou com faixa
   de licença registrada para esse uso. Onde a montagem ainda não mistura música (`vp short juntar`), o plano é
   entregue e a mistura fica registrada como pendente.

## Legenda

5. **Blocos de até 3 palavras, com a palavra falada destacada** (ADR 023: caixa alta, contorno grosso, palavra
   falada em amarelo, troca seca). Uma palavra por vez não vale: com fala pausada, quebra o raciocínio e deixa o
   vídeo mais lento. O texto é o do roteiro, nunca o do reconhecedor. Vale onde houver legenda queimada (o
   `motion-video` dos Shorts técnicos ainda não tem).
6. **Legenda e textos dentro da área segura** (ADR 014, quadro 1080×1920: topo 288 px, base 500, direita 140,
   esquerda 60). Em px: a legenda inteira, com contorno, termina acima de y=1420, onde o YouTube põe nome do
   canal, descrição e botão de áudio, e longe da coluna de botões à direita. O v1 da vila centrava a legenda em
   y=1450. Conferir num quadro de teste antes do render.

## Fecho

7. **Ressalva no rodapé ou dentro da pergunta final**, nunca como frase solta logo depois do ponto alto ("na vida
   real é mais bagunçado"), que soa como aviso de fim e esfria o vídeo. A honestidade não sai: a hipótese do
   modelo vai declarada no rodapé ou vira parte da pergunta.
8. **Pergunta final com dois lados defensáveis**, ligada à vida de quem assiste. Se quase todo mundo responderia
   igual, ou a resposta é moralmente óbvia ("festa ou forno?"), reescreva: ninguém comenta o óbvio. Provocar sem
   bronca, sem sermão e sem diminuir o que a pessoa sente (público do canal, `CLAUDE.md` §1). Vale quando o único
   pedido do Short é a pergunta (um pedido só, ADR 028); o Short cortado de um longo continua fechando com o
   personagem chamando para o canal (`CLAUDE.md` §4).
9. **O vídeo termina na última palavra.** No máximo 0,5 s de imagem depois dela, sem quadro parado nem efeito
   sozinho no fim. Texto que precisa de tempo de leitura (a pergunta, o cartão final) entra na tela junto com a
   fala, não depois. O v1 da vila ficava 1,5 s parado com um sino.
