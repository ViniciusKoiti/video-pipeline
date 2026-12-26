# Scripts do Muse (provisórios)

Automação da aba do muse.ai no Chromium do perfil do dono (`~/.cache/chrome-meta`, CDP 9223), refeita em 2026-12-09
depois de o scratchpad ser limpo duas vezes. Abrir o navegador:
`setsid -f /snap/bin/chromium --remote-debugging-port=9223 --user-data-dir=$HOME/.cache/chrome-meta --no-first-run https://muse.ai/`.
Rodar com `.venv/bin/python scripts/provisorio/muse/<script>.py` (sem `-I`, que tiraria esta pasta do caminho de import do `comum.py`).
A cota do Muse é semanal; os termos estão em `data/benchmarks/termos-muse.md`. Nunca tocar em "Upgrade".

Vídeo pronto: o `midias.py` lista só a miniatura (`img`); rode `abrir.py <src-da-miniatura> <print.png>` para abrir o
player e pegar o `blob:` do vídeo, e então `baixar.py`. O avatar animado do Muse também é um `video` (480x480, ~5 s):
ignore-o.
