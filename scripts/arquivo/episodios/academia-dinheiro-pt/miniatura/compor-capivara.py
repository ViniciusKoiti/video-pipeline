"""Miniatura do academia-dinheiro-pt: quadro do kit (capivara desconfiada à direita, salão vazio desfocado) e até três
palavras grandes à esquerda, em duas linhas (script avulso, 1280x720, Pillow).

Uso, da pasta do episódio, com o Python que tem Pillow (ambiente do rembg):
    ~/.local/share/rembg-env/bin/python -I miniatura/compor-capivara.py
Gera miniatura/miniatura-<variante>.jpg e a cópia de 320 px de cada uma, para conferir a leitura na lista do YouTube.
A base sai de capivara/content-miniatura.json (motion-video), quadro em 0,6 s.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
PASTA = Path("miniatura")
BASE = PASTA / "base-capivara.png"
FONTE = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BRANCO, MOSTARDA, PETROLEO = (255, 255, 255), (232, 178, 58), (24, 52, 62)
# variante -> (linha de cima, linha de baixo); a de baixo vai em mostarda
VARIANTES = {
    "A-paga-e-some": ("PAGA", "E SOME"),
    "B-so-paga": ("SÓ", "PAGA?"),
    "C-paga-sem-ir": ("PAGA", "SEM IR"),
}
MARGEM_X, LARGURA_MAX = 56, 700


def fonte_que_cabe(textos: tuple[str, str]) -> ImageFont.FreeTypeFont:
    tam = 260
    while tam > 80:
        fonte = ImageFont.truetype(FONTE, tam)
        if all(fonte.getbbox(t)[2] - fonte.getbbox(t)[0] <= LARGURA_MAX for t in textos):
            return fonte
        tam -= 6
    return ImageFont.truetype(FONTE, tam)


def escrever(img: Image.Image, textos: tuple[str, str]) -> Image.Image:
    fonte = fonte_que_cabe(textos)
    altura = fonte.getbbox("ÁG")[3]
    topo = (H - 2 * altura) // 2 - 10
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    texto = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(sombra), ImageDraw.Draw(texto)
    for i, (linha, cor) in enumerate(zip(textos, (BRANCO, MOSTARDA), strict=True)):
        y = topo + i * int(altura * 0.98)
        ds.text((MARGEM_X + 10, y + 12), linha, font=fonte, fill=(0, 0, 0, 150), stroke_width=16,
                stroke_fill=(0, 0, 0, 150))
        dt.text((MARGEM_X, y), linha, font=fonte, fill=cor, stroke_width=16, stroke_fill=PETROLEO)
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    return Image.alpha_composite(Image.alpha_composite(img.convert("RGBA"), sombra), texto).convert("RGB")


def main() -> None:
    base = Image.open(BASE).convert("RGB").resize((W, H), Image.LANCZOS)
    for nome, textos in VARIANTES.items():
        final = escrever(base, textos)
        final.save(PASTA / f"miniatura-{nome}.jpg", quality=92)
        final.resize((320, 180), Image.LANCZOS).save(PASTA / f"miniatura-{nome}-320.jpg", quality=92)
        print(nome)


if __name__ == "__main__":
    main()
