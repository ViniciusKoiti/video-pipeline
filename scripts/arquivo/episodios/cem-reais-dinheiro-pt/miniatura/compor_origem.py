"""Miniatura do cem-reais-dinheiro-pt na forma da capa do vídeo de origem (WnSpOP-SyMc; forma, não conteúdo): fundo
escuro com brilho laranja e brasas, a nota de R$ 100 queimando no meio, dois personagens frente a frente (um aponta, o
outro com a mão no queixo) e o letreiro alto e estreito embaixo, branco com a última palavra em amarelo.

No lugar das pessoas, duas capivaras do motion-kit (render com fundo transparente, `kit/lotes/miniatura/
content-duas.json`); a nota é a `note-100` do kit (`content-nota.json`); fogo, brasas e brilho são desenhados aqui,
em código. Tudo `Original`. Fonte: Roboto Condensed Bold (Apache-2.0). 1280x720, Pillow + numpy.

Uso, da pasta do episódio, com o Python que tem Pillow (ambiente do rembg):
    ~/.local/share/rembg-env/bin/python -I miniatura/compor_origem.py <nota-quadro.png>
"""

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
PASTA = Path("miniatura")
FONTE = "/usr/share/fonts/truetype/roboto/unhinted/RobotoCondensed-Bold.ttf"
BRANCO, AMARELO, LARANJA = (255, 255, 255), (255, 214, 0), (255, 140, 0)
VARIANTES = {
    "D-sobrou-11": ("SOBROU", "R$ 11!"),
    "E-vale-so-11": ("VALE SÓ", "R$ 11!"),
}


def fundo(rng: random.Random) -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    base = np.zeros((H, W, 3))
    top, bottom = np.array([8, 9, 16]), np.array([34, 18, 8])
    base += top * (1 - y)[..., None] + bottom * y[..., None]
    glow = np.exp(-(((x - 0.55) / 0.55) ** 2 + ((y - 1.05) / 0.38) ** 2))
    base += glow[..., None] * np.array([255, 120, 10]) * 0.85
    side = np.exp(-(((x - 0.95) / 0.25) ** 2 + ((y - 0.85) / 0.3) ** 2))
    base += side[..., None] * np.array([255, 190, 0]) * 0.35
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def brasas(rng: random.Random, n: int, perto: tuple[float, float] | None = None) -> Image.Image:
    camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    for _ in range(n):
        if perto and rng.random() < 0.6:
            cx, cy = perto[0] + rng.gauss(0, 170), perto[1] + rng.gauss(0, 120)
        else:
            cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.choice([1.5, 2, 2.5, 3, 4, 6, 9])
        cor = rng.choice([(255, 170, 40), (255, 120, 20), (255, 210, 90)])
        alfa = int(rng.uniform(120, 255) if r < 5 else rng.uniform(60, 130))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*cor, alfa))
    return camada.filter(ImageFilter.GaussianBlur(1.2))


def recortar_nota(quadro: Path) -> Image.Image:
    img = Image.open(quadro).convert("RGB")
    a = np.asarray(img).astype(int)
    escuro = a.sum(axis=2) < 240
    escuro[:150, :] = escuro[900:, :] = False
    escuro[:, :200] = escuro[:, 1750:] = False
    ys, xs = np.nonzero(escuro)
    nota = img.crop((xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3)).convert("RGBA")
    arr = np.asarray(nota).copy()
    claro = arr[..., :3].sum(axis=2) > 600
    arr[claro, :3] = (182, 222, 214)  # o miolo em verde-azulado, como a cédula
    nota = Image.fromarray(arr)
    for canto in ((0, 0), (nota.width - 1, 0), (0, nota.height - 1), (nota.width - 1, nota.height - 1)):
        ImageDraw.floodfill(nota, canto, (0, 0, 0, 0), thresh=40)  # o branco do quadro fora da borda torta
    return nota


def queimar(nota: Image.Image, rng: random.Random) -> Image.Image:
    """A ponta direita da nota queimada: borda irregular, carvão e chamas que sobem."""
    pad = 220
    w, h = nota.size
    tela = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    arr = np.asarray(nota).astype(float).copy()
    yy = np.arange(h)
    fase = [rng.uniform(0, 6) for _ in range(3)]
    borda = 0.68 * w + 26 * np.sin(yy / 23 + fase[0]) + 14 * np.sin(yy / 9 + fase[1]) + 8 * np.sin(yy / 4 + fase[2])
    xx = np.arange(w)[None, :]
    dist = borda[:, None] - xx
    arr[..., 3] = np.where(dist < 0, 0, arr[..., 3])
    carvao = np.clip(1 - dist / 34, 0, 1)
    tom = np.clip(1 - dist / 110, 0, 1) * 0.45
    for c, alvo in enumerate((25, 12, 6)):
        arr[..., c] = arr[..., c] * (1 - np.maximum(carvao, tom)) + alvo * np.maximum(carvao, tom)
    tela.paste(Image.fromarray(arr.astype(np.uint8)), (pad, pad))
    fogo = Image.new("RGBA", tela.size, (0, 0, 0, 0))
    for blur, so_base in ((7, False), (3, True)):  # chama solta e, por cima, o miolo mais vivo
        camada = Image.new("RGBA", tela.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(camada)
        for y in range(0, h, 7):
            bx, by = pad + borda[y], pad + y
            alto = rng.uniform(60, 150) * (1.25 if y < h * 0.35 else 1.0)
            deriva = rng.uniform(5, 35)
            rmax = rng.uniform(10, 18)
            for k in range(14):
                f = k / 13
                if so_base and f > 0.45:
                    break
                px, py = bx + rng.gauss(0, 5) + f * deriva, by - f * alto
                r = (1 - f) * rmax + 2
                if f < 0.3:
                    cor = (255, 214, 60)
                elif f < 0.6:
                    cor = (255, 128, 0)
                else:
                    cor = (215, 40, 0)
                alfa = int(255 * (1 - f) ** 0.9 * (0.9 if so_base else 0.75))
                d.ellipse((px - r, py - r, px + r, py + r), fill=(*cor, alfa))
        fogo = Image.alpha_composite(fogo, camada.filter(ImageFilter.GaussianBlur(blur)))
    brilho = fogo.filter(ImageFilter.GaussianBlur(28))
    return Image.alpha_composite(Image.alpha_composite(brilho, tela), fogo)


def capivaras(caminho: Path) -> tuple[Image.Image, Image.Image]:
    duas = Image.open(caminho).convert("RGBA")
    meio = duas.width // 2
    return duas.crop((0, 0, meio, duas.height)), duas.crop((meio, 0, duas.width, duas.height))


def aquecer(img: Image.Image) -> Image.Image:
    """Luz quente de baixo e dos lados sobre tudo, como o fogo iluminando a cena."""
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    luz = np.clip(0.55 * y ** 2 + 0.15 * np.exp(-(((x - 0.5) / 0.2) ** 2)), 0, 1)
    arr = np.asarray(img.convert("RGB")).astype(float)
    quente = arr + (np.array([255, 130, 30]) - arr) * luz[..., None] * 0.28
    return Image.fromarray(np.clip(quente, 0, 255).astype(np.uint8)).convert("RGBA")


def letreiro(img: Image.Image, textos: tuple[str, str]) -> Image.Image:
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for texto, cor, altura, x, base, grad in ((textos[0], BRANCO, 118, 56, 688, False), (textos[1], AMARELO, 300, None, 700, True)):
        fonte = ImageFont.truetype(FONTE, 200)
        caixa = fonte.getbbox(texto)
        palavra = Image.new("RGBA", (caixa[2] + 20, caixa[3] + 20), (0, 0, 0, 0))
        ImageDraw.Draw(palavra).text((10 - caixa[0], 10 - caixa[1]), texto, font=fonte, fill=(255, 255, 255, 255))
        fator = altura / (caixa[3] - caixa[1])
        palavra = palavra.resize((int(palavra.width * fator * 0.8), int(palavra.height * fator)), Image.LANCZOS)
        alfa = palavra.split()[3]
        if grad:  # amarelo em cima, laranja embaixo, como o "SUA!" da capa de origem
            g = np.linspace(0, 1, palavra.height)[:, None, None]
            cores = np.array(AMARELO) * (1 - g * 0.55) + np.array(LARANJA) * g * 0.55
            cheio = Image.fromarray(np.broadcast_to(cores, (palavra.height, palavra.width, 3)).astype(np.uint8))
        else:
            cheio = Image.new("RGB", palavra.size, cor)
        cheio.putalpha(alfa)
        topo = base - palavra.height + 10
        x = W - palavra.width - 36 if x is None else x
        camada.alpha_composite(cheio, (x, topo))
        preto = Image.new("RGBA", palavra.size, (0, 0, 0, 0))
        preto.putalpha(alfa.point(lambda v: int(v * 0.85)))
        sombra.alpha_composite(preto, (x + 6, topo + 8))
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    brilho = camada.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.5))
    return Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(img, sombra), brilho), camada)


def main(quadro_nota: Path) -> None:
    rng = random.Random(1994)
    base = fundo(rng)
    base.alpha_composite(brasas(rng, 90))
    nota = queimar(recortar_nota(quadro_nota).resize((440, 200), Image.LANCZOS), rng).rotate(12, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(nota, (640 - nota.width // 2, 250 - nota.height // 2))
    base.alpha_composite(brasas(rng, 140, perto=(700, 220)))
    esq, dir_ = capivaras(PASTA / "duas-capivaras.png")
    escala = 0.68
    for cap, cx in ((esq, 250), (dir_, 1040)):
        cap = cap.resize((int(cap.width * escala), int(cap.height * escala)), Image.LANCZOS)
        caixa = cap.getbbox()
        cap = cap.crop(caixa)
        base.alpha_composite(cap, (cx - cap.width // 2, 70))
    base = aquecer(base)
    for nome, textos in VARIANTES.items():
        final = letreiro(base.copy(), textos)
        final.alpha_composite(brasas(random.Random(7), 25))
        final = final.convert("RGB")
        final.save(PASTA / f"miniatura-{nome}.jpg", quality=92)
        final.resize((320, 180), Image.LANCZOS).save(PASTA / f"miniatura-{nome}-320.jpg", quality=92)
        print(nome)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
