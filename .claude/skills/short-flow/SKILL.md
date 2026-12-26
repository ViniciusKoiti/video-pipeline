---
name: short-flow
description: Short vertical (9:16) contado em clipes do Google Flow, com vozes e personagens do modelo, montado no ffmpeg. Use quando o dono pedir uma história, cena ou luta musical em anime gerada no Flow. Para 3D feito no three.js use `short-3d`.
---
# Short com clipes do Google Flow

Método tirado de `renders/teste-elenco-flow/` (clipe 1) e `renders/teste-elenco-flow/historia-v1/` (clipes 2 a 4, `montar.py`) e do piloto `data/episodes/flow-piloto-colheita/`. Termos e direitos: `data/benchmarks/termos-google-flow.md`. A forma comum de todo Short (abertura, conflito, ritmo, trilha, legenda, área segura e fecho) está em `docs/forma-do-short.md` e vale aqui; o `montar.py` de referência é anterior a ela na legenda (uma palavra por vez, em y=1450) e não serve de molde nesse ponto.

**Luta ou duelo cantado em anime:** leia [anime.md](anime.md) antes do roteiro; ele troca o visual PS2, a legenda em blocos e o contador pela receita dele.

## Regras
- O Short novo mora em `data/episodes/flow/<id>/` (ADR 068): roteiro, `geracao.txt` e scripts entram no Git; clipes, voz e render ficam fora.
- **Crédito é gasto.** Peça autorização antes de gerar e diga o custo. Nunca comprar crédito nem mudar de plano (`CLAUDE.md` §2.1). Máximo 2 tentativas por clipe sem nova autorização. Registre cada geração em `geracao.txt` (data, modelo, resolução, tentativa, créditos mostrados no "Aprovar").
- Nada publicado sem o dono. Ativo `Generated`, `provider: original`, `media: clip` (emenda de 2026-11-26 da ADR 007). Uso comercial sem liberação escrita é decisão de risco do dono. Descrição e Studio com rótulo de conteúdo sintético.
- Custos observados: 360p = 10 créditos por clipe de 10 s; 720p = 30. A cota real por ciclo é desconhecida (ver "Saldo").

## Método
1. **Roteiro em `roteiro.md`:** resumo (clipe, o que acontece, falas, créditos), falas exatas (texto que a legenda usará), **bloco fixo** (estilo, personagens, cenário, colado sem mudança em todo prompt), **rodapé fixo** (uma pessoa fala por vez, sotaque, "sem texto na tela, sem música") e um miolo por clipe com 3 cenas de ~3 s mais 1 s sem fala. O clipe 1 abre claro, com o conflito dito nele (itens 1 e 2 da forma comum). O "sem música" do rodapé é para o Flow não compor: a trilha entra na montagem (item 4). Falas de no máximo 9 palavras, números por extenso, uma pessoa por vez. Escreva a pronúncia no rodapé (ex.: "juros" = "ZHOO-roos", "à vista" = "ah VEES-tah"). Texto na tela nunca vem do Flow: contador, rodapé e legenda entram na edição. Mostrar ao dono e esperar o "pode gerar".
2. **Gerar o clipe 1 primeiro** (só texto, 360p, 1 tentativa) e conferir antes de seguir. Se o clipe 2 destoar muito do 1, pare e decida com o dono antes de gastar mais.
3. **Chromium do perfil logado:** `setsid -f /snap/bin/chromium --remote-debugging-port=9222 --user-data-dir=$HOME/.cache/chrome-imagens about:blank`; esperar `/json/version`. Playwright só pelo `.venv/bin/python` do projeto, via `connect_over_cdp`. Gerar pelo chat do agente do Flow e clicar "Aprovar"; a posição dos botões muda com a altura da janela, então confirme por captura. O clipe novo é o primeiro quadro da biblioteca. Baixar "360p tamanho original" com `Browser.setDownloadBehavior` na **mesma sessão CDP** do clique, numa pasta dentro da home. Ao terminar, `Browser.close` por CDP depois de conferir em `/json/list` que só há páginas suas.
4. **Conferir cada clipe antes do próximo** com a skill `conferir-video`: a linha `cortes` dá os tempos e a folha, as imagens (no clipe cru, tamanho, volume e silêncio apontados são esperados). Cortes nos tempos pedidos, roupa e rosto iguais aos anteriores, nenhum texto na tela, defeitos anotados (barras pretas, barba nova, estilo mais liso). Falas: Whisper local **às cegas** quando `cpu_probe()` ≤ 0,3 s, comparando por som ("cem" e "sem" são homófonos e o Whisper escreve qualquer um); sem Whisper, a escuta do dono é a verificação, e diga que as falas não foram conferidas. Timbre entre clipes só se confere pela escuta do dono.
5. **Montagem (`historia-v1/montar.py` como molde; subcomandos `tempos`, `ass`, `render`, `amostra <s>`):**
   - Cortes no fim da última palavra mais o silêncio; o último clipe termina no máximo 0,5 s depois da última palavra (item 9). Legenda do **texto do roteiro** em blocos de até 3 palavras com a palavra falada destacada (item 5), com o tempo por palavra de `match_words`/`script_words` sobre o reconhecimento do Whisper; palavra que o Whisper não ouviu fica estimada e é conferida na escuta. Medir as palavras por segundo do resultado (item 3): abaixo de 2,6, cortar silêncio entre falas.
   - Visual PS2: área para 270x480 → `lutrgb` 4 bits por canal → `noise=alls=9:allf=t` → `eq=saturation=1.12:contrast=1.08` → ampliar 1080x1920 por vizinho. Defeito de enquadramento se corrige com `crop` e ampliação no trecho.
   - Contador e rodapé (a hipótese de taxa vai declarada), legenda na fonte Inter (ASS, `\an5\pos`) inteira acima de y=1420 e longe da margem direita de 140 px (item 6).
   - Áudio: ganho por clipe para −18 LUFS, trilha baixa por baixo das vozes (item 4), mix final em −16 LUFS e `alimiter=limit=0.84`, fades de 30 ms. Meta de −14 LUFS estoura o pico nesse material.
   - Entregar `saida/vN.mp4` (mestre) e `vN-leve.mp4` (crf 25, para assistir). MP4 não vai ao Git.
   - Conferir o mestre com a skill `conferir-video` e `--lufs -16`; cada `OLHAR` é corrigido ou explicado ao dono na entrega.
6. **Registrar** em `geracao.txt`: créditos totais, tentativas, transcrições, cortes, defeitos e a montagem.

## Saldo e custo
- Saldo: menu da conta (avatar PRO, canto superior direito do Flow) mostra "N créditos" e a data de redefinição; "Gerenciar assinatura" mostra o plano e o preço. Plano do dono em 01/12: Google AI Pro 5 TB, R$ 96,99/mês, que também paga armazenamento e outros benefícios.
- Ao reportar custo, separe: créditos do Flow (verificado), valor proporcional à mensalidade (estimativa, porque nada foi comprado a mais), uso do Claude (equivalente em API pelo `usage` da sessão; a fração real do plano só o `/usage` do dono mostra). Retorno por views: RPM de Shorts é estimativa de terceiros e não paga antes do YPP.

## Limites conhecidos (não prometa o contrário)
- Só texto não trava rosto nem estilo entre clipes; roupa e adereços seguem, a cara e o grau de "low-poly" derivam. Nenhuma ficha de personagem em imagem foi testada na história de 4 clipes; no piloto de 26/11 a ficha (`ficha-camponesa.jpg`, imagem gerada) segurou a continuidade de vídeo para vídeo. A ajuda oficial diz que vídeo pode ser ingrediente, mas o pedido de 26/11 foi recusado: **não retestado**.
- As vozes vêm do modelo; a mesma descrição pode soar diferente entre clipes. Se o dono precisar de voz estável, o caminho é TTS por personagem (Azure), ainda não testado.
- O Flow ignora parte do que se pede (cesta no balcão, forno sumindo no plano aberto, casa de época errada); registre e deixe o dono decidir se vale gastar mais crédito.
