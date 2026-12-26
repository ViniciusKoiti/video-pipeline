"""Abre uma conversa lateral nova (botão 'New side chat'): nova_lateral.py <saida.png>"""

import sys

from comum import aba
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b, pg = aba(p)
    pg.bring_to_front()
    pg.get_by_role("button", name="New side chat").click()
    pg.wait_for_timeout(4000)
    pg.screenshot(path=sys.argv[1])
    print("url:", pg.url)
