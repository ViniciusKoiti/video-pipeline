# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Render do Short 9:16 (1080x1920) pelo mapa de tempo. Na raiz do auto-play:

.venv/bin/python renders/serie-ilha/shorts/render.py quadros N nome [t1,t2,...]   (tempos do Short; sem lista: 12 por igual)
.venv/bin/python renders/serie-ilha/shorts/render.py video N nome                 (retoma de onde parou)
"""

import base64
import functools
import http.server
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
modo, n, nome = sys.argv[1], sys.argv[2], sys.argv[3]
PASTA = AQUI / f"cap{n}"
M = json.loads((PASTA / "mapa.json").read_text())
saida = PASTA / "saida" / (nome if modo == "quadros" else f"{nome}.mp4")
if saida.exists():
    raise SystemExit("saída já existe: use outro nome")
if modo == "video":
    sonda = float(
        subprocess.run(
            [
                str(RAIZ / ".venv/bin/python"),
                "-c",
                "from app.pipeline.bench.runner import cpu_probe; print(cpu_probe())",
            ],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()[-1]
    )
    print("sonda de CPU:", sonda, flush=True)
    if sonda > 0.3:
        raise SystemExit("máquina ocupada (sonda > 0,3 s): não renderizo")


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(PASTA)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    nav = p.chromium.launch(
        executable_path=str(SHELL[-1]),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
    )
    pg = nav.new_page()
    pg.on("pageerror", lambda e: print("erro:", e, flush=True))
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
    pg.wait_for_function("window.pronto", timeout=240000)

    def quadro(t_short: float) -> bytes:
        origem = float(np.interp(t_short, M["novo"], M["src"]))
        return base64.b64decode(pg.evaluate(f"window.renderFrame({origem * 30:.3f})").split(",", 1)[1])

    inicio = time.time()
    if modo == "quadros":
        saida.mkdir()
        tempos = (
            [float(x) for x in sys.argv[4].split(",")]
            if len(sys.argv) > 4
            else [M["dur"] * (i + 0.5) / 12 for i in range(12)]
        )
        for i, t in enumerate(tempos):
            (saida / f"{i:02d}.jpg").write_bytes(quadro(t))
        colunas = 6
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
                f"scale=360:-1,tile={colunas}x{-(-len(tempos) // colunas)}",
                "-frames:v",
                "1",
                str(saida / "folha.jpg"),
            ],
            check=True,
        )
    else:
        pasta = PASTA / "saida" / f"{nome}-quadros"
        pasta.mkdir(exist_ok=True)
        total = round(M["dur"] * 30)
        for f in range(total):
            arq = pasta / f"{f:05d}.jpg"
            if arq.exists():
                continue
            parcial = arq.with_suffix(".parte")
            parcial.write_bytes(quadro(f / 30))
            parcial.rename(arq)
            if f % 100 == 0:
                print(f"quadro {f}/{total} ({time.time() - inicio:.0f} s)", flush=True)
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-n",
                "-framerate",
                "30",
                "-i",
                f"{pasta}/%05d.jpg",
                "-i",
                str(PASTA / "saida/mix.wav"),
                "-c:v",
                "libx264",
                "-crf",
                "19",
                "-preset",
                "medium",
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
    print("render:", round(time.time() - inicio), "s", flush=True)
    nav.close()
srv.shutdown()
