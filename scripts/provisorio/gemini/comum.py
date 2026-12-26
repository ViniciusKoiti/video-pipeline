"""Gemini no Chromium do perfil do dono (`~/.cache/chrome-imagens`, CDP 9222). Use pelo .venv/bin/python do
projeto."""

from pathlib import Path

CDP = "http://127.0.0.1:9222"
DOWNLOADS = Path(
    "/home/viniciusk/snap/chromium/common/gemini-downloads"
)  # o Chromium do snap só grava dentro da home


def conectar(p):
    return p.chromium.connect_over_cdp(CDP)


def pagina_gemini(b):
    pgs = [x for x in b.contexts[0].pages if "gemini.google.com" in x.url]
    return pgs[0] if pgs else b.contexts[0].new_page()
