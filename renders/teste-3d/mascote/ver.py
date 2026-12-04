"""Fotografa o mascote (frente, 3/4, costas) com uma textura.
Uso: python ver.py <textura|-> <saida.png> [anim]"""

import base64
import functools
import http.server
import sys
import threading
import urllib.parse
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[1]
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RAIZ))
h.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
threading.Thread(target=srv.serve_forever, daemon=True).start()
tex = "" if sys.argv[1] == "-" else f"&tex=../mascote/{sys.argv[1]}"
anim = sys.argv[3] if len(sys.argv) > 3 else "idle"
roupa = ("&roupa=" + urllib.parse.quote(sys.argv[4])) if len(sys.argv) > 4 else ""
roupa += ("&prop=" + urllib.parse.quote(sys.argv[5])) if len(sys.argv) > 5 else ""
with sync_playwright() as p:
    nav = p.chromium.launch(
        executable_path=str(SHELL[-1]), args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    )
    pg = nav.new_page(viewport={"width": 900, "height": 600})
    pg.on("console", lambda m: print("console:", m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/mascote/mascote.html?anim={anim}{tex}{roupa}")
    pg.wait_for_function("window.png", timeout=60000)
    Path(sys.argv[2]).write_bytes(base64.b64decode(pg.evaluate("window.png").split(",", 1)[1]))
    nav.close()
srv.shutdown()
