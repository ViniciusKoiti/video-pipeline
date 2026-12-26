"""Print da aba do Muse: tela.py <saida.png>"""

import sys

from comum import aba
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b, pg = aba(p)
    pg.wait_for_timeout(2000)
    pg.screenshot(path=sys.argv[1])
    print("url:", pg.url)
