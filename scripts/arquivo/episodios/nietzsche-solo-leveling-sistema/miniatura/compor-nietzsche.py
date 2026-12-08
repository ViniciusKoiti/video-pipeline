"""Miniatura do Nietzsche: retrato à direita com máscara suave e palavra larga à esquerda (script avulso, 1280x720)."""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H = 1280, 720
FONTE = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FOTO = "assets/commons-nietzsche-foto-1.jpg"


def vinheta(img, forca=0.5):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((-250, -250, W + 250, H + 250), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(img, ImageEnhance.Brightness(img).enhance(forca), m)


def retrato(altura=H, x_dir=W):
    f = Image.open(FOTO).convert("L")
    f = ImageOps.autocontrast(f, cutoff=0.5)
    f = ImageEnhance.Contrast(f).enhance(1.15)
    larg = round(f.width * altura / f.height)
    f = f.resize((larg, altura), Image.LANCZOS).convert("RGB")
    m = Image.new("L", (larg, altura), 255)
    d = ImageDraw.Draw(m)
    fade = int(larg * 0.20)
    for i in range(fade):  # borda esquerda some no fundo
        d.line([(i, 0), (i, altura)], fill=int(255 * (i / fade) ** 1.1))
    return f, m, x_dir - larg


def palavra(texto, largura_max, esticar=1.25):
    tam = 400
    while True:
        fonte = ImageFont.truetype(FONTE, tam)
        box = fonte.getbbox(texto)
        w, h = (box[2] - box[0]) * esticar, box[3] - box[1]
        if w <= largura_max or tam < 60:
            break
        tam -= 6
    img = Image.new("RGBA", (box[2] - box[0] + 20, box[3] - box[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((10 - box[0], 10 - box[1]), texto, font=fonte, fill=(255, 255, 255, 255))
    return img.resize((round(img.width * esticar), img.height), Image.LANCZOS)


def montar(saida, texto, fundo="#0b0b0e", cor_texto=(255, 255, 255), vermelho=False):
    bg = vinheta(Image.new("RGB", (W, H), fundo), 0.55)
    f, m, x = retrato()
    bg.paste(f, (x, 0), m)
    t = palavra(texto, 760)
    cor = Image.new("RGBA", t.size, cor_texto + (255,))
    cor.putalpha(t.getchannel("A"))
    sombra = Image.new("RGBA", t.size, (0, 0, 0, 255))
    sombra.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(10)))
    px, py = 50, (H - t.height) // 2 + 10
    bg = bg.convert("RGBA")
    bg.alpha_composite(sombra, (px + 6, py + 8))
    bg.alpha_composite(cor, (px, py))
    if vermelho:
        faixa = Image.new("RGBA", (t.width, 14), (216, 0, 0, 255))
        bg.alpha_composite(faixa, (px, py + t.height + 18))
    bg = bg.convert("RGB")
    bg.save(saida, quality=92)
    bg.resize((320, 180), Image.LANCZOS).save(saida.replace(".jpg", "-320.jpg"), quality=90)


montar("miniatura/miniatura-A-obedece.jpg", "OBEDECE?")
montar("miniatura/miniatura-B-se-supera.jpg", "SE SUPERA?")
montar("miniatura/miniatura-C-vermelho-obedece.jpg", "OBEDECE?", fundo="#8a0000")
montar("miniatura/miniatura-D-obedece-faixa.jpg", "OBEDECE?", vermelho=True)
