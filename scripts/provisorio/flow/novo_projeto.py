"""Cria um projeto novo no Flow e mostra a tela: novo_projeto.py <saida.png>"""

import sys

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b)
    pg.locator("text=Novo projeto >> visible=true").first.click()
    pg.wait_for_timeout(9000)
    pg.screenshot(path=sys.argv[1])
    info = pg.evaluate("""() => [...document.querySelectorAll(
        'button, [role=button], textarea, [contenteditable=true], input')].map(e => {
        const r = e.getBoundingClientRect();
        return [e.tagName, Math.round(r.x), Math.round(r.y),
            e.getAttribute('aria-label')||e.getAttribute('placeholder')||'',
            (e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,40)]
    }).filter(x => (x[3] || x[4]) && x[2] > 0)""")
    for i in info[:70]:
        print(i)
    print("url:", pg.url)
