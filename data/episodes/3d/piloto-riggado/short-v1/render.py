"""Render do piloto riggado no Chromium sem GPU (SwiftShader), como os Shorts 3D. Uso, na raiz do auto-play:

  R=data/episodes/3d/piloto-riggado/short-v1/render.py
  PY=~/projetos/auto-play/.venv/bin/python         # o worktree não tem .venv próprio
  $PY $R quadros 1.0,4.5,6.2 pasta [mpfb|kenney]   # quadros soltos + tempo por quadro
  $PY $R video v1 [mpfb|kenney]                    # saida/v1.mp4 (8 s, com a fala)

Diferenças para o render do rodízio (base: rodizio-short-pt/short-v1/render.py):
- mostra também os console.warn da página (osso não encontrado no three.js é warning, não erro), sem repetir;
- roda a sonda de CPU (app.pipeline.bench.runner.cpu_probe) antes e recusa com a máquina ocupada (> 0,3 s);
- tira o --disable-dev-shm-usage que o Playwright põe por padrão: com ele o Chrome guarda a memória
  compartilhada no /tmp, e com o /tmp cheio toda transferência grande para o processo de GPU falha calada
  (com mais de ~4 MB de textura no contexto, nem um shader trivial compila mais: "VALIDATE_STATUS false" com o
  log vazio). Os quadros temporários também ficam em saida/, não no /tmp;
- o som é só a fala recortada do rodízio (fala.wav), normalizada a -14 LUFS em duas passadas.
Nada é sobrescrito: nome já usado para o comando.
"""

from __future__ import annotations

import base64
import collections
import functools
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
SAIDA = AQUI / "saida"
FPS = 30
EXTRA = os.environ.get("EXTRA", "")  # parâmetros de teste da página, ex.: sombra=0
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)


def sonda() -> float:
    sys.path.insert(0, str(RAIZ))
    from app.pipeline.bench.runner import cpu_probe

    valor = cpu_probe()
    print("sonda de CPU:", valor, flush=True)
    if valor > 0.3:
        raise SystemExit("máquina ocupada (sonda > 0,3 s): não renderizo")
    return valor


def desenhar(modo: str, alvo: str, ator: str, destino: Path, mudo: Path) -> dict:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(AQUI))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    srv.RequestHandlerClass.log_message = lambda *a, **k: None  # type: ignore[method-assign]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    vistos: collections.Counter[str] = collections.Counter()

    def console(m) -> None:  # noqa: ANN001
        if m.type in ("error", "warning") or m.text.startswith("kenney:"):
            vistos[m.text] += 1
            if vistos[m.text] <= 2:
                print(f"console {m.type}:", m.text, flush=True)

    with tempfile.TemporaryDirectory(dir=SAIDA) as tmp, sync_playwright() as p:
        nav = p.chromium.launch(
            executable_path=str(SHELL[-1]) if SHELL else None,
            ignore_default_args=["--disable-dev-shm-usage"],
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        pg = nav.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("console", console)
        pg.on("pageerror", lambda e: print("erro:", e))
        carga = time.time()
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html?ator={ator}&{EXTRA}")
        pg.wait_for_function("window.pronto || window.erro", timeout=240000)
        if pg.evaluate("window.erro"):
            raise SystemExit(pg.evaluate("window.erro"))
        carga = time.time() - carga
        total = pg.evaluate("window.total")
        print("info:", pg.evaluate("window.info"), flush=True)
        quadros = (
            [min(total - 1, round(float(x) * FPS)) for x in alvo.split(",")]
            if modo == "quadros"
            else list(range(total))
        )
        pasta = destino if modo == "quadros" else Path(tmp)
        pg.evaluate(f"window.renderFrame({quadros[0]})")  # aquecimento: compila os shaders fora da medida
        inicio = time.time()
        for n, f in enumerate(quadros):
            url = pg.evaluate(f"window.renderFrame({f})")
            if os.environ.get("POS"):
                print(f, pg.evaluate("window.posicoes"), flush=True)
            (pasta / f"{f:05d}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))
            if modo == "video" and n % 30 == 0:
                print(f"quadro {n}/{total} ({time.time() - inicio:.0f} s)", flush=True)
        gasto = time.time() - inicio
        nav.close()
        if modo == "video":
            subprocess.run(
                ["ffmpeg", "-v", "error", "-n", "-framerate", str(FPS), "-i", f"{tmp}/%05d.jpg",
                 "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(mudo)],
                check=True,
            )
    srv.shutdown()
    medida = {"ator": ator, "carga_media_1min": round(os.getloadavg()[0], 2), "quadros": len(quadros),
              "carga_s": round(carga, 1), "render_s": round(gasto, 1),
              "s_por_quadro": round(gasto / len(quadros), 3)}
    print(medida, flush=True)
    return medida


def mixar(mudo: Path, final: Path) -> None:
    """Só a fala (já a -16 LUFS no rodízio); normaliza em duas passadas para -14 LUFS e pico -1,5 dBTP."""
    base = ["ffmpeg", "-hide_banner", "-i", str(mudo), "-i", str(AQUI / "fala.wav"), "-filter_complex"]
    filtro = "[1:a]aresample=48000,aformat=channel_layouts=stereo"
    medida = subprocess.run(
        [*base, filtro + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]",
         "-map", "[a]", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", medida)[-1])
    segunda = (
        f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
        "aresample=48000[a]"
    )
    subprocess.run(
        [*base[:1], "-v", "error", "-n", *base[2:], filtro + segunda,
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
         "-movflags", "+faststart", str(final)],
        check=True,
    )
    print(final)


def main() -> None:
    modo, alvo = sys.argv[1], sys.argv[2]
    SAIDA.mkdir(exist_ok=True)
    valor = sonda()
    if modo == "quadros":
        ator = sys.argv[4] if len(sys.argv) > 4 else "mpfb"
        destino = SAIDA / sys.argv[3]
        destino.mkdir(exist_ok=False)
        medida = desenhar(modo, alvo, ator, destino, destino)
        (destino / "medida.json").write_text(json.dumps({**medida, "sonda": valor}))
        return
    ator = sys.argv[3] if len(sys.argv) > 3 else "mpfb"
    mudo = SAIDA / f"{alvo}-mudo.mp4"
    final = SAIDA / f"{alvo}.mp4"
    if final.exists() or mudo.exists():
        raise SystemExit("saída já existe: use outro nome")
    medida = desenhar(modo, alvo, ator, SAIDA, mudo)
    (SAIDA / f"{alvo}.medida.json").write_text(json.dumps({**medida, "sonda": valor}))
    mixar(mudo, final)


if __name__ == "__main__":
    main()
