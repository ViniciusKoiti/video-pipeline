---
name: short-3d
description: Short vertical (9:16) em 3D low-poly feito no three.js (CPU local), com voz do Caio e efeitos do kit, a partir de um storyboard aprovado. Use quando o dono pedir um Short 3D ("vila dos pães", "pagar à vista", faroeste, mascote). Para clipes gerados por IA use `short-flow`; para Short técnico com animação de fluxo use `shorts-tec`.
---
# Short 3D (three.js)

Método tirado de `renders/banco-vila-paes/short-v1/` (43,5 s) e `renders/pagar-a-vista/short-v1/` (38,1 s, a referência atual). Copie a pasta mais recente como base; não reescreva do zero. Custo de API: zero (Azure só com pedido do dono na sessão, `CLAUDE.md` §8). Render só com pedido do dono (§8). A forma comum de todo Short (abertura, conflito, ritmo, trilha, legenda, área segura e fecho) está em `docs/forma-do-short.md` e vale aqui; os números entre parênteses abaixo apontam para os itens dela. As pastas de referência são anteriores a ela: legenda, cauda e música delas não servem de molde.

## Regras
- Nunca `vp approve`, agendar ou publicar. Entregue o caminho do MP4 e o texto do post no terminal.
- Nada em `data/episodes/` sem pedido. O Short mora em `renders/<nome>/` com `storyboard.md` e `short-v1/`.
- Voz sintética: avisar na descrição e no Studio. Ativos 3D só com licença registrada (ADR 007): Kenney é CC0, com `FONTES.md` e `SHA256SUMS`.
- Conteúdo de dinheiro é exemplo com hipótese declarada no rodapé, nunca recomendação de produto.

## Método (pare no primeiro passo que falhar)
1. **Lição e conta.** Uma frase com a regra que o espectador leva. Número sai de script (`conta.py`), nunca de cabeça. Fato com fonte primária lida (URL no storyboard); o que não foi lido vira hipótese. Conferir vigência de dado que muda (Selic, Copom, tabela do IR) e dizer a data.
2. **`storyboard.md`** com: elementos fixos (contador, rodapé, legenda em blocos de até 3 palavras dentro da área segura (5, 6), cenário, duelistas sem arma); tabela `# | tempo | fala | tela | contador | som`; tabela "ajustes sobre a direção recebida" (o que entrou, como e por quê); seção de som com a trilha (4); fatos com fonte. Orçamento: ~110 palavras para ~40 s (3). Primeiro quadro claro mostra o assunto, e o conflito vem na primeira cena, sem ré antes dele (1, 2). Resposta honesta ("depende") termina na pergunta que o espectador leva, com dois lados defensáveis; a ressalva vai ao rodapé ou dentro dela (7, 8). Mostrar ao dono e esperar o "pode montar".
3. **Falas** em `voz.py` (`FALAS = [(entrega, texto)]`): números por extenso, frases ligadas, `<short pause>` depois de dois-pontos que abrem pergunta, `hook` só na primeira, `invite` só na última, o resto `neutral`. Rodar `voz.py` (idempotente, Caio no `azure_speech`, nivela a −16 LUFS, Whisper local alinha as palavras). **Conferir o campo `ouvido` contra a fala**; palavra errada = refazer só aquela fala.
4. **Ritmo.** `ritmo.py` acelera (1,10), fixa pausas pelo texto, abertura sem voz (o primeiro som é efeito, curto) e fim na última palavra, com no máximo 0,5 s depois dela (9). Sai `narracao-final.wav` e `tempos-final.json`; a duração real manda, não a estimada. Medir as palavras por segundo em `tempos-final.json`: abaixo de 2,6, acelerar ou cortar pausa (3).
5. **Cena (`cena.js`).** Toda ação presa a uma palavra de `tempos-final.json`; `window.renderFrame(f)` não usa relógio. Efeitos como `[tempo, nome, dB, fim]` com nomes do `data/sfx/kit/sounds` (conferir no `catalogue.md`; efeito inexistente aborta o mix). Objeto parado vira uma malha por cor (`achatar`) para o render em CPU. Trilha baixa por padrão, misturada junto dos efeitos; sem ela, só com o motivo escrito no storyboard (4). A pergunta ou o cartão final entram junto com a fala (9).
6. **Quadros de teste antes do render inteiro:** `render.py quadros 0.1,3.2,… pasta` e olhar de verdade. Conferir: close do rosto (testar num quadro), boneco cortado na borda (esconder naquele plano), fumaça/confete 3D parecendo balão (desenhar em 2D), margens de rodapé, legenda e contador, legenda inteira acima de y=1420 (6), primeiro quadro claro (1), texto legível no celular.
7. **Render.** `cpu_probe()` ≤ 0,3 s (`CLAUDE.md` §3); um render por vez; lançar com `setsid -f nohup` (sessão que cai mata o render). Ritmo observado: ~1,6 s/quadro com desfoque em duas camadas, 17 min (CPU livre) a 30 min. `render.py video vN`; o nome nunca sobrescreve. Para corrigir trechos: `render.py quadros` do trecho, emenda por quadros e `render.py audio vN vNb`, sem render inteiro.
8. **Conferência.** `ffprobe` (1080x1920, 30 fps, duração = voz + no máximo 0,5 s), −14 LUFS e pico −1,5 dBTP, folha de contato dos quadros, `ouvido` do Whisper contra o roteiro. Registrar no storyboard "o que mudou na montagem" e o que ficou pendente.

## Entrega
Caminho do MP4, duração, número de efeitos, tempo de render, defeitos conhecidos e pendências do dono (assistir e ouvir; dado com data que pode mudar). Título em CAIXA ALTA com força nas duas primeiras palavras (preferência registrada do dono). Ofereça o parecer da `duvida-cega` e o pacote do Postiz só quando ele pedir.
