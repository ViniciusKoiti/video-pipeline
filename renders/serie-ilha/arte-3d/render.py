"""Render no Chromium sem GPU. Uso: render.py quadros pasta | render.py video v1 (nada é sobrescrito)."""

import base64
import functools
import http.server
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
modo, nome = sys.argv[1], sys.argv[2]
saida = AQUI / "saida" / (nome if modo == "quadros" else f"{nome}.mp4")
if saida.exists():
    raise SystemExit("saída já existe: use outro nome")


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    nav = p.chromium.launch(
        executable_path=str(SHELL[-1]),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
    )
    pg = nav.new_page()
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
    pg.wait_for_function("window.pronto", timeout=180000)
    if len(sys.argv) > 3:
        pg.evaluate(f"window.so = '{sys.argv[3]}'; window.total = Math.round(8.4 * 30)")
    def dado(u):
        return base64.b64decode(u.split(",", 1)[1])

    t = time.time()
    if modo == "quadros":
        saida.mkdir()
        for e in sys.argv[3] if len(sys.argv) > 3 else "ABC":
            for pl in ("geral", "elenco", "close"):
                (saida / f"{e}-{pl}.jpg").write_bytes(dado(pg.evaluate(f"window.quadro('{e}','{pl}')")))
    else:
        total = pg.evaluate("window.total")
        for f in range(total):
            (Path(tmp) / f"{f:05d}.jpg").write_bytes(dado(pg.evaluate(f"window.renderFrame({f})")))
            if f % 100 == 0:
                print(f"quadro {f}/{total} ({time.time() - t:.0f} s)", flush=True)
    print("render:", round(time.time() - t), "s")
    nav.close()
    if modo == "video":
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
                "19",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(saida),
            ],
            check=True,
        )
        print(saida)
srv.shutdown()
