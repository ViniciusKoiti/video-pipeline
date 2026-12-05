# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Render no Chromium sem GPU, 1920x1080. Uso, na raiz do auto-play:

  .venv/bin/python renders/serie-ilha/abertura/render.py quadros nome t1,t2,...   (folha de quadros parados)
  .venv/bin/python renders/serie-ilha/abertura/render.py video nome               (vídeo todo; retoma de onde parou)

Nada é sobrescrito. No modo video, a sonda de CPU (> 0,3 s = máquina ocupada) precisa passar, senão para.
Os quadros ficam em saida/<nome>-quadros e o vídeo (com saida/mix.wav) em saida/<nome>.mp4.
"""

import base64
import functools
import http.server
import subprocess
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
modo, nome = sys.argv[1], sys.argv[2]
saida = AQUI / "saida" / (nome if modo == "quadros" else f"{nome}.mp4")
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


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    nav = p.chromium.launch(
        executable_path=str(SHELL[-1]),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
    )
    pg = nav.new_page()
    erros = []
    pg.on("pageerror", lambda e: (erros.append(str(e)), print("erro:", e)))
    pg.on("console", lambda m: print("console:", m.text) if m.type == "error" else None)
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
    pg.wait_for_function("window.pronto", timeout=240000)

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
        pasta = AQUI / "saida" / f"{nome}-quadros"
        pasta.mkdir(exist_ok=True)
        total = pg.evaluate("window.total")
        for f in range(total):
            arq = pasta / f"{f:05d}.jpg"
            if arq.exists():
                continue
            parcial = arq.with_suffix(".parte")
            parcial.write_bytes(dado(pg.evaluate(f"window.renderFrame({f})")))
            parcial.rename(arq)
            if f % 50 == 0:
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
                f"{pasta}/%05d.jpg",
                "-i",
                str(AQUI / "saida" / "mix.wav"),
                "-c:v",
                "libx264",
                "-crf",
                "18",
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
    print("render:", round(time.time() - t), "s")
    nav.close()
srv.shutdown()
