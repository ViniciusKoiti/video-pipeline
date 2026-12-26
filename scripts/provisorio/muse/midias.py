"""Lista imagens grandes e vídeos da aba: midias.py [conhecidos.txt] (com arquivo, só os novos)"""

import sys
from pathlib import Path

from comum import aba
from playwright.sync_api import sync_playwright

conhecidos = set(Path(sys.argv[1]).read_text().split()) if len(sys.argv) > 1 else None
with sync_playwright() as p:
    b, pg = aba(p)
    imgs = pg.eval_on_selector_all(
        "img",
        "els => els.filter(e => e.naturalWidth >= 400)"
        ".map(e => ['img', e.currentSrc||e.src, e.naturalWidth, e.naturalHeight])",
    )
    vids = pg.eval_on_selector_all(
        "video",
        "els => els.map(e => ['video', e.currentSrc||e.src, e.videoWidth, e.videoHeight, e.duration])",
    )
    for m in imgs + vids:
        if conhecidos is None or m[1] not in conhecidos:
            print(*m)
