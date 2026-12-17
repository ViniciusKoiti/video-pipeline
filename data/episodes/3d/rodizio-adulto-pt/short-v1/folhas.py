"""Comparação com o v2 (boneco Kenney) e folha de contato de um quadro por segundo.

Uso, na pasta do episódio:
  <python com pillow> short-v1/folhas.py <v2.mp4 antigo> <v1.mp4 novo>
  <python com pillow> short-v1/folhas.py antes-depois short-v1/saida/v1.mp4 short-v1/saida/v2.mp4
  <python com pillow> short-v1/folhas.py folha short-v1/saida/v3.mp4 folha-v3.jpg
"""

import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
TEMPOS = (0.0, 2.2, 4.6, 9.3, 17.0, 22.2)
# os cinco pontos do v2: título, recorte no quadro de 1080x1920 e quadros (a partir de 0)
PONTOS = (
    ("1. Tranco da cabeça do garçom", (560, 740, 960, 1140), (786, 787, 788, 790)),
    ("2. Picanha no rosto do garçom", (300, 330, 1080, 980), (433, 435, 436, 437)),
    ("3. Garçom fora da borda e fatia caindo", (280, 250, 1080, 1560), (440, 447, 450, 453)),
    ("4. Boca do susto", (180, 560, 560, 940), (643, 645, 648, 652)),
    ("4b. O mesmo susto em 0,9 s e em 22 s", (0, 0, 0, 0), (27, 30, 665, 675)),
    ("5. Espeto e legenda", (0, 700, 1080, 1560), (745, 822, 846, 856)),
)
BOCAS = {
    27: (230, 760, 610, 1140),
    30: (230, 760, 610, 1140),
    665: (530, 540, 910, 920),
    675: (530, 540, 910, 920),
}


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
    fonte = ImageFont.truetype(str(AQUI / "fonte.woff2"), 26)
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


def antes_depois(antigo: str, novo: str) -> None:
    """Uma linha por ponto: à esquerda os quadros do v1, à direita os mesmos quadros do v2."""
    fonte, larg, m = ImageFont.truetype(str(AQUI / "fonte.woff2"), 26), 290, 8
    linhas = []
    for titulo, caixa, quadros in PONTOS:
        lados = []
        for video in (antigo, novo):
            ims = []
            for f in quadros:
                im = quadro(video, (f - 0.3) / 30, 1080).crop(BOCAS.get(f, caixa))
                ims.append(im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS))
            lados.append(ims)
        linhas.append((titulo, quadros, lados))
    altura = sum(lados[0][0].height + 76 for _, _, lados in linhas) + m
    folha = Image.new("RGB", (8 * (larg + m) + 40, altura), "#1c1410")
    d, y = ImageDraw.Draw(folha), m
    for titulo, quadros, lados in linhas:
        for k, (nome, ims) in enumerate(zip(("ANTES (v1)", "DEPOIS (v2)"), lados, strict=True)):
            x0 = m + k * (4 * (larg + m) + 24)
            d.text((x0, y), f"{nome}  {titulo}", fill="#ffe4a8", font=fonte)
            for j, (f, im) in enumerate(zip(quadros, ims, strict=True)):
                d.text(
                    (x0 + j * (larg + m), y + 34),
                    f"{f / 30:.2f} s".replace(".", ","),
                    fill="#fff",
                    font=fonte,
                )
                folha.paste(im, (x0 + j * (larg + m), y + 66))
        y += lados[0][0].height + 76
    folha.save(AQUI / "saida" / "antes-depois.jpg", quality=90)
    print(folha.size)


def folha(video: str, nome: str) -> None:
    segundos = [(f"{t} s", quadro(video, float(t), 270)) for t in range(29)]
    montar([("", segundos[i : i + 10]) for i in range(0, 29, 10)], AQUI / "saida" / nome)


def main() -> None:
    if sys.argv[1] == "antes-depois":
        antes_depois(*sys.argv[2:4])
        return
    if sys.argv[1] == "folha":
        folha(*sys.argv[2:4])
        return
    antigo, novo = sys.argv[1:3]
    montar(
        [
            (nome, [(f"{t:.1f} s".replace(".", ","), quadro(v, t, 360)) for t in TEMPOS])
            for nome, v in (("antes", antigo), ("agora", novo))
        ],
        AQUI / "saida" / "comparacao.jpg",
    )
    folha(novo, "folha.jpg")


main()
