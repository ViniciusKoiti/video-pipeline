"""Clica na miniatura de um vídeo pronto e lista os vídeos da aba: abrir.py <src-da-miniatura> <print.png>

O Muse mostra o vídeo pronto como <img>; o <video> com o blob só aparece depois do clique
(midias.py lista a miniatura).
"""

import sys

from comum import aba
from playwright.sync_api import sync_playwright

src, shot = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b, pg = aba(p)
    pg.bring_to_front()
    pg.locator(f"img[src='{src}']").last.click()
    pg.wait_for_timeout(4000)
    pg.screenshot(path=shot)
    vids = pg.eval_on_selector_all(
        "video", "els => els.map(e => [e.currentSrc||e.src, e.videoWidth, e.videoHeight, e.duration])"
    )
    for v in vids:
        print("video", *v)
