"""Renderiza o protótipo no Chromium sem GPU. Uso (raiz do auto-play):

.venv/bin/python renders/imposto-janelas/render.py quadros 0,30,150   # quadros soltos em saida/quadros/
.venv/bin/python renders/imposto-janelas/render.py video prototipo-v1  # MP4 mudo em saida/ (não sobrescreve)
"""

from __future__ import annotations

import base64
import functools
import http.server
import json
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ / "saida"
FPS, TOTAL = 30, 240
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)


def main() -> None:
    modo, alvo = sys.argv[1], sys.argv[2]
    mp4 = SAIDA / f"{alvo}.mp4"
    if modo == "video" and mp4.exists():
        raise SystemExit(f"{mp4} já existe: use outro nome")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RAIZ))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    srv.RequestHandlerClass.log_message = lambda *a, **k: None  # type: ignore[method-assign]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    (SAIDA / "quadros").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        nav = p.chromium.launch(
            executable_path=str(SHELL[-1]) if SHELL else None,
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        pg = nav.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("console", lambda m: print("console:", m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: print("erro:", e))
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
        pg.wait_for_function("window.pronto || window.erro", timeout=120000)
        if pg.evaluate("window.erro"):
            raise SystemExit(pg.evaluate("window.erro"))
        quadros = [int(x) for x in alvo.split(",")] if modo == "quadros" else list(range(TOTAL))
        pasta = SAIDA / "quadros" if modo == "quadros" else Path(tmp)
        inicio = time.time()
        for f in quadros:
            url = pg.evaluate(f"window.renderFrame({f})")
            (pasta / f"{f:05d}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))
        gasto = time.time() - inicio
        nav.close()
        if modo == "video":
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-n",
                    "-framerate",
                    str(FPS),
                    "-i",
                    f"{tmp}/%05d.jpg",
                    "-c:v",
                    "libx264",
                    "-crf",
                    "18",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(mp4),
                ],
                check=True,
            )
    srv.shutdown()
    tempo = {
        "quadros": len(quadros),
        "render_s": round(gasto, 1),
        "s_por_quadro": round(gasto / len(quadros), 3),
    }
    if modo == "video":
        (SAIDA / f"{alvo}-tempo.json").write_text(json.dumps(tempo, indent=1))
    print(tempo)


if __name__ == "__main__":
    main()
