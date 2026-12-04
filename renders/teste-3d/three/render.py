"""Renderiza a cena do three.js quadro a quadro no Chromium sem GPU (SwiftShader, como o Remotion na CPU)
e junta o MP4.

Uso (raiz do auto-play): .venv/bin/python renders/teste-3d/three/render.py [quadros]
Serve renders/teste-3d em 127.0.0.1 (porta livre) só durante o render. Saída: renders/teste-3d/saida/three.mp4
e o tempo em saida/three-tempo.json.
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

RAIZ = Path(__file__).resolve().parents[1]
# navegador sem GPU já instalado (o Playwright do .venv pede uma versão que não está no cache)
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)
SAIDA = RAIZ / "saida"


def servir() -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RAIZ))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    srv.RequestHandlerClass.log_message = lambda *a, **k: None  # type: ignore[method-assign]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main() -> None:
    cena = json.loads((RAIZ / "cena.json").read_text())
    v = cena["video"]
    total = int(sys.argv[1]) if len(sys.argv) > 1 else v["fps"] * v["duracao"]
    SAIDA.mkdir(exist_ok=True)
    srv, porta = servir()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        nav = p.chromium.launch(
            executable_path=str(SHELL[-1]) if SHELL else None,
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        pg = nav.new_page(viewport={"width": v["largura"], "height": v["altura"]})
        pg.on("console", lambda m: print("console:", m.text) if m.type == "error" else None)
        t0 = time.time()
        pg.goto(f"http://127.0.0.1:{porta}/three/index.html")
        pg.wait_for_function("window.pronto || window.erro", timeout=120000)
        if pg.evaluate("window.erro"):
            raise SystemExit(pg.evaluate("window.erro"))
        t_carga = time.time() - t0
        t1 = time.time()
        for f in range(total):
            url = pg.evaluate(f"window.renderFrame({f})")
            Path(tmp, f"{f:05d}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))
        t_quadros = time.time() - t1
        nav.close()
        mp4 = SAIDA / "three.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-framerate",
                str(v["fps"]),
                "-i",
                f"{tmp}/%05d.jpg",
                "-c:v",
                "libx264",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                str(mp4),
            ],
            check=True,
        )
    srv.shutdown()
    tempo = {
        "quadros": total,
        "carga_s": round(t_carga, 1),
        "render_s": round(t_quadros, 1),
        "s_por_quadro": round(t_quadros / total, 3),
        "maquina": "local, CPU (SwiftShader)",
    }
    (SAIDA / "three-tempo.json").write_text(json.dumps(tempo, indent=1))
    print(mp4, tempo)


if __name__ == "__main__":
    main()
