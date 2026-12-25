"""Folha de quadros. Uso: folha.py <mp4> <saida> [passo em s]   |   folha.py <pasta de jpg> <saida>"""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

orig, saida = Path(sys.argv[1]), sys.argv[2]
w, h = 360, 640
if orig.is_dir():
    q = [(int(p.stem) / 30, Image.open(p).convert("RGB").resize((w, h))) for p in sorted(orig.glob("*.jpg"))]
else:
    passo = round(float(sys.argv[3] if len(sys.argv) > 3 else 0.5) * 30)
    b = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(orig),
            "-vf",
            f"select=not(mod(n\\,{passo})),scale={w}:{h}",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    q = [
        (i * passo / 30, Image.frombytes("RGB", (w, h), b[i * w * h * 3 : (i + 1) * w * h * 3]))
        for i in range(len(b) // (w * h * 3))
    ]
col = min(6, len(q))
f = Image.new("RGB", (w * col, h * -(-len(q) // col)))
for i, (t, im) in enumerate(q):
    ImageDraw.Draw(im).text((8, 6), f"{t:.2f} s", fill="white", stroke_width=2, stroke_fill="black")
    f.paste(im, (i % col * w, i // col * h))
f.save(saida, quality=90)
print(saida, len(q), "quadros")
