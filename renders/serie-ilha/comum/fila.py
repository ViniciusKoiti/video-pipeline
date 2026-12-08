# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Fila de render, um bloco por vez: vídeo completo, corte sem o fecho do Short (caps. 3 a 6) e, no fim, o longo.

  setsid nohup .venv/bin/python renders/serie-ilha/comum/fila.py > fila.log 2>&1 &      (na raiz do auto-play)

Retoma de onde parou; nada é sobrescrito. Se a sonda de CPU reprovar, espera 5 min e tenta de novo.
"""

import json
import subprocess
import time
from pathlib import Path

ILHA = Path(__file__).resolve().parents[1]
RAIZ = ILHA.parents[1]
ORDEM = ["cap3", "cap4", "cap5", "cap6", "abertura", "fecho"]
LONGO = [
    "abertura/saida/abertura-completo.mp4",
    "cap1/saida/cap1-longo.mp4",
    "cap2/saida/cap2-longo.mp4",
    "cap3/saida/cap3-longo.mp4",
    "cap4/saida/cap4-longo.mp4",
    "cap5/saida/cap5-longo.mp4",
    "cap6/saida/cap6-longo-v2.mp4",
    "fecho/saida/fecho-v2.mp4",
]
X264 = [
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
    "-movflags",
    "+faststart",
]


def diz(*a):
    print(time.strftime("%H:%M"), *a, flush=True)


for nome in ORDEM:
    final = ILHA / nome / "saida" / f"{nome}-completo.mp4"
    for tentativa in range(1, 25):
        if final.exists():
            break
        diz(nome, "render, tentativa", tentativa)
        r = subprocess.run(
            [str(RAIZ / ".venv/bin/python"), str(ILHA / nome / "render.py"), "video", f"{nome}-completo"],
            cwd=RAIZ,
        )
        if r.returncode != 0:
            final.unlink(missing_ok=True)  # mp4 pela metade de uma tentativa que falhou
            time.sleep(300)
    if not final.exists():
        diz(nome, "FALHOU")
        continue
    if nome.startswith("cap"):
        longo = final.with_name(f"{nome}-longo.mp4")
        t = json.loads((ILHA / nome / "tempo.json").read_text())["durLongo"]
        if not longo.exists():
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-n",
                    "-i",
                    str(final),
                    "-t",
                    f"{t:.3f}",
                    "-af",
                    f"afade=t=out:st={t - 0.38:.3f}:d=0.38",
                    *X264,
                    str(longo),
                ],
                check=True,
            )
    diz(nome, "pronto")

partes = [ILHA / p for p in LONGO]
saida = ILHA / "longo" / "saida" / "ilha-longo-v3.mp4"
if all(p.exists() for p in partes) and not saida.exists():
    saida.parent.mkdir(parents=True, exist_ok=True)
    entradas = [x for p in partes for x in ("-i", str(p))]
    grafo = (
        "".join(f"[{i}:v][{i}:a]" for i in range(len(partes)))
        + f"concat=n={len(partes)}:v=1:a=1[v][ac];[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
    )
    diz("juntando o longo")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            *entradas,
            "-filter_complex",
            grafo,
            "-map",
            "[v]",
            "-map",
            "[a]",
            *X264,
            str(saida),
        ],
        check=True,
    )
    diz(saida)
diz("FILA FIM")
