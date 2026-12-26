"""Google Flow no Chromium do perfil do dono (`~/.cache/chrome-imagens`, CDP 9222). Pelo .venv/bin/python do
projeto."""

from pathlib import Path

CDP = "http://127.0.0.1:9222"
DOWNLOADS = Path(
    "/home/viniciusk/snap/chromium/common/flow-downloads"
)  # o Chromium do snap só grava dentro da home


def conectar(p):
    return p.chromium.connect_over_cdp(CDP, timeout=120000)


def aba_flow(b, url=None):
    pgs = [x for x in b.contexts[0].pages if "flow.google.com" in x.url or "labs.google" in x.url]
    pg = pgs[0] if pgs else b.contexts[0].new_page()
    if url:
        pg.goto(url, wait_until="domcontentloaded", timeout=60000)
    return pg
