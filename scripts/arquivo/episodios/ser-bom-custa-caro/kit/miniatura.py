"""Miniaturas do ser-bom-custa-caro em pixel art (estilo do canal de referência @pixelgeekBr: dois mundos lado a lado,
faixa de luz no meio e palavra grande dourada em pixel). Os quadros saem do `review` do lote `miniatura` do kit
(retratos e cenários do próprio kit; a palavra na fonte bitmap do kit, engrossada aqui em células de 12 px).

    python3 data/episodes/ser-bom-custa-caro/kit/miniatura.py <pasta do review>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

R = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[1] / "miniatura"
W, H, C = 1920, 1080, 12  # célula da grade 160 × 90


def quadro(nome):
    return Image.open(next(R.glob(f"*-{nome}-end-*.png"))).convert("RGB").resize((W, H), Image.NEAREST)


def palavra(nome):
    """Máscara da palavra por célula (160 × 90), engrossada, com contorno escuro, dois tons de ouro e sombra."""
    a = np.asarray(Image.open(next(R.glob(f"*-{nome}-end-*.png"))).convert("RGB").resize((W, H), Image.NEAREST)).astype(int)
    m = ~((a[..., 1] > 200) & (a[..., 0] < 80))
    g = m.reshape(90, C, 160, C).mean(axis=(1, 3)) > 0.5

    def dil(x, n=1):
        y = x.copy()
        for _ in range(n):
            z = y.copy()
            z[1:] |= y[:-1]; z[:-1] |= y[1:]; z[:, 1:] |= y[:, :-1]; z[:, :-1] |= y[:, 1:]
            y = z
        return y
    letra = g | np.roll(g, 1, axis=1)  # traço com 2 células de largura
    borda = dil(letra, 2)
    sombra = np.roll(np.roll(borda, 2, 0), 2, 1)
    rgba = np.zeros((90, 160, 4), np.uint8)
    rgba[sombra] = (0, 0, 0, 150)
    rgba[borda] = (28, 14, 6, 255)
    ys, _ = np.nonzero(letra)
    meio = (ys.min() + ys.max()) / 2 if len(ys) else 45
    for y, x in zip(*np.nonzero(letra)):
        rgba[y, x] = (255, 226, 120, 255) if y < meio else (236, 160, 40, 255)
    im = Image.fromarray(rgba, "RGBA")
    return im.crop(im.getbbox())


def pôr(fundo, nome, cx, cy, largura):
    """Cola a palavra centrada em (cx, cy), com a largura dada, ampliada sem suavizar (múltiplo da célula)."""
    w = palavra(nome)
    k = largura / w.width
    w = w.resize((round(w.width * k), round(w.height * k)), Image.NEAREST)
    fundo.paste(w, (cx - w.width // 2, cy - w.height // 2), w)


def tingir(im, cor, forca):
    return Image.blend(im, Image.new("RGB", im.size, cor), forca)


def dividir(esq, dir_, corte=W // 2):
    """Junta duas metades com uma faixa de luz em zigue-zague, em degraus de célula."""
    out = dir_.copy()
    mask = Image.new("L", (W, H), 0)
    px = mask.load()
    for yc in range(H // C):
        off = (C * 2) * ((yc // 3) % 3 - 1)
        for y in range(yc * C, yc * C + C):
            for x in range(0, corte + off):
                px[x, y] = 255
    out.paste(esq, (0, 0), mask)
    a = np.asarray(out).copy()
    m = np.asarray(mask) > 0
    edge = m ^ np.roll(m, C, axis=1)
    edge[:, : corte - C * 4] = False
    edge[:, corte + C * 4 :] = False
    for k, (cor) in enumerate([(255, 250, 220), (250, 210, 120)]):
        e = edge if k == 0 else (np.roll(edge, -C, 1) | np.roll(edge, C, 1))
        a[e & ~(a.sum(-1) > 700)] = cor if k else a[e & ~(a.sum(-1) > 700)]
    a[edge] = (255, 248, 220)
    return Image.fromarray(a)


def metade(im, cx):
    """Recorta 960 px centrados em cx e devolve uma imagem 1920 com o recorte no lugar certo depois."""
    x0 = max(0, min(W - W // 2, cx - W // 4))
    return im.crop((x0, 0, x0 + W // 2, H))


def salvar(im, nome):
    OUT.mkdir(exist_ok=True)
    im.save(OUT / f"{nome}.jpg", quality=92)
    im.resize((1280, 720), Image.NEAREST).save(OUT / f"{nome}-1280.jpg", quality=92)
    im.resize((320, 180), Image.LANCZOS).save(OUT / f"{nome}-320.jpg", quality=92)


rosto, mesa, dosto, principe = quadro("ela-rosto"), quadro("ela-mesa"), quadro("dosto-rosto"), quadro("principe")

# A: ela sozinha (a capa da pauta), deslocada para a esquerda; CARO? no lado da luz
a = rosto.crop((int(W * 0.10), 0, W, H)).resize((W, H), Image.NEAREST) if False else rosto.copy()
a = Image.new("RGB", (W, H)); a.paste(rosto.crop((int(W * 0.12), 0, W, H)), (0, 0)); a.paste(rosto.crop((W - int(W * 0.12), 0, W, H)), (W - int(W * 0.12), 0))
pôr(a, "p-caro", int(W * 0.79), int(H * 0.40), int(W * 0.38))
salvar(a, "miniatura-A-caro")

esq = Image.new("RGB", (W, H)); esq.paste(metade(rosto, int(W * 0.58)), (0, 0))
esq = tingir(esq, (40, 70, 160), 0.12)

# B: hoje × o livro: ela (azul) e o príncipe no salão (sépia, recorte 2× em volta dele); SER BOM? embaixo, no meio
cx, cy = int(W * 330 / 640), int(H * 250 / 360)
pr = principe.crop((cx - W // 4, cy - H // 4 - C * 6, cx + W // 4, cy + H // 4 - C * 6)).resize((W, H), Image.NEAREST)
dirr = Image.new("RGB", (W, H)); dirr.paste(metade(pr, W // 2), (W // 2, 0))
b = dividir(esq, tingir(dirr, (200, 140, 60), 0.10))
pôr(b, "p-serbom", W // 2, int(H * 0.84), int(W * 0.62))
salvar(b, "miniatura-B-serbom")

# C: ela × Dostoiévski (fora da pauta: pensador na capa); CARO? embaixo, no meio
dirr = Image.new("RGB", (W, H)); dirr.paste(metade(dosto, W // 2), (W // 2, 0))
c = dividir(esq, tingir(dirr, (220, 130, 40), 0.12))
pôr(c, "p-caro", W // 2, int(H * 0.84), int(W * 0.40))
salvar(c, "miniatura-C-dostoievski")
print("ok", OUT)
