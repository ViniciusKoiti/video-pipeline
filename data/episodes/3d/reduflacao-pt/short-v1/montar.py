"""Junta os quadros com o trecho da música. Uso: python3 montar.py <pasta dos quadros> <saida.mp4>"""

import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PASTA, SAIDA = AQUI.parents[4] / "data/cache/tmp-reduflacao" / sys.argv[1], AQUI / "saida" / sys.argv[2]
MUSICA, INI, DUR = "/mnt/d/musica-reduflacao/reduflacao-versao-2.mp3", 9.28, 31.5
n = len(list(PASTA.glob("*.jpg")))
if n != 945:
    raise SystemExit(f"faltam quadros: {n} de 945")


def lufs(filtro):
    r = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-ss",
            str(INI),
            "-t",
            str(DUR),
            "-i",
            MUSICA,
            "-af",
            filtro + "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    ).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", r)[-1])


base = f"afade=t=in:d=0.01,afade=t=out:st={DUR - 0.06}:d=0.06,"
ganho = 0.0
for _ in range(4):
    som = (
        base
        + f"volume={ganho:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,"
        "aresample=48000,"
    )
    i, p = lufs(som)
    print("ganho", round(ganho, 2), "->", i, "LUFS", p, "dBTP")
    if abs(i + 14) < 0.15:
        break
    ganho += -14 - i
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-framerate",
        "30",
        "-i",
        str(PASTA / "%05d.jpg"),
        "-ss",
        str(INI),
        "-t",
        str(DUR),
        "-i",
        MUSICA,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-af",
        som.rstrip(","),
        "-vf",
        "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-threads",
        "4",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-movflags",
        "+faststart",
        str(SAIDA),
    ],
    check=True,
)
print(SAIDA)
