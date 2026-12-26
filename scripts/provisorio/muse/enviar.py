"""Envia um prompt, com anexo opcional: enviar.py <prompt.txt> <print.png> [arquivo-anexo]"""

import sys
from pathlib import Path

from comum import aba
from playwright.sync_api import sync_playwright

texto, shot = Path(sys.argv[1]).read_text().strip(), sys.argv[2]
anexo = sys.argv[3] if len(sys.argv) > 3 else None
with sync_playwright() as p:
    b, pg = aba(p)
    pg.bring_to_front()
    if anexo:
        pg.locator("input[type=file]").first.set_input_files(anexo)
        pg.wait_for_timeout(6000)
    box = pg.get_by_role("textbox").last
    box.click()
    box.fill(texto)
    pg.wait_for_timeout(800)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(5000)
    pg.screenshot(path=shot)
    print("enviado", "com anexo" if anexo else "")
