# Reproduzir o episódio Americanas (v4)

A v4 corta as pausas entre frases (a fala não muda), tira os rostos e refaz a auditoria, a maleta e o som. A v3 continua reproduzível pelo ZIP `americanas-projeto-v3.zip`. Os passos abaixo geram `saida/v4/`.

1. `python3 ritmo.py` lê `tempos.json` e grava `ritmo.json` (nós de tempo, cortes de áudio e total de quadros: 2787 a 24 fps). Também grava `legenda.json` com o campo `exibe` (legenda em algarismos); o original fica em `legenda-v3.json`.
2. `/home/viniciusk/projetos/auto-play/.venv/bin/python som.py` (NumPy e SoundFile) gera `saida/v4/mix-final.wav`. Ele remove o meio de cada pausa; trilha e efeitos seguem o tempo lógico. Com `STEMS=1` grava também a trilha e a voz separadas, para medir.
3. `python3 render_gpu.py --start A --stop B` gera cada parte `saida/v4/imagem-A-B.mp4`. Use partes de 200 quadros. A GPU do Chrome do Windows pode falhar com pouca memória: encerre as instâncias sobrantes (com `americanas-render` no perfil) e refaça a parte.
4. `/home/viniciusk/projetos/auto-play/.venv/bin/python finalizar.py` junta as partes e o áudio, valida o MP4 e grava `saida/v4/americanas-final.mp4` e `conferencia.json`. Com `--som` troca só o áudio.
5. `python3 folha.py` (requer Pillow) grava `saida/v4/folha-de-quadros.jpg` a partir do próprio MP4.

O motor de cena lê `ritmo.json`: cada quadro amostra o tempo lógico correspondente (`cena.js`). Os rostos (`rostos.js`) não entram mais no render.

## Histórico (v3)


A edição v3 inclui os oito segmentos de imagem usados no MP4, a cena Three.js, os atores e suas texturas, fontes, runtime JavaScript, efeitos, locução editada e a mixagem PCM final. O render usa a legenda sincronizada já calculada em `legenda.json`. Cada instante é acessado pelo número do quadro, a 24 fps.

## Gerar o master

Descompacte o ZIP em um diretório de trabalho. Para remontar o MP4, use FFmpeg, ffprobe e Python 3.11 ou superior dentro da pasta extraída.

```sh
python3 finalizar.py
python3 folha.py
```

Esse comando de montagem usa os segmentos arquivados e a mixagem desta edição. A folha de quadros requer Pillow. O resultado fica em `saida/americanas-final.mp4`, com a folha de quadros e a conferência técnica na mesma pasta. Para editar os planos e renderizá-los, o motor de GPU usa WSL e abre uma instância temporária de Chrome do Windows e serve os ativos por loopback. No Linux com Playwright e o Chromium Headless Shell do acervo local, `python render.py video` com o Python do auto-play também está disponível para gerar imagens.

Para gerar imagens de novo após editar os objetos ou a câmera, use os limites de quadro 0, 336, 696, 1008, 1368, 1728, 2016, 2472 e 2928. Por exemplo, `python3 render_gpu.py --start 2016 --stop 2472` gera apenas os 19 segundos da sétima cena. O finalizador junta as oito partes quando todas estão presentes.

## Editar

As frases de voz aprovadas estão em `narracao.json`. O arquivo `tempos.json` guarda as tomadas, e `legenda.json`, as palavras que a montagem lê. A direção e as referências editoriais estão em `direcao-animacao.md`. As seis reações em close são dirigidas em `rostos.js`.

A mixagem arquivada já contém locução e efeitos. Para remontar o som a partir de `voice/voz.wav`, rode `som.py` no ambiente do auto-play com NumPy e SoundFile. Em um master existente, `python3 finalizar.py --som` aplica a nova mixagem e copia a imagem codificada. Para ressintetizar a voz, `voz.py` e `tomadas.py` usam o Kokoro-82M e a voz pf_dora no cache local. O alinhador de `conferir.py` requer o repositório auto-play no PYTHONPATH e o Whisper Small já instalado. Uma locução diferente requer alinhar novamente as palavras antes de renderizar.
