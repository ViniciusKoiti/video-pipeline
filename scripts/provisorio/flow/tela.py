"""Print da aba do Flow (abre a URL se dada) e lista os botões: tela.py <saida.png> [url]"""

import sys

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b, sys.argv[2] if len(sys.argv) > 2 else None)
    pg.wait_for_timeout(7000)
    pg.screenshot(path=sys.argv[1], timeout=90000, animations="disabled")
    info = pg.evaluate("""() => [...document.querySelectorAll('button, [role=button], a')].map(e => {
        const r = e.getBoundingClientRect();
        return [Math.round(r.x), Math.round(r.y), e.getAttribute('aria-label')||'',
            (e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,40)]
    }).filter(x => x[2] || x[3])""")
    for i in info[:60]:
        print(i)
    print("url:", pg.url)
