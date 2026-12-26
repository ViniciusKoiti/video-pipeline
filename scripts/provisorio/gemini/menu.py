"""Abre o menu '+' (Envio e ferramentas) e lista os itens: menu.py <saida.png>"""

import sys

from comum import conectar, pagina_gemini
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = conectar(p)
    pg = pagina_gemini(b)
    pg.get_by_role("button", name="Envio e ferramentas").click()
    pg.wait_for_timeout(1500)
    pg.screenshot(path=sys.argv[1])
    itens = pg.evaluate("""() => [...document.querySelectorAll(
        '[role=menuitem], [role=menuitemcheckbox], mat-list-item, .mat-mdc-menu-item, button')].map(e => {
        const r = e.getBoundingClientRect();
        return [Math.round(r.x), Math.round(r.y), e.getAttribute('aria-label')||'',
            (e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,50)]
    }).filter(x => x[1] > 380 && x[1] < 900 && (x[2] || x[3]))""")
    for i in itens:
        print(i)
    pg.keyboard.press("Escape")
