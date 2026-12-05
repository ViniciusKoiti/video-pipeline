"""Miniaturas do academia-dinheiro-pt e dos dois Shorts: fundo gerado no Gemini (só cenário, sem personagem nem texto),
a capivara recortada de um quadro do kit (motion-video 0.13.0, renderizada sobre magenta) e o texto em código.

Decisão do dono (2026-11-14): "Gemini só o fundo, capivara do kit". A capivara é a do vídeo, sem redesenho por IA.

Uso, da raiz do auto-play, com o Python que tem Pillow e numpy (ambiente do rembg):
    ~/.local/share/rembg-env/bin/python -I data/episodes/academia-dinheiro-pt/miniatura/compor-gemini.py
Entradas em data/cache/miniaturas-academia-2026-11-14/ (saida/bg-*.webp do Gemini, refs/kit-*.png do kit). Gera:
    academia-dinheiro-pt/miniatura/miniatura-G<variante>.jpg (1280x720, três textos) e a cópia de 320 px;
    academia-short-<nome>/miniatura/miniatura-gemini.jpg (1080x1920) e a cópia de 320 px.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[4]
CACHE = RAIZ / "data/cache/miniaturas-academia-2026-11-14"
EPISODIOS = RAIZ / "data/episodes"
FONTE = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BRANCO, MOSTARDA, PETROLEO = (255, 255, 255), (242, 179, 61), (20, 44, 54)
MAGENTA = np.array([255.0, 0.0, 255.0])

LONGO = {  # variante -> (linha de cima, linha de baixo em mostarda)
    "GA-paga-e-some": ("PAGA", "E SOME"),
    "GB-so-paga": ("SÓ", "PAGA?"),
    "GC-paga-sem-ir": ("PAGA", "SEM IR"),
}
SHORTS = {  # pasta -> (fundo, capivara, linha de cima, linha de baixo)
    "academia-short-custo-ida": ("bg-custo", "kit-custo", "QUANTO CUSTA", "CADA IDA?"),
    "academia-short-conselhos": ("bg-conselhos", "kit-conselhos", "VAI ASSINAR", "ACADEMIA?"),
}


def recorte(nome: str) -> Image.Image:
    """Capivara sem o magenta: alfa pela distância ao magenta e cor desfeita da mistura nas bordas."""
    rgb = np.asarray(Image.open(CACHE / "refs" / f"{nome}.png").convert("RGB")).astype(float)
    magenta = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]
    # Interior opaco (pelo, contorno e camisa ficam abaixo de 0; o vídeo do kit é yuv420 e varia uns pontos),
    # transparente no magenta (~253) e uma rampa só na borda misturada.
    alfa = np.clip((200.0 - magenta) / 140.0, 0.0, 1.0)
    cor = (rgb - (1.0 - alfa[..., None]) * MAGENTA) / np.maximum(alfa[..., None], 1e-3)
    rgba = np.dstack([np.clip(cor, 0, 255), alfa * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    img.putalpha(img.getchannel("A").filter(ImageFilter.MinFilter(3)))  # tira o fio de magenta da borda (1 px)
    return img.crop(img.getbbox())


def fundo_gemini(nome: str) -> Image.Image:
    """O arquivo que o Gemini devolveu (webp ou png, conforme a conversa)."""
    return Image.open(next((CACHE / "saida").glob(f"{nome}.*")))


def cobrir(img: Image.Image, w: int, h: int) -> Image.Image:
    escala = max(w / img.width, h / img.height)
    img = img.convert("RGB").resize((round(img.width * escala), round(img.height * escala)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def escurecer(img: Image.Image, faixa: tuple[int, int, int, int], forca: int) -> Image.Image:
    """Véu escuro suave atrás do texto, para ler na lista do YouTube."""
    veu = Image.new("L", img.size, 0)
    ImageDraw.Draw(veu).rectangle(faixa, fill=forca)
    veu = veu.filter(ImageFilter.GaussianBlur(min(img.size) // 8))
    escuro = Image.new("RGB", img.size, PETROLEO)
    return Image.composite(escuro, img, veu)


def fonte_que_cabe(linhas: tuple[str, str], largura: int, maior: int) -> ImageFont.FreeTypeFont:
    tam = maior
    while tam > 60:
        f = ImageFont.truetype(FONTE, tam)
        if max(f.getlength(t) for t in linhas) <= largura:
            return f
        tam -= 4
    return ImageFont.truetype(FONTE, tam)


def texto(img: Image.Image, linhas: tuple[str, str], x: int, y: int, largura: int, maior: int, centro: bool) -> None:
    f = fonte_que_cabe(linhas, largura, maior)
    altura = int(f.size * 1.02)
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sombra)
    for i, t in enumerate(linhas):
        tx = x + (largura - f.getlength(t)) / 2 if centro else x
        d.text((tx + 8, y + i * altura + 10), t, font=f, fill=(0, 0, 0, 150))
    img.paste(sombra.filter(ImageFilter.GaussianBlur(10)), (0, 0), sombra.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    contorno = max(6, f.size // 22)
    for i, (t, cor) in enumerate(zip(linhas, (BRANCO, MOSTARDA))):
        tx = x + (largura - f.getlength(t)) / 2 if centro else x
        d.text((tx, y + i * altura), t, font=f, fill=cor, stroke_width=contorno, stroke_fill=PETROLEO)


def salvar(img: Image.Image, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, quality=90)
    img.resize((320, round(320 * img.height / img.width)), Image.LANCZOS).save(
        destino.with_name(destino.stem + "-320.jpg"), quality=88)
    print(destino.relative_to(RAIZ))


def longo() -> None:
    w, h = 1280, 720
    fundo = escurecer(cobrir(fundo_gemini("bg-longo"), w, h), (0, 0, w // 2, h), 150)
    capi = recorte("kit-longo")
    capi = capi.resize((round(capi.width * h * 0.98 / capi.height), round(h * 0.98)), Image.LANCZOS)
    for variante, linhas in LONGO.items():
        img = fundo.copy()
        img.paste(capi, (w - capi.width - 10, h - capi.height), capi)
        texto(img, linhas, 56, 150, 700, 260, centro=False)
        salvar(img, EPISODIOS / "academia-dinheiro-pt/miniatura" / f"miniatura-{variante}.jpg")


def shorts() -> None:
    w, h = 1080, 1920
    for pasta, (bg, kit, cima, baixo) in SHORTS.items():
        img = escurecer(cobrir(fundo_gemini(bg), w, h), (0, 0, w, h // 3), 140)
        capi = recorte(kit)
        alto = round(h * 0.52)
        capi = capi.resize((round(capi.width * alto / capi.height), alto), Image.LANCZOS)
        if capi.width > w:
            capi = capi.crop(((capi.width - w) // 2, 0, (capi.width + w) // 2, capi.height))
        img.paste(capi, ((w - capi.width) // 2, h - capi.height), capi)
        texto(img, (cima, baixo), 60, 260, w - 120, 200, centro=True)
        salvar(img, EPISODIOS / pasta / "miniatura/miniatura-gemini.jpg")


if __name__ == "__main__":
    longo()
    shorts()
