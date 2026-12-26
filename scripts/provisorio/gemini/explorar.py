"""Print da aba do Gemini e lista dos botões perto da caixa de texto: explorar.py <saida.png>"""

import sys

from comum import conectar, pagina_gemini
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = conectar(p)
    pg = pagina_gemini(b)
    pg.wait_for_timeout(6000)
    pg.screenshot(path=sys.argv[1])
    info = pg.evaluate("""() => [...document.querySelectorAll(
        'button, [role=button], [role=menuitem]')].map(e => {
        const r = e.getBoundingClientRect();
        return [Math.round(r.x), Math.round(r.y), e.getAttribute('aria-label')||'',
            (e.innerText||'').trim().slice(0,40)]
    }).filter(x => x[1] > 300 && x[1] < 700)""")
    for i in info:
        print(i)
    print("url:", pg.url)
