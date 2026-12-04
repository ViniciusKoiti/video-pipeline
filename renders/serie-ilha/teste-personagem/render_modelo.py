"""Folha e giro das malhas do TripoSR, no Chromium sem GPU. Nada é sobrescrito."""

import base64
import functools
import http.server
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / "saida" / "triposr"
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)


class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    nav = p.chromium.launch(
        executable_path=str(SHELL[-1]),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
    )
    pg = nav.new_page()
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/modelo.html")
    pg.wait_for_function("window.pronto", timeout=120000)
    def dado(url):
        return base64.b64decode(url.split(",", 1)[1])

    (SAIDA / "folha-2.jpg").write_bytes(dado(pg.evaluate("window.folha()")))
    t = time.time()
    for f in range(120):
        (Path(tmp) / f"{f:05d}.jpg").write_bytes(dado(pg.evaluate(f"window.giro({f})")))
    print("giro:", round(time.time() - t), "s")
    nav.close()
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-framerate",
            "30",
            "-i",
            f"{tmp}/%05d.jpg",
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            str(SAIDA / "giro-2.mp4"),
        ],
        check=True,
    )
srv.shutdown()
