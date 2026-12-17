"""Comparação com o v2 (boneco Kenney) e folha de contato de um quadro por segundo.

Uso, na pasta do episódio: <python com pillow> short-v1/folhas.py <v2.mp4 antigo> <v1.mp4 novo>
"""

import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
TEMPOS = (0.0, 2.2, 4.6, 9.3, 17.0, 22.2)


def quadro(video: str, t: float, largura: int) -> Image.Image:
    dados = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            f"{t:.3f}",
            "-i",
            video,
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-c:v",
            "png",
            "-",
        ],
        capture_output=True,
        check=True,
    ).stdout
    im = Image.open(BytesIO(dados)).convert("RGB")
    return im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)


def montar(linhas: list[tuple[str, list[tuple[str, Image.Image]]]], saida: Path) -> None:
    fonte = ImageFont.load_default(26)
    w, h = linhas[0][1][0][1].size
    m = 10
    cols = max(len(q) for _, q in linhas)
    folha = Image.new("RGB", (cols * (w + m) + m, len(linhas) * (h + 46) + m), "#1c1410")
    d = ImageDraw.Draw(folha)
    for i, (titulo, quadros) in enumerate(linhas):
        for j, (rotulo, im) in enumerate(quadros):
            x, y = m + j * (w + m), m + i * (h + 46)
            d.text((x + 4, y + 2), f"{titulo} {rotulo}".strip(), fill="#ffe4a8", font=fonte)
            folha.paste(im, (x, y + 36))
    folha.save(saida, quality=90)
    print(saida, folha.size)


def main() -> None:
    antigo, novo = sys.argv[1:3]
    montar(
        [
            (nome, [(f"{t:.1f} s".replace(".", ","), quadro(v, t, 360)) for t in TEMPOS])
            for nome, v in (("antes", antigo), ("agora", novo))
        ],
        AQUI / "saida" / "comparacao.jpg",
    )
    segundos = [(f"{t} s", quadro(novo, float(t), 270)) for t in range(29)]
    montar([("", segundos[i : i + 10]) for i in range(0, 29, 10)], AQUI / "saida" / "folha.jpg")


main()
