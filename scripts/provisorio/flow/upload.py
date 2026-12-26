"""Envia um arquivo pelo menu '+' do projeto (item 'Enviar'): upload.py <arquivo> <saida.png>"""

import sys

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

arquivo, shot = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b)
    item = pg.locator("[role=menuitem]:has-text('Enviar') >> visible=true")
    if not item.count():
        pg.get_by_role("button", name="Menu para adicionar arquivos").click()
        pg.wait_for_timeout(1500)
    with pg.expect_file_chooser() as fc:
        pg.locator("[role=menuitem]:has-text('Enviar') >> visible=true").first.click()
    fc.value.set_files(arquivo)
    pg.wait_for_timeout(12000)
    pg.screenshot(path=shot)
    print("enviado:", arquivo)
