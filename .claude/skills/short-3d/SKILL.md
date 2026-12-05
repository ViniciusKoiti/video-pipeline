---
name: short-3d
description: Short vertical (9:16) em 3D low-poly feito no three.js (CPU local), com voz do Caio e efeitos do kit, a partir de um storyboard aprovado. Use quando o dono pedir um Short 3D ("vila dos pães", "pagar à vista", faroeste, mascote). Para clipes gerados por IA use `short-flow`; para Short técnico com animação de fluxo use `shorts-tec`.
---
# Short 3D (three.js)

Método tirado de `renders/banco-vila-paes/short-v1/` (43,5 s) e `renders/pagar-a-vista/short-v1/` (38,1 s, a referência atual). Copie a pasta mais recente como base; não reescreva do zero. Custo de API: zero (Azure só com pedido do dono na sessão, `CLAUDE.md` §8). Render só com pedido do dono (§8).

## Regras
- Nunca `vp approve`, agendar ou publicar. Entregue o caminho do MP4 e o texto do post no terminal.
- O Short novo mora em `data/episodes/3d/<id>/` com `storyboard.md` e `short-v1/` (ADR 068): o texto entra no Git; voz, mídia e render ficam fora. Os anteriores seguem em `renders/<nome>/`. Script que ache a raiz por `parents[n]` precisa de um nível a mais.
- Voz sintética: avisar na descrição e no Studio. Ativos 3D só com licença registrada (ADR 007): Kenney é CC0, com `FONTES.md` e `SHA256SUMS`.
- Conteúdo de dinheiro é exemplo com hipótese declarada no rodapé, nunca recomendação de produto.

## Método (pare no primeiro passo que falhar)
1. **Lição e conta.** Uma frase com a regra que o espectador leva. Número sai de script (`conta.py`), nunca de cabeça. Fato com fonte primária lida (URL no storyboard); o que não foi lido vira hipótese. Conferir vigência de dado que muda (Selic, Copom, tabela do IR) e dizer a data.
2. **`storyboard.md`** com: elementos fixos (contador, rodapé, legenda por palavra, cenário, duelistas sem arma); tabela `# | tempo | fala | tela | contador | som`; tabela "ajustes sobre a direção recebida" (o que entrou, como e por quê); seção de som; fatos com fonte. Orçamento: ~98 palavras para ~40 s. Primeiro quadro mostra o assunto. Resposta honesta ("depende") termina na pergunta que o espectador leva. Mostrar ao dono e esperar o "pode montar".
3. **Falas** em `narracao.json` na pasta do Short em `data/episodes/` (`{"language": "pt-BR", "lines": [{"scene": "f1", "text": "...", "delivery": "hook"}, ...]}`): números por extenso, frases ligadas, `<short pause>` depois de dois-pontos que abrem pergunta, `hook` só na primeira, `invite` só na última, o resto `neutral`. Em ordem: `vp short checar`, `vp short voz <pasta> <narracao.json> --voz azure_speech` e `vp short palavras <pasta> <narracao.json>` (nivela a −16 LUFS, tira o silêncio das pontas e alinha cada palavra com o Whisper local; fala curta demais recebe ganho direto, com aviso). **Conferir o `ouvido` contra a fala**; palavra errada = `vp short voz ... --refazer <falas>` só dela. Não escreva `voz.py` novo.
4. **Ritmo** em `pausas.json` na mesma pasta: `velocidade` (1,10 na referência), `pausa_ms`, `abertura_ms` (sem voz: o primeiro som é efeito), `depois_ms` por fala, `pausas` (`fala`, `ordem`, `ms`) e `comecos` (palavra que o reconhecedor adiantou). `vp short ritmo <pasta> <narracao.json> --saida <pasta>/short-v1` grava `narracao-final.wav` e `tempos-final.json`; a duração real manda, não a estimada. Resolva as `atenção` (2,6 a 3,3 palavras/s; até 500 ms depois da última palavra) ou diga ao dono por que ficaram. Não escreva `ritmo.py` novo.
5. **Cena (`cena.js`).** Toda ação presa a uma palavra de `tempos-final.json`; `window.renderFrame(f)` não usa relógio. Efeitos como `[tempo, nome, dB, fim]` com nomes do `data/sfx/kit/sounds` (conferir no `catalogue.md`; efeito inexistente aborta o mix). Objeto parado vira uma malha por cor (`achatar`) para o render em CPU. Sem música quando a tensão fica com relógio, tambor e silêncio.
6. **Quadros de teste antes do render inteiro:** `render.py quadros 0.1,3.2,… pasta` e olhar de verdade. Conferir: close do rosto (testar num quadro), boneco cortado na borda (esconder naquele plano), fumaça/confete 3D parecendo balão (desenhar em 2D), margens de rodapé, legenda e contador, texto legível no celular.
7. **Render.** `cpu_probe()` ≤ 0,3 s (`CLAUDE.md` §3); um render por vez; lançar com `setsid -f nohup` (sessão que cai mata o render). Ritmo observado: ~1,6 s/quadro com desfoque em duas camadas, 17 min (CPU livre) a 30 min. `render.py video vN`; o nome nunca sobrescreve. Para corrigir trechos: `render.py quadros` do trecho, emenda por quadros e `render.py audio vN vNb`, sem render inteiro.
8. **Conferência.** `ffprobe` (1080x1920, 30 fps, duração = voz + cauda), −14 LUFS e pico −1,5 dBTP, folha de contato dos quadros, `ouvido` do Whisper contra o roteiro. Registrar no storyboard "o que mudou na montagem" e o que ficou pendente.

## Entrega
Caminho do MP4, duração, número de efeitos, tempo de render, defeitos conhecidos e pendências do dono (assistir e ouvir; dado com data que pode mudar). Título em CAIXA ALTA com força nas duas primeiras palavras (preferência registrada do dono). Ofereça o parecer da `duvida-cega` e o pacote do Postiz só quando ele pedir.
