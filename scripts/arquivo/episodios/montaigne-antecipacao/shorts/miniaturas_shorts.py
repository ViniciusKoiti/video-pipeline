"""Miniaturas 9:16 (1080 × 1920) dos dois Shorts, no padrão da capa do longo (miniatura A: retrato colorido sobre o
luar de van der Neer, palavra larga em Inter Display Black). Duas versões por Short: A (luar) e B (fundo escuro).

Ativos: recorte-retrato.png (retrato PD, gate 3) e commons-05-aert-van-der-neer (PD, gate 3). Sem ativo novo.
Rodar da raiz: python3 data/episodes/montaigne-antecipacao/shorts/miniaturas_shorts.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

EP = Path(__file__).resolve().parent.parent
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
OURO = (232, 186, 102)
W, H = 1080, 1920

SHORTS = {
    1: {"linhas": [("NUNCA", OURO), ("DISSE", (255, 255, 255))], "menor": "ESSA FRASE?"},
    2: {"linhas": [("91%", OURO), ("NUNCA", (255, 255, 255)), ("CHEGOU", (255, 255, 255))], "menor": None},
}


def fundo(tipo: str) -> Image.Image:
    if tipo == "escuro":
        img = Image.new("RGB", (W, H), (16, 13, 18))
    else:
        src = Image.open(EP / "assets" / "commons-05-aert-van-der-neer.jpg").convert("RGB")
        esc = max(W / src.width, H / src.height)
        src = src.resize((round(src.width * esc), round(src.height * esc)), Image.LANCZOS)
        x = (src.width - W) // 2
        img = src.crop((x, 0, x + W, H))
        img = ImageEnhance.Brightness(img).enhance(0.55)
    # vinheta
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(img, Image.new("RGB", (W, H), (6, 5, 8)), v)


def texto(d: ImageDraw.ImageDraw, linha: str, y: int, cor: tuple, alvo: int = 980, maximo: int = 300) -> int:
    tam = maximo
    while True:
        f = ImageFont.truetype(BLACK, tam)
        larg = d.textlength(linha, font=f) * 1.18
        if larg <= alvo:
            break
        tam -= 4
    camada = Image.new("RGBA", (round(larg / 1.18) + 40, round(tam * 1.3)), (0, 0, 0, 0))
    ImageDraw.Draw(camada).text((20, 0), linha, font=f, fill=cor + (255,), stroke_width=8, stroke_fill=(0, 0, 0, 255))
    camada = camada.resize((round(camada.width * 1.18), camada.height), Image.LANCZOS)
    return camada, tam


def compor(n: int, tipo: str, destino: Path) -> None:
    cfg = SHORTS[n]
    img = fundo(tipo).convert("RGBA")
    # retrato embaixo
    ret = Image.open(EP / "miniatura" / "recorte-retrato.png").convert("RGBA")
    h = 1150
    ret = ret.resize((round(ret.width * h / ret.height), h), Image.LANCZOS)
    img.alpha_composite(ret, (W - ret.width, H - h))  # rente à direita: o recorte tem borda reta ali
    d = ImageDraw.Draw(img)
    y = 110
    for linha, cor in cfg["linhas"]:
        camada, tam = texto(d, linha, y, cor)
        img.alpha_composite(camada, ((W - camada.width) // 2, y))
        y += round(tam * 1.02)
    if cfg["menor"]:
        camada, tam = texto(d, cfg["menor"], y, (255, 255, 255), alvo=760, maximo=120)
        img.alpha_composite(camada, ((W - camada.width) // 2, y + 10))
    img = img.convert("RGB")
    img.save(destino, quality=92)
    img.resize((180, 320), Image.LANCZOS).save(destino.with_name(destino.stem + "-320.jpg"), quality=90)


if __name__ == "__main__":
    for n in SHORTS:
        pasta = EP.parent / f"montaigne-antecipacao-short-{n}" / "miniatura"
        pasta.mkdir(exist_ok=True)
        for letra, tipo in (("a", "luar"), ("b", "escuro")):
            alvo = pasta / f"miniatura-{letra}-{tipo}.jpg"
            compor(n, tipo, alvo)
            print(alvo)
