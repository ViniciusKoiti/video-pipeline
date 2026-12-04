"""Render do teste no Chromium sem GPU. Uso, desta pasta, com o .venv do projeto:
render.py quadros 0.1,3.0 pasta   |   render.py video v1     (nada é sobrescrito)"""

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
modo, alvo = sys.argv[1], sys.argv[2]
final = AQUI / "saida" / f"{alvo}.mp4"
if modo == "video" and final.exists():
    raise SystemExit("saída já existe: use outro nome")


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
    pg = nav.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("console", lambda m: print("console:", m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
    pg.wait_for_function("window.pronto", timeout=60000)
    total = pg.evaluate("window.total")
    quadros = (
        [min(total - 1, round(float(x) * 30)) for x in alvo.split(",")] if modo == "quadros" else range(total)
    )
    pasta = AQUI / "saida" / sys.argv[3] if modo == "quadros" else Path(tmp)
    pasta.mkdir(exist_ok=modo != "quadros")
    inicio = time.time()
    for f in quadros:
        url = pg.evaluate(f"window.renderFrame({f})")
        (pasta / f"{f:05d}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))
    n = len(list(quadros))
    print(
        {
            "quadros": n,
            "render_s": round(time.time() - inicio, 1),
            "s_por_quadro": round((time.time() - inicio) / n, 3),
        }
    )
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
                "-i",
                str(AQUI / "saida" / "fala.wav"),
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                "-c:v",
                "libx264",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-shortest",
                "-movflags",
                "+faststart",
                str(final),
            ],
            check=True,
        )
        print(final)
srv.shutdown()
