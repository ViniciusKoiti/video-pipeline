"""Teste de corpo completo.
.venv/bin/python renders/onca-na-choca/short-v1/rig.py peao|onca <pasta_saida> [quadros,separados,por,virgula]
Sem quadros: todos (10 s a 24 fps) e monta saida/<pasta>.mp4. Nada é sobrescrito."""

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
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
modo, nome = sys.argv[1], sys.argv[2]
pasta = AQUI / "saida" / nome
pasta.mkdir(parents=True, exist_ok=False)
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
    pg = nav.new_page(viewport={"width": 960, "height": 960})
    pg.on("pageerror", lambda e: print("erro:", e))
    pg.on("console", lambda m: print("console:", m.text) if m.type in ("error", "warning") else None)
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/rig.html?m={modo}")
    pg.wait_for_function("window.pronto === true", timeout=120000)
    d = pg.evaluate("window.dep")
    total = d["fps"] * d["dur"]
    quadros = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(total))
    t0 = time.time()
    for _i, q in enumerate(quadros):
        pg.evaluate(f"window.renderFrame({q})")
        url = pg.evaluate("document.querySelector('canvas').toDataURL('image/jpeg', 0.92)")
        (pasta / f"{q:05d}.jpg").write_bytes(base64.b64decode(url.split(",")[1]))
    nav.close()
print(f"{len(quadros)} quadros em {time.time() - t0:.1f}s")
if len(sys.argv) <= 3:
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            str(d["fps"]),
            "-i",
            str(pasta / "%05d.jpg"),
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            str(AQUI / "saida" / f"{nome}.mp4"),
        ],
        check=True,
    )
    print(AQUI / "saida" / f"{nome}.mp4")
