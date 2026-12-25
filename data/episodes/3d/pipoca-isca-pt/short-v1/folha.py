"""Folha de contato tirada do próprio MP4: um quadro por plano (meio) ou N por plano.

Uso: python3 folha.py saida/v1.mp4 saida/folha-v1.jpg [quadros por plano]
"""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
video, saida, n = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1
d = json.loads((AQUI / "saida/eventos.json").read_text())
ini = [t for _, t in d["cortes"]] + [d["total"] / 30]
quadros = [
    (i, int((a + (b - a) * ((k + 0.65) / n if n == 1 else (k + 0.15) / (n - 0.7))) * 30))
    for i, (a, b) in enumerate(zip(ini, ini[1:], strict=False))
    for k in range(n)
]
w, h, col = (270, 480, 8) if n == 1 else (196, 348, 2 * n)
pega = "+".join(f"eq(n\\,{f})" for _, f in quadros)
bruto = subprocess.check_output(
    ["ffmpeg", "-v", "error", "-i", video, "-vf", f"select={pega},scale={w}:{h}", "-fps_mode", "passthrough",
     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
)  # fmt: skip
folha = Image.new("RGB", (w * col, h * -(-len(quadros) // col)))
for j, (i, f) in enumerate(quadros):
    q = Image.frombytes("RGB", (w, h), bruto[j * w * h * 3 : (j + 1) * w * h * 3])
    ImageDraw.Draw(q).text(
        (6, 4), f"{i + 1}  {f / 30:.2f}s", fill="white", stroke_width=2, stroke_fill="black"
    )
    folha.paste(q, (j % col * w, j // col * h))
folha.save(saida, quality=90)
print(saida, len(quadros), "quadros")
