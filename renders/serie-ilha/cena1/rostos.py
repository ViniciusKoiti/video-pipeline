import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
with sync_playwright() as p:
    n = p.chromium.launch(
        executable_path=str(SHELL[-1]), args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    )
    pg = n.new_page()
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.on("console", lambda m: m.type == "error" and print(m.text[:200]))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/rostos.html")
    pg.wait_for_function("window.r", timeout=120000)
    import base64

    (AQUI / "saida" / "rostos.jpg").write_bytes(base64.b64decode(pg.evaluate("window.r").split(",", 1)[1]))
    n.close()
srv.shutdown()
