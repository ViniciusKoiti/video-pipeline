"""Folha de quadros do master v4: cada quadro sai do MP4 codificado.
Os tempos são lógicos e viram tempo de saída pelo ritmo. Requer Pillow."""

import io
import json
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "saida" / os.environ.get("VERSAO", "v4")
RITMO = json.loads((HERE / "ritmo.json").read_text())
NOS = RITMO["nos"]
DURACAO = RITMO["duracao"]
COLS = 5
ROWS = [
    [(0.0, "Selo de caso real"), (7.0, "Bombeiros"), (9.5, "E o banco? corta"),
     (16.6, "Recebe hoje"), (19.5, "Paga depois")],
    [(29.8, "Caminhão sai"), (33.6, "Garra no porão"), (36.5, "Fornecedor na etiqueta"),
     (42.5, "E o lucro?"), (47.5, "Verba de propaganda")],
    [(54.3, "No caixa?"), (58.6, "Auditoria pergunta"), (62.0, "Polícia Federal"),
     (66.0, "Risco sacado"), (70.5, "Tudo OK")],
    [(74.5, "Selic sobe"), (81.2, "Maleta NOVO CEO"), (82.8, "Rachadura"),
     (88.0, "Alçapão abre"), (92.3, "11 de janeiro")],
    [(98.5, "12 de janeiro"), (103.5, "Lista de credores"), (110.5, "Caso Americanas"),
     (114.8, "Caixa"), (119.0, "Porão")],
]


def para_saida(t):
    for (l0, o0), (l1, o1) in zip(NOS, NOS[1:], strict=False):
        if l0 <= t <= l1:
            return o0 + (t - l0) * (o1 - o0) / (l1 - l0)
    return NOS[-1][1]


def main():
    width, height = 216, 384
    margin, gap = 26, 10
    largura = margin * 2 + COLS * width + gap * (COLS - 1)
    altura_folha = 125 + len(ROWS) * (height + 60) + 20
    sheet = Image.new("RGB", (largura, altura_folha), "#ece8df")
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.truetype(str(HERE / "fontes/Lato-Black.ttf"), 42)
    sub = ImageFont.truetype(str(HERE / "fontes/RobotoCondensed-Bold.ttf"), 22)
    small = ImageFont.truetype(str(HERE / "fontes/RobotoCondensed-Bold.ttf"), 18)
    draw.text((margin, 20), f"CASO AMERICANAS  {os.environ.get('VERSAO', 'v4')}", font=title, fill="#203746")
    draw.text(
        (margin, 76),
        f"Folha do master   /   {int(DURACAO // 60):02}:{DURACAO % 60:04.1f}   /   1080 × 1920   /   24 fps",
        font=sub,
        fill="#733d32",
    )
    for r, row in enumerate(ROWS):
        for c, (t, label) in enumerate(row):
            x = margin + c * (width + gap)
            y = 123 + r * (height + 60)
            s = para_saida(t)
            raw = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-ss", f"{s:.4f}", "-i", str(OUT / "americanas-final.mp4"),
                 "-frames:v", "1", "-vf", f"scale={width}:{height}", "-f", "image2pipe", "-vcodec", "png",
                 "-"]
            )
            sheet.paste(Image.open(io.BytesIO(raw)), (x, y))
            draw.text((x, y + height + 4), f"{int(s) // 60:02}:{s % 60:05.2f}", font=small, fill="#a73931")
            draw.text((x, y + height + 25), label, font=small, fill="#233744")
    sheet.save(OUT / "folha-de-quadros.jpg", quality=92, subsampling=0)


if __name__ == "__main__":
    main()
