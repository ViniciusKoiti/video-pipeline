# Ep. 5: Banco Panamericano (Short/Reel 3D 9:16): entrega (versão de 21/12, depois das revisões)

**Estado:** vídeo refeito com a decisão do dono (Master com R$ 50 bi), os ajustes das revisões de imagem, texto e som, o cenário do pacote Quaternius e o close nos rostos (item 11). Nada foi publicado, agendado, commitado ou enviado. Falta a revisão do dono (gate 4).

## Arquivos
- `video-final-9x16.mp4`: 1080×1920, H.264/AAC, 24 quadros/s, 128,08 s, −14,1 LUFS, LRA 3,3 LU, pico verdadeiro −1,2 dBTP, 80 MB. sha256 `6401c948f03dc03c0f70dc74e6dedb9d343c7d0327bc16a781fe248990c31e1a` (anteriores: `134f56de…0034d` em `versoes-anteriores/video-final-9x16-antes-ajuste-figurantes.mp4` e `65190197…8845` em `…-antes-correcao.mp4`).
- `previa-bloco1-15s.mp4`: primeiros 15 s, mesma imagem e som (−14,0 LUFS, pico −1,2 dBTP). sha256 `e9286188b1b462304cc8088138cb40a5ca513dca7a20fae6a2f917410e726ebd` (anteriores `6eec28a5…c26b` e `fa8b053f…2d10`, em `versoes-anteriores/`).
- `legendas.srt` (pt-BR; as mesmas gravadas no vídeo), `descricao.txt`, `fontes.md` (25 fatos, 13 lacunas, 23 fontes), `alteracoes-factuais.md`, `licencas.md`. As revisões (`revisao-imagem-texto.md`, `revisao-som.md`) são de outros revisores e não foram alteradas.
- Na pasta acima: `facts.json`, `outline.md`, `scenes.json`, `direcao-animacao.md`, `roteiro.tsv`, `fontes/`, scripts (`cenas5.py`, `cidade.py`, `malhas.py`, `preparar_quaternius.py`, `gerar_expressoes5.py`, `quadro5.py`, `renderizar5.py`, `mixar5.py`, `medir_som.py`) e `audio/registro-sons.json`.

## O que mudou nesta versão
1. **Master com R$ 50 bi** (decisão do dono): fala ("uns cinquenta bilhões"), HUD ("~R$ 50 BI"), placa da torre, legenda, `descricao.txt`, `scenes.json`, `outline.md`, `direcao-animacao.md`. O ep. 1 não foi mexido (continua R$ 47 bi). **Nenhuma das 22 fontes abertas traz R$ 50 bi para o Master: lacuna L06 aberta em `fontes.md`.** O número depende do ep. 1 e do dono.
2. **Legenda "Em 2010oito"**: era erro da conversão de números ("dois mil e dez" casava dentro de "dois mil e dezoito"). Corrigido na origem; o vídeo e o `.srt` dizem "Em 2018,". **Selo "✓" quebrado**: trocado por um visto desenhado com peças, acima do telhado da garagem; "SUA GARAGEM" aparece inteiro e legível.
3. **Emprestou 2,5 e depois 4 bi**: a fonte sustenta R$ 2,5 bi como empréstimo (F11) e ~R$ 4 bi como dívida (F15, só Estadão). A fala da comparação agora diz "a dívida chegou a cerca de quatro bilhões"; o HUD mostra "EMPRÉSTIMO DO FGC R$ 2,5 BI" e passa para "DÍVIDA COM O FGC ~R$ 4 BI" junto da fala.
4. **Selo "NOV/2010" com R$ 4,3 bi**: `garantia`, `socorro` e `emprestimo` agora têm "2010–2011"; o R$ 4,3 bi (16/02/2011) só aparece com "FEV/2011" no plano `rombo`.
5. **Condenação**: "Em 2018, a Justiça Federal condenou, em primeira instância, sete ex-dirigentes do banco."
6. **Peça atravessando boneco**: dinheiro (`truque`) e maleta (`bonus`) saíram da frente da cabeça e do rosto; moedas do BTG passam abaixo do rosto do Silvio; o carro vermelho não passa mais pelas pernas do vizinho (vizinho mais longe, carro para antes dele).
7. **Trechos parados**: `emprestimo` (moedas em fluxo, coluna da dívida crescendo, câmera que avança, Silvio andando), `compara` (torre cresce durante quase toda a fala, moedas caindo, câmera sobe) e `convite` (prédios sobem em sequência, câmera avança). Movimento médio entre quadros: emprestimo 3,1; compara 2,0; convite 5,6 (média do vídeo 4,0, na mesma escala).
8. **Correção da minha nota**: o letreiro "SUA GARAGEM" não era cortado pela borda. O que o cobria era o selo "✓" (a fonte Lato não tem o caractere) e, depois, o ajuste automático de letreiros, que o empurrava para trás de um pilar quando a câmera levava a garagem à borda esquerda. Os dois foram resolvidos (ver `alteracoes-factuais.md`).

9. **Ajuste final (rodada 3):** o rótulo BANCO MASTER agora cabe inteiro no quadro (prédio em x 2,9 e zoom do fecho menor); o motor desce sob a voz em cada janela com fala (100 ms: mediana −21 dB, pior −12 dB, limite −8 dB); a fala `condenados` leva −5 dB acima de 2,5 kHz só na mistura (voz e texto iguais).

10. **Motor e base grave retirados (pedido do dono, 21/12):** o vídeo não leva mais o motor do carro nem a base grave de 55/82 Hz (o zumbido contínuo). Só voz + efeitos do SFX Kit (CC0). A imagem é a mesma (vídeo copiado, sem novo render); só o áudio foi refeito (`mixar5.py` sem as duas linhas). As versões anteriores estão em `../versoes-anteriores/`. As medições da tabela de som abaixo e o pico de −1,3 dBTP são da versão com motor e base; não foram refeitas.

11. **Cenário novo e close nos rostos (21/12, pedidos do dono):** (a) prédios, calçada, rua, muros e lajes vêm do pacote **Downtown City MegaKit [Standard] (Quaternius, CC0 conferida na página e no `License_Standard.txt` do pacote)**; registro completo em `licencas.md`. Cofre, balança, moedas, caixas, letreiros e HUD ficam como estavam (peças originais), e os postes de rua são peças originais porque o pacote não tem postes de luz. (b) **Carros retirados**: no plano `banco` as quatro carrinhos que cruzavam a rua saíram (ficam a fila de pessoas e as setas verdes de lucro); no plano `carro` o carro vermelho que ia da garagem ao vizinho saiu (ficam a chave passando ao vizinho, o dinheiro voltando, o papelão com a foto na garagem e o visto verde). A fala continua dizendo "carro"; o vídeo não mostra mais um. O pacote não tem carros e nenhum de outra origem foi usado. (c) **Expressões e close:** Silvio e o diretor ganharam as seis expressões (`gerar_expressoes5.py`, mesmos alvos do vendedor e do viajante), todos os planos com gente usam uma expressão da cena (`SHOT_EXPR`) e 11 planos têm close no rosto (`CLOSE`), em câmera baixa e o ator virado para a tela; em cinco planos o rosto balança de leve e a câmera empurra devagar para não ficar parado. Os efeitos de som e a voz não mudaram (o motor e a base já tinham sido retirados). Sem os dois efeitos que dependiam do cenário: nenhum; o "papelão do carro" (34,6 s) e o "visto verde" (36,7 s) seguem, porque o papelão e o visto continuam na tela. (d) Os arquivos anteriores estão em `../versoes-anteriores/*-antes-quaternius.mp4`.

## Som (medido no arquivo novo, contra a voz, só onde a voz fala, antes da normalização)
| Item | Antes (revisor) | Agora |
|---|---|---|
| Motor do carro (29,0–31,6 s), só o efeito | +3,4 dB com a base; chiado igual ao da voz | **−14,1 dB** abaixo da voz; passa-baixa em 1,2 kHz, ruído 3× menor, acima de 1,5 kHz **−52,9 dB** |
| Metal do cofre (0,2 s) | −4,6 dB | **−19,5 dB** (volume 0,55 → 0,16) |
| Sub drop sobre "4,3 bilhões" (75,45 s) | −4,0 dB | **−22,7 dB** (0,55 → 0,17); acima de 1,5 kHz −85,6 dB |
| Impacto do fecho | −1,6 dB | **−29,6 dB** (0,40 → 0,12) e deslocado de 119,0 s para 118,7 s, na emenda antes de "Balanço bonito" |
Medida com o mesmo critério para os três efeitos que o kit manda não usar sobre fala (`under_voiceover_db`: −8, −8 e −7): todos ficam mais de 15 dB abaixo. A base grave (55 e 82 Hz) continua em volume 0,10 e fica a −6 a −11 dB da voz nessas janelas. O salto de 2,4 LU em "O socorro veio do mesmo FGC" foi atacado com −2 dB só nessa fala (na mistura; a voz gerada não mudou) e moedas mais baixas. Também o martelo foi alinhado à palavra "condenou" (106,8 s). Não ouvi o resultado: medi.

**Fica como está, por decisão de escuta do dono:** pausas de 0,13 a 0,25 s entre frases e a base sem trilha (o dono pode pedir trilha livre, não a da Biblioteca do YouTube).

## O que ainda depende de fonte que não consegui abrir
- **R$ 50 bi do Master**: sem fonte aberta nesta apuração; os PDFs do FGC deram HTTP 403 e o ep. 1 diz 47.
- **R$ 4 bi de dívida com o FGC**: só o Estadão (IstoÉ Dinheiro, Gazeta do Povo).
- "Quinze anos antes do Master" e "o mesmo FGC": vêm do ep. 1.
- Recursos das condenações de 2018: nada achado.

## O que falta
- Revisão do dono (gate 4). Ninguém ouviu o vídeo novo; a imagem foi vista em quadros e medida, o som foi medido.
- Marcar "conteúdo sintético/alterado" no YouTube Studio, à mão.
- A lista dos 5 episódios do post não foi escrita (sem os links dos outros).
- Licenças: a fonte Lato (OFL) e as expressões faciais do MPFB (CC0 declarado, arquivo não aberto) seguem com a pendência formal do ep. 3.
- Duração: 128 s contra ~118 s do roteiro.
- Correção do item 27 do dono (21/12/2026): olhos abertos nas expressões do Silvio e do diretor (e do figurante e da viajante), figurante de fundo e rosto verde-amarelo retirados do close do socorro, viajante com lábios e dentes, sete efeitos 3 dB mais baixos e nível dos dois efeitos estéreo acertado; quadros em `correcao-quadros/`, medidas em `medir_janelas.py`.
- Ajuste do item 27, figurantes e franja (21/12/2026): a pele dos figurantes amarelo-esverdeados da fila voltou ao tom natural (o tom da fila pinta só a roupa, `estudio.py`/`cenas5.py`), a manga "vazada" da viajante era o debrum laranja e o logotipo da camiseta borrados nas cores por vértice (blusa agora lisa, mesma cor) e o cabelo dela passou de `bob01` (franja sobre um olho) para `long01`, com os dois olhos à mostra; quadros em `ajuste-figurantes-quadros/`, script `ajustar_figurantes5.py`.
