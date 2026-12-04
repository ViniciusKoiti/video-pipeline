"""Folha de estilos low-poly:
.venv/bin/python renders/onca-na-choca/short-v1/estilos.py saida/estilos-1.png"""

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
    pg = nav.new_page(viewport={"width": 1880, "height": 1100})
    pg.on("console", lambda m: print("console:", m.text))
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.goto(
        f"http://127.0.0.1:{srv.server_address[1]}/estilos.html"
        f"?g={sys.argv[2] if len(sys.argv) > 2 else 0}"
        f"&s={sys.argv[3] if len(sys.argv) > 3 else ''}"
    )
    pg.wait_for_function("window.pronto === true", timeout=120000)
    pg.screenshot(path=str(destino))
    nav.close()
print(destino)
