"""Render do Short no Chromium sem GPU e mixagem do áudio. Uso, na raiz do auto-play:

  .venv/bin/python renders/pagar-a-vista/short-v1/render.py quadros 0.1,3.2 pasta   # quadros soltos
  .venv/bin/python renders/pagar-a-vista/short-v1/render.py video v1                # saida/v1.mp4
  .venv/bin/python renders/pagar-a-vista/short-v1/render.py audio v1 v1b            # refaz só o som

Nada é sobrescrito: nome já usado para o comando.
"""

from __future__ import annotations

import base64
import functools
import http.server
import json
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / "saida"
KIT = AQUI.parents[2] / "data" / "sfx" / "kit" / "sounds"
FPS = 30
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)


def desenhar(modo: str, alvo: str, destino: Path, mudo: Path) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(AQUI))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    srv.RequestHandlerClass.log_message = lambda *a, **k: None  # type: ignore[method-assign]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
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
        total = pg.evaluate("window.total")
        (SAIDA / "eventos.json").write_text(json.dumps(pg.evaluate("window.eventos")))
        (SAIDA / "marcos.json").write_text(json.dumps(pg.evaluate("window.marcos")))
        quadros = (
            [min(total - 1, round(float(x) * FPS)) for x in alvo.split(",")]
            if modo == "quadros"
            else list(range(total))
        )
        pasta = destino if modo == "quadros" else Path(tmp)
        inicio = time.time()
        for n, f in enumerate(quadros):
            url = pg.evaluate(f"window.renderFrame({f})")
            (pasta / f"{f:05d}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))
            if modo == "video" and n % 100 == 0:
                print(f"quadro {n}/{total} ({time.time() - inicio:.0f} s)", flush=True)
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
                    str(mudo),
                ],
                check=True,
            )
    srv.shutdown()
    print(
        {
            "quadros": len(quadros),
            "total": total,
            "render_s": round(gasto, 1),
            "s_por_quadro": round(gasto / len(quadros), 3),
        }
    )


def rebobinar(eventos: list, destino: Path) -> None:
    """O som do pote (relógio e meses), misturado, invertido e acelerado para caber no tempo do rebobinar."""
    marcos = json.loads((SAIDA / "marcos.json").read_text())
    de, ate = marcos["festa"]
    entradas, filtros, nomes = [], [], []
    for t, nome, db, _ in (e for e in eventos if de <= e[0] < ate and not e[1].startswith("@")):
        i = len(nomes)
        entradas += ["-i", str(KIT / f"{nome}.wav")]
        ms = int((t - de) * 1000)
        filtros.append(
            f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[e{i}]"
        )
        nomes.append(f"[e{i}]")
    fator = (ate - de) / marcos["rebobinar"]
    filtros.append(
        f"{''.join(nomes)}amix=inputs={len(nomes)}:normalize=0,apad,atrim=0:{ate - de:.3f},"
        f"areverse,atempo={fator:.4f},loudnorm=I=-16:TP=-1.5,aresample=48000[a]"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            *entradas,
            "-filter_complex",
            ";".join(filtros),
            "-map",
            "[a]",
            str(destino),
        ],
        check=True,
    )


def mixar(mudo: Path, final: Path) -> None:
    """Voz (já a -16 LUFS) mais os efeitos nos tempos da imagem; normaliza em duas passadas para -14 LUFS."""
    eventos = json.loads((SAIDA / "eventos.json").read_text())
    entradas = ["-i", str(AQUI / "narracao-final.wav")]
    filtros = ["[1:a]aresample=48000,aformat=channel_layouts=stereo[voz]"]
    nomes = ["[voz]"]
    rebobinar(eventos, SAIDA / "rebobinar.wav")
    for i, (t, nome, db, fim) in enumerate(eventos):
        arquivo = SAIDA / "rebobinar.wav" if nome == "@rebobinar" else KIT / f"{nome}.wav"
        if not arquivo.is_file():
            raise SystemExit(f"efeito não existe no kit: {nome}")
        entradas += ["-i", str(arquivo)]
        ms = max(0, int(t * 1000))
        corte = (
            ""
            if fim is None
            else f"atrim=0:{fim - t:.3f},afade=t=out:st={max(0.0, fim - t - 0.04):.3f}:d=0.04,"
        )
        filtros.append(
            f"[{i + 2}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"{corte}volume={db}dB,adelay={ms}|{ms}[e{i}]"
        )
        nomes.append(f"[e{i}]")
    soma = f"{''.join(nomes)}amix=inputs={len(nomes)}:normalize=0:duration=first"
    base = ["ffmpeg", "-hide_banner", "-i", str(mudo), *entradas, "-filter_complex"]
    medida = subprocess.run(
        [
            *base,
            ";".join([*filtros, soma + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]"]),
            "-map",
            "[a]",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", medida)[-1])
    segunda = (
        f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
        "aresample=48000[a]"
    )
    subprocess.run(
        [
            *base[:1],
            "-v",
            "error",
            "-n",
            *base[2:],
            ";".join([*filtros, soma + segunda]),
            "-map",
            "0:v",
            "-map",
            "[a]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(final),
        ],
        check=True,
    )
    print(final, "| efeitos:", len(eventos))


def main() -> None:
    modo, alvo = sys.argv[1], sys.argv[2]
    SAIDA.mkdir(exist_ok=True)
    if modo == "quadros":
        destino = SAIDA / sys.argv[3]
        destino.mkdir(exist_ok=False)
        desenhar(modo, alvo, destino, destino)
        return
    mudo = SAIDA / f"{alvo}-mudo.mp4"
    final = SAIDA / f"{sys.argv[3] if modo == 'audio' else alvo}.mp4"
    if final.exists() or (modo == "video" and mudo.exists()):
        raise SystemExit("saída já existe: use outro nome")
    if modo == "video":
        desenhar(modo, alvo, SAIDA, mudo)
    mixar(mudo, final)


if __name__ == "__main__":
    main()
