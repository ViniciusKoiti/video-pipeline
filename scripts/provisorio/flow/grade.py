"""Foto da grade e dos botões do primeiro item ao passar o mouse: grade.py <saida.png>"""

import sys

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b)
    pg.get_by_text("Todas as mídias").first.click()
    pg.wait_for_timeout(4000)
    tiles = pg.evaluate("""() => [...document.querySelectorAll('img, video')].map(e => {
        const r = e.getBoundingClientRect();
        return [e.tagName, Math.round(r.x), Math.round(r.y), Math.round(r.width),
            (e.currentSrc||e.src||'').slice(0,80)]
    }).filter(x => x[3] > 150 && x[1] > 240 && x[1] < 1500)""")
    for t in tiles:
        print("item:", t)
    if tiles:
        x, y, w = tiles[0][1], tiles[0][2], tiles[0][3]
        pg.mouse.move(x + w / 2, y + 60)
        pg.wait_for_timeout(2500)
        bt = pg.evaluate("""() => [...document.querySelectorAll('button, [role=button]')].map(e => {
            const r = e.getBoundingClientRect();
            return [Math.round(r.x), Math.round(r.y), e.getAttribute('aria-label')||'',
                (e.innerText||'').trim().slice(0,30)]
        }).filter(x => x[0] > 240 && x[0] < 1500 && x[1] > 60 && x[1] < 700)""")
        for z in bt:
            print("botão:", z)
    pg.screenshot(path=sys.argv[1], timeout=90000, animations="disabled")
