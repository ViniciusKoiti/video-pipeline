"""Fecha o aviso, se houver, e envia um arquivo para o projeto aberto: enviar_arquivo.py <arquivo>
<saida.png>"""

import sys

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

arquivo, shot = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b)
    comecar = pg.get_by_role("button", name="Começar", exact=True)
    if comecar.count():
        comecar.first.click()
        pg.wait_for_timeout(1500)
    pg.get_by_role("button", name="Menu para adicionar arquivos").click()
    pg.wait_for_timeout(1500)
    itens = pg.evaluate("""() => [...document.querySelectorAll('[role=menuitem], button, li')].map(e => {
        const r = e.getBoundingClientRect();
        return [Math.round(r.x), Math.round(r.y), (e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,40)]
    }).filter(x => x[2] && x[1] > 40 && x[1] < 400 && x[0] > 1300)""")
    print("menu:", itens)
    pg.screenshot(path=shot)
