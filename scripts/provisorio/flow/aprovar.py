"""Clica 'Aprovar' (só este pedido) e espera um vídeo novo na grade: aprovar.py <saida.png> [espera_s]"""

import sys
import time

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

shot = sys.argv[1]
espera = int(sys.argv[2]) if len(sys.argv) > 2 else 420
with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b)
    antes = pg.evaluate("() => document.querySelectorAll('video').length")
    botao = pg.locator("div[role=radio]:has(span.option-label:text-is('Aprovar'))")
    print("botões Aprovar:", botao.count())
    botao.last.click()
    t0 = time.time()
    while time.time() - t0 < espera:
        n = pg.evaluate(
            "() => [...document.querySelectorAll('video')]"
            ".filter(v => (v.currentSrc||v.src||v.querySelector('source'))).length"
        )
        if n > antes:
            break
        pg.wait_for_timeout(10000)
    pg.wait_for_timeout(5000)
    pg.screenshot(path=shot)
    print(
        "vídeos antes:",
        antes,
        "| agora:",
        pg.evaluate("() => document.querySelectorAll('video').length"),
        "| após",
        int(time.time() - t0),
        "s",
    )
