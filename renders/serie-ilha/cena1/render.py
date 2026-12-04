"""Render no Chromium sem GPU.
Uso: render.py quadros nome t1,t2,... | render.py video nome (nada é sobrescrito)."""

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
    erros = []
    pg.on("pageerror", lambda e: (erros.append(str(e)), print("erro:", e)))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
    pg.wait_for_function("window.pronto", timeout=180000)
    def dado(u):
        return base64.b64decode(u.split(",", 1)[1])

    t = time.time()
    if modo == "quadros":
        saida.mkdir()
        arqs = []
        for i, s in enumerate(sys.argv[3].split(",")):
            a = saida / f"{i:02d}.jpg"
            a.write_bytes(dado(pg.evaluate(f"window.renderFrame({round(float(s) * 30)})")))
            arqs.append(a)
        linhas = -(-len(arqs) // 3)
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-framerate",
                "1",
                "-i",
                str(saida / "%02d.jpg"),
                "-vf",
                f"scale=640:-1,tile=3x{linhas}",
                "-frames:v",
                "1",
                str(saida / "folha.jpg"),
            ],
            check=True,
        )
    else:
        total = pg.evaluate("window.total")
        for f in range(total):
            (Path(tmp) / f"{f:05d}.jpg").write_bytes(dado(pg.evaluate(f"window.renderFrame({f})")))
            if f % 100 == 0:
                print(f"quadro {f}/{total} ({time.time() - t:.0f} s)", flush=True)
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
                str(AQUI / "saida" / "mix.wav"),
                "-c:v",
                "libx264",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-shortest",
                "-movflags",
                "+faststart",
                str(saida),
            ],
            check=True,
        )
        print(saida)
    print("render:", round(time.time() - t), "s")
    nav.close()
srv.shutdown()
