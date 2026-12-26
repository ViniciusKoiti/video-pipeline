"""Baixa o clipe aberto no editor do Flow, na opção de tamanho original: baixar.py <destino.mp4> [rotulo, ex.:
720p]"""

import shutil
import sys
import time

from comum import DOWNLOADS, aba_flow, conectar
from playwright.sync_api import sync_playwright

dest = sys.argv[1]
rotulo = sys.argv[2] if len(sys.argv) > 2 else "720p"
DOWNLOADS.mkdir(parents=True, exist_ok=True)
antes = set(DOWNLOADS.iterdir())
with sync_playwright() as p:
    b = conectar(p)
    cdp = b.new_browser_cdp_session()
    cdp.send(
        "Browser.setDownloadBehavior",
        {"behavior": "allow", "downloadPath": str(DOWNLOADS), "eventsEnabled": True},
    )
    pg = aba_flow(b)
    if not pg.locator(f"text={rotulo} >> visible=true").count():
        pg.get_by_role("button", name="Baixar mídia").first.click()
        pg.wait_for_timeout(2500)
    opcoes = pg.evaluate(
        "() => [...document.querySelectorAll('[role=menuitem], button, li')].map(e => (e.innerText||'')"
        ".trim().replace(/\\s+/g,' ')).filter(t => /p\\b|Tamanho|GIF|original/i.test(t) && t.length < 60)"
    )
    print("opções:", opcoes)
    alvo = pg.locator(f"text={rotulo} >> visible=true")
    if alvo.count():
        alvo.first.click()
    t0, novo = time.time(), None
    while time.time() - t0 < 240 and not novo:
        prontos = [f for f in set(DOWNLOADS.iterdir()) - antes if not f.name.endswith(".crdownload")]
        novo = prontos[0] if prontos else None
        if not novo:
            time.sleep(3)
print("baixado:", novo)
if novo:
    shutil.copy(novo, dest)
    print("->", dest)
