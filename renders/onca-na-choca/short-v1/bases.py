"""Folha de bases de personagem:
.venv/bin/python renders/onca-na-choca/short-v1/bases.py saida/bases-peoes.png peoes|oncas"""

import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
destino = AQUI / sys.argv[1]
assert not destino.exists(), "nome já usado"
srv = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(AQUI))
)
srv.RequestHandlerClass.log_message = lambda *a, **k: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    nav = p.chromium.launch(
        executable_path=str(SHELL[-1]) if SHELL else None,
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
    )
    pg = nav.new_page(viewport={"width": 1800, "height": 1620})
    pg.on("console", lambda m: print("console:", m.text))
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/bases.html?s={sys.argv[2]}")
    pg.wait_for_function("window.pronto === true", timeout=120000)
    pg.screenshot(path=str(destino), clip={"x": 0, "y": 0, "width": 1800, "height": 1560})
    nav.close()
print(destino)
