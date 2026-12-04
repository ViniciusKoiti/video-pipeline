"""Maquete da colagem sobre quadro-negro (série "E se", bomba atômica). Quadros parados, sem render.

Uso: python3 -I colagem.py <saida_dir> <world-110m.json> <duas-capivaras.png>
"""

import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
RC = "/usr/share/fonts/truetype/roboto/unhinted/RobotoCondensed-Bold.ttf"
MONO = "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf"
SLAB = "/usr/share/fonts/opentype/roboto/slab/RobotoSlab-Bold.otf"
PAPER = (232, 222, 196)
RED = (196, 38, 38)
CHALK = (238, 236, 228)
INK = (28, 38, 46)


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(RC, size)


def board(seed):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H), (30, 36, 33))
    smudge = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(smudge)
    for _ in range(90):
        x, y = rnd.randint(-200, W), rnd.randint(-200, H)
        w, h = rnd.randint(150, 700), rnd.randint(40, 260)
        d.ellipse([x, y, x + w, y + h], fill=rnd.randint(6, 22))
    smudge = smudge.filter(ImageFilter.GaussianBlur(60))
    im = Image.composite(Image.new("RGB", (W, H), (120, 130, 124)), im, smudge)
    noise = Image.effect_noise((W, H), 18).convert("RGB")
    im = Image.blend(im, noise, 0.06)
    vign = Image.radial_gradient("L").resize((W, H)).point(lambda v: int(v * 0.75))
    return Image.composite(Image.new("RGB", (W, H), (8, 10, 9)), im, vign)


def chalk_text(base, xy, text, size, fill=CHALK, path=RC, angle=0, anchor="la"):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=font(path, size), fill=fill + (255,), anchor=anchor)
    grain = Image.effect_noise((W, H), 90).point(lambda v: 255 if v > 95 else 70)
    a = layer.getchannel("A").point(lambda v: v)
    a = Image.composite(a, Image.new("L", (W, H), 0), grain)
    layer.putalpha(a)
    if angle:
        layer = layer.rotate(angle, center=xy, resample=Image.BICUBIC)
    base.alpha_composite(layer)


def chalk_line(base, pts, width=6, fill=CHALK, dash=0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:], strict=False):
        if not dash:
            d.line([x1, y1, x2, y2], fill=fill + (230,), width=width)
            continue
        n = max(int(math.hypot(x2 - x1, y2 - y1) / dash), 1)
        for i in range(0, n, 2):
            a, b = i / n, min((i + 1) / n, 1)
            d.line(
                [x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b],
                fill=fill + (230,),
                width=width,
            )
    grain = Image.effect_noise((W, H), 90).point(lambda v: 255 if v > 90 else 90)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), grain))
    base.alpha_composite(layer)


def arrow_head(base, tip, frm, fill=CHALK, size=26):
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    for s in (-1, 1):
        a = ang + math.pi - s * 0.5
        chalk_line(base, [tip, (tip[0] + size * math.cos(a), tip[1] + size * math.sin(a))], fill=fill)


def torn(w, h, rnd, color=PAPER, jag=7):
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    pts = []
    for x in range(0, w + 1, 14):
        pts.append((20 + x, 20 + rnd.uniform(-jag, jag)))
    for y in range(0, h + 1, 14):
        pts.append((20 + w + rnd.uniform(-jag, jag), 20 + y))
    for x in range(w, -1, -14):
        pts.append((20 + x, 20 + h + rnd.uniform(-jag, jag)))
    for y in range(h, -1, -14):
        pts.append((20 + rnd.uniform(-jag, jag), 20 + y))
    ImageDraw.Draw(im).polygon(pts, fill=color + (255,))
    tex = Image.effect_noise((w + 40, h + 40), 25).convert("L")
    shade = Image.new("RGBA", im.size, (90, 70, 40, 0))
    shade.putalpha(tex.point(lambda v: int(abs(v - 128) * 0.35)))
    shade.putalpha(Image.composite(shade.getchannel("A"), Image.new("L", im.size, 0), im.getchannel("A")))
    im.alpha_composite(shade)
    return im


def tape(im, rnd, at):
    t = Image.new("RGBA", (120, 34), (236, 228, 190, 150))
    t = t.rotate(rnd.uniform(-25, 25), expand=True, resample=Image.BICUBIC)
    im.alpha_composite(t, (int(at[0] - t.width / 2), int(at[1] - t.height / 2)))


def place(base, piece, center, angle):
    p = piece.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", p.size, (0, 0, 0, 0))
    sh.putalpha(p.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    x, y = int(center[0] - p.width / 2), int(center[1] - p.height / 2)
    base.alpha_composite(sh, (x + 14, y + 18))
    base.alpha_composite(p, (x, y))


def photo_slot(w, h, rnd, label):
    """Recorte com espaço reservado para foto de arquivo (escolhida só no plano de imagens)."""
    p = torn(w, h, rnd, color=(244, 240, 230))
    inner = Image.effect_noise((w - 40, h - 70), 40).convert("RGB")
    inner = Image.blend(inner, Image.new("RGB", inner.size, (110, 110, 106)), 0.6)
    d = ImageDraw.Draw(inner)
    d.rectangle([0, 0, inner.width - 1, inner.height - 1], outline=(60, 60, 60), width=3)
    f = font(RC, 30)
    for i, line in enumerate(label.split("\n")):
        d.text(
            (inner.width / 2, inner.height / 2 - 30 + i * 38), line, font=f, fill=(235, 235, 230), anchor="mm"
        )
    p.paste(inner, (40, 40))
    tape(p, rnd, (w / 2 + 20, 24))
    return p


def document(w, h, rnd, title, lines, bars=()):
    p = torn(w, h, rnd)
    d = ImageDraw.Draw(p)
    d.text((50, 50), title, font=font(MONO, 34), fill=INK)
    d.line([50, 100, w - 10, 100], fill=INK, width=2)
    f = font(MONO, 26)
    for i, line in enumerate(lines):
        y = 125 + i * 40
        if i in bars:
            d.rectangle([50, y, 50 + rnd.randint(int(w * 0.45), int(w * 0.8)), y + 28], fill=(12, 12, 12))
        else:
            d.text((50, y), line, font=f, fill=INK)
    tape(p, rnd, (60, 28))
    tape(p, rnd, (w - 20, h + 10))
    return p


def stamp(text, size=90, color=RED, angle=-12):
    f = font(SLAB, size)
    tw = int(f.getlength(text)) + 60
    th = size + 50
    im = Image.new("RGBA", (tw + 20, th + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, tw + 10, th + 10], outline=color + (255,), width=9)
    d.text((tw / 2 + 10, th / 2 + 12), text, font=f, fill=color + (255,), anchor="mm")
    worn = (
        Image.effect_noise(im.size, 60)
        .filter(ImageFilter.GaussianBlur(1.2))
        .point(lambda v: 0 if v < 70 else 235)
    )
    im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), worn))
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)


def magnifier(base, c, r=95):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(
        [c[0] - r, c[1] - r, c[0] + r, c[1] + r],
        fill=(255, 255, 255, 40),
        outline=(196, 160, 70, 255),
        width=16,
    )
    a = math.radians(45)
    s = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
    d.line([s, (s[0] + 120, s[1] + 120)], fill=(70, 45, 25, 255), width=30)
    base.alpha_composite(layer)


def map_piece(world, ids_box, w, h, rnd, lit):
    west, south, east, north = ids_box
    p = torn(w, h, rnd, color=(214, 226, 222))
    d = ImageDraw.Draw(p)
    k = math.cos(math.radians((south + north) / 2))
    sx = (w - 60) / ((east - west) * k)
    sy = (h - 60) / (north - south)
    s = min(sx, sy)
    ox = 20 + (w - (east - west) * k * s) / 2
    oy = 20 + (h - (north - south) * s) / 2

    def pr(lon, lat):
        return ox + (lon - west) * k * s, oy + (north - lat) * s

    for reg in world:
        color = lit.get(reg["id"])
        for ring in reg["rings"]:
            if all(not (west - 10 < lon < east + 10 and south - 10 < lat < north + 10) for lon, lat in ring):
                continue
            pts = [pr(lon, lat) for lon, lat in ring]
            d.polygon(pts, fill=(color or (236, 228, 205)), outline=(70, 70, 70))
    return p, pr


def capivara(path, crop, height):
    im = Image.open(path).convert("RGBA").crop(crop)
    return im.resize((int(im.width * height / im.height), height), Image.LANCZOS)


def corner(base):
    chalk_text(
        base,
        (W - 30, H - 30),
        "MAQUETE · fotos = espaço reservado · datas e fatos ainda sem ficha",
        24,
        fill=(200, 200, 190),
        anchor="rd",
    )


def cena1(world, cap):
    rnd = random.Random(1)
    b = board(1).convert("RGBA")
    chalk_text(b, (90, 70), "E SE…", 150, fill=(240, 205, 90))
    chalk_text(b, (100, 250), "o Brasil tivesse a bomba?", 92)
    m, _ = map_piece(world, (-82, -56, -32, 13), 520, 600, rnd, {"BRA": (222, 190, 90)})
    place(b, m, (560, 700), -4)
    doc = document(
        560,
        430,
        rnd,
        "CONFIDENCIAL",
        ["PROGRAMA ............", "", "LOCAL: ........", "", "", "ASSUNTO: ..........", ""],
        bars=(1, 3, 4, 6),
    )
    place(b, doc, (1120, 640), 6)
    c = capivara(cap, (180, 140, 960, 1080), 760)
    b.alpha_composite(c, (1330, 330))
    magnifier(b, (1265, 600))
    corner(b)
    return b


def cena2(world, cap):
    rnd = random.Random(2)
    b = board(2).convert("RGBA")
    chalk_text(b, (90, 60), "O QUE ACONTECEU", 84, fill=(240, 205, 90))
    place(
        b,
        photo_slot(640, 430, rnd, "FOTO DE ARQUIVO\ninstalação do programa\n(Commons / Agência Brasil)"),
        (470, 470),
        -5,
    )
    place(
        b,
        photo_slot(480, 340, rnd, "FOTO DE ARQUIVO\nrecorte de jornal\nou documento oficial"),
        (1080, 420),
        7,
    )
    st = stamp("SERRA DO CACHIMBO · PA", 46, color=(235, 232, 220), angle=3)
    b.alpha_composite(st, (1240, 640))
    y = 900
    chalk_line(b, [(120, y), (1800, y)], width=7)
    for x, lab in ((300, "19XX"), (800, "19XX"), (1450, "1990")):
        chalk_line(b, [(x, y - 25), (x, y + 25)], width=7)
        chalk_text(b, (x, y + 70), lab, 46, anchor="mm")
    chalk_text(b, (1450, y - 70), "o projeto é encerrado", 40, anchor="mm")
    corner(b)
    return b


def cena3(world, cap):
    rnd = random.Random(3)
    b = board(3).convert("RGBA")
    chalk_text(b, (90, 60), "A MUDANÇA", 84, fill=(240, 205, 90))
    doc = document(
        620,
        470,
        rnd,
        "1990",
        [
            "Fica encerrado o",
            "programa nuclear",
            "paralelo …",
            "",
            "(documento recriado,",
            " texto a fichar)",
        ],
    )
    place(b, doc, (520, 560), -3)
    b.alpha_composite(stamp("E SE?", 150), (250, 470))
    chalk_line(b, [(900, 560), (1250, 560)], width=7)
    chalk_line(b, [(1250, 560), (1650, 400)], width=7, fill=(150, 150, 145))
    arrow_head(b, (1650, 400), (1250, 560), fill=(150, 150, 145))
    chalk_text(b, (1660, 340), "o que aconteceu", 40, fill=(160, 160, 155), anchor="mm")
    chalk_line(b, [(1250, 560), (1650, 760)], width=8, fill=RED, dash=22)
    arrow_head(b, (1650, 760), (1250, 560), fill=RED)
    chalk_text(b, (1660, 830), "e se não tivesse sido?", 44, fill=(240, 120, 110), anchor="mm")
    corner(b)
    return b


def cena4(world, cap):
    rnd = random.Random(4)
    b = board(4).convert("RGBA")
    chalk_text(b, (90, 60), "O MAIS PROVÁVEL", 84, fill=(240, 205, 90))
    m, pr = map_piece(
        world, (-82, -56, -32, 13), 600, 700, rnd, {"BRA": (222, 190, 90), "ARG": (210, 120, 110)}
    )
    place(b, m, (480, 610), 3)
    place(b, photo_slot(470, 330, rnd, "PAÍS COMPARADO\n(caso real, com ficha)"), (1180, 400), -6)
    b.alpha_composite(stamp("SANÇÃO?", 80, angle=8), (1000, 560))
    chalk_line(b, [(800, 700), (1050, 760)], width=7)
    arrow_head(b, (1050, 760), (800, 700))
    chalk_text(b, (1090, 800), "quanto isso custaria", 52)
    chalk_text(b, (1090, 870), "pra você?", 52, fill=(240, 205, 90))
    c = capivara(cap, (1160, 140, 1720, 1080), 560)
    b.alpha_composite(c, (1520, 520))
    corner(b)
    return b


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with open(sys.argv[2]) as arq:
        world = json.load(arq)
    cap = sys.argv[3]
    frames = []
    for i, fn in enumerate((cena1, cena2, cena3, cena4), 1):
        im = fn(world, cap).convert("RGB")
        im.save(out / f"cena-{i}.jpg", quality=90)
        frames.append(im)
    sheet = Image.new("RGB", (W, H), (0, 0, 0))
    for i, im in enumerate(frames):
        sheet.paste(im.resize((W // 2, H // 2), Image.LANCZOS), ((i % 2) * W // 2, (i // 2) * H // 2))
    sheet.save(out / "folha.jpg", quality=90)
    print("ok", out)


if __name__ == "__main__":
    main()
