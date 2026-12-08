"""Capa de Roma: desenho 24 (você reclinado com a taça) + palavra grande no alto, fonte do canal (Inter Display Black).

Uso: ~/.local/share/rembg-env/bin/python -I miniatura/compor_roma.py   (na pasta do episódio)
Gera miniatura-A-rico.jpg e miniatura-B-roma.jpg (1280x720) e as prévias -320.jpg. Sem recorte: o texto fica na parede
clara, à esquerda da cabeça. Escrito em 2026-12-02; escolha do dono no gate 4.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
FONTE = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
ORIGEM = "imagens-ia/24-voce-reclinado-taca-v2.png"


def base() -> Image.Image:
    im = Image.open(ORIGEM).convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    im = im.crop((0, im.height - H, W, im.height))  # a parte de baixo: mantém a taça e a cama
    grad = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(grad)
    for y in range(H):  # escurece o terço de cima para a palavra branca ler a 320 px
        d.line((0, y, W, y), fill=int(150 * max(0, 1 - y / 330)))
    return Image.composite(Image.new("RGB", (W, H), "#2a140c"), im, grad)


def palavra(im: Image.Image, texto: str, tam: int, esticar: float, x: int, y: int) -> Image.Image:
    f = ImageFont.truetype(FONTE, tam)
    l, t, r, b = f.getbbox(texto)
    camada = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    ImageDraw.Draw(camada).text((20 - l, 20 - t), texto, font=f, fill="white", stroke_width=10, stroke_fill="#2a140c")
    camada = camada.resize((round(camada.width * esticar), camada.height), Image.LANCZOS)
    sombra = Image.new("RGBA", camada.size, (0, 0, 0, 0))
    sombra.paste((0, 0, 0, 170), mask=camada.split()[3])
    sombra = sombra.filter(ImageFilter.GaussianBlur(8))
    im = im.convert("RGBA")
    im.alpha_composite(sombra, (x + 6, y + 8))
    im.alpha_composite(camada, (x, y))
    return im.convert("RGB")


for nome, texto in (("A-rico", "RICO?"), ("B-roma", "ROMA?")):
    im = palavra(base(), texto, 250, 1.15, 10, 0)
    im.save(f"miniatura/miniatura-{nome}.jpg", quality=92)
    im.resize((320, 180), Image.LANCZOS).save(f"miniatura/miniatura-{nome}-320.jpg", quality=90)
    print(nome, im.size)
