"""Tela do gancho (S01–S03, 0:00–0:29) do ser-bom-custa-caro, pedido do dono em 2026-11-24: o título bem grande no
alto, a pixel art da abertura embaixo à esquerda e um vídeo satisfatório (areia cinética, CC BY, YouTube) numa janela
à direita. `titulo` grava o título em pixel dourado (fonte bitmap do kit, engrossada como na miniatura);
`prova` monta 3 quadros parados; `video` refaz o lote da abertura com essa moldura (ffmpeg).

    python3 data/episodes/ser-bom-custa-caro/kit/gancho.py titulo <pasta do review do lote miniatura>
    python3 data/episodes/ser-bom-custa-caro/kit/gancho.py prova <mp4 da abertura>
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
EP = HERE.parent
CLIPE = EP.parent / "ainda-nao-adulto-short-1" / "satisfatorio" / "SjyodPFsJxU.mp4"  # ficha: satisfatorio/licenca.json
CLIPE_INI = 14.0  # a faca cortando a areia vai de ~14 s a ~43 s do clipe
TITULO = HERE / "gancho" / "titulo.png"
W, H, C = 1920, 1080, 12
FUNDO = (18, 14, 20)
PIX = (40, 320, 1280, 720)   # x, y, w, h da pixel art
JAN = (1360, 320, 520, 720)  # janela do satisfatório
TIT_Y, TIT_W = 150, 1840     # centro e largura do título


def titulo(pasta: Path) -> None:
    TITULO.parent.mkdir(exist_ok=True)
    titulo_img(pasta, "p-titulo", TIT_W).save(TITULO)


def titulo_img(pasta: Path, cena: str, largura: int) -> Image.Image:
    """Texto de uma cena do lote `miniatura` (grade 320 × 180, fundo verde) em pixel dourado com contorno e sombra."""
    a = np.asarray(Image.open(next(pasta.glob(f"*-{cena}-end-*.png"))).convert("RGB").resize((W, H), Image.NEAREST)).astype(int)
    g = (~((a[..., 1] > 200) & (a[..., 0] < 80))).reshape(180, 6, 320, 6).mean(axis=(1, 3)) > 0.5  # grade 320 × 180 do título

    def dil(x, n):
        y = x.copy()
        for _ in range(n):
            z = y.copy(); z[1:] |= y[:-1]; z[:-1] |= y[1:]; z[:, 1:] |= y[:, :-1]; z[:, :-1] |= y[:, 1:]; y = z
        return y
    letra = g
    borda = dil(letra, 1)
    sombra = np.roll(np.roll(borda, 1, 0), 1, 1)
    rgba = np.zeros((180, 320, 4), np.uint8)
    rgba[sombra] = (0, 0, 0, 160); rgba[borda] = (28, 14, 6, 255)
    ys, _ = np.nonzero(letra); meio = (ys.min() + ys.max()) / 2
    for y, x in zip(*np.nonzero(letra)):
        rgba[y, x] = (255, 226, 120, 255) if y < meio else (236, 160, 40, 255)
    im = Image.fromarray(rgba, "RGBA"); im = im.crop(im.getbbox())
    k = largura / im.width
    return im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)


def moldura(img: Image.Image, box) -> None:
    """Contorno em degraus de pixel: escuro por fora, dourado por dentro."""
    x, y, w, h = box
    a = np.asarray(img).copy()
    for d, cor in ((12, (28, 14, 6)), (6, (236, 160, 40))):
        a[y - d:y, x - d:x + w + d] = cor; a[y + h:y + h + d, x - d:x + w + d] = cor
        a[y - d:y + h + d, x - d:x] = cor; a[y - d:y + h + d, x + w:x + w + d] = cor
    img.paste(Image.fromarray(a))


def quadro(mp4: Path, t: float) -> Image.Image:
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    from io import BytesIO
    return Image.open(BytesIO(out)).convert("RGB")


def janela(t: float) -> Image.Image:
    q = quadro(CLIPE, CLIPE_INI + t)
    w, h = JAN[2], JAN[3]
    q = q.resize((w, round(q.height * w / q.width)))
    top = (q.height - h) // 2
    return q.crop((0, top, w, top + h))


def tela(pix: Image.Image, jan: Image.Image) -> Image.Image:
    img = Image.new("RGB", (W, H), FUNDO)
    img.paste(pix.resize((PIX[2], PIX[3]), Image.NEAREST), PIX[:2])
    img.paste(jan, JAN[:2])
    moldura(img, PIX); moldura(img, JAN)
    t = Image.open(TITULO)
    img.paste(t, ((W - t.width) // 2, TIT_Y - t.height // 2), t)
    return img


def prova(abertura: Path) -> None:
    out = HERE / "gancho"
    out.mkdir(exist_ok=True)
    quadros = [tela(quadro(abertura, s), janela(s)) for s in (3.0, 9.5, 20.0)]
    for i, q in enumerate(quadros):
        q.save(out / f"prova-{i + 1}.jpg", quality=92)
    folha = Image.new("RGB", (W, H * 3 // 2))
    for i, q in enumerate(quadros):
        folha.paste(q.resize((W // 2, H // 2)), ((i % 2) * W // 2, (i // 2) * H // 2))
    folha.save(out / "folha-prova.jpg", quality=90)


def longa(abertura: Path) -> None:
    """Versão do longo: a pixel art em tela cheia e o título grande por cima, no alto (sobre o céu da janela)."""
    out = HERE / "gancho"
    t = Image.open(TITULO)
    for s in (1.0, 3.0, 6.0):
        img = quadro(abertura, s)
        img.paste(t, ((W - t.width) // 2, 40), t)
        img.save(out / f"longa-{s:.0f}s.jpg", quality=92)


if __name__ == "__main__":
    {"titulo": titulo, "prova": prova, "longa": longa}[sys.argv[1]](Path(sys.argv[2]))
