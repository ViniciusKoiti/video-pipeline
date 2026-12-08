"""Miniatura do cem-reais-dinheiro-pt: quadro do kit (cesta cheia de 1994, a nota de R$ 100 e a cesta quase vazia de
hoje, a capivara surpresa à direita apontando a vazia) e até três palavras no alto do quadro, em duas linhas, no
padrão da miniatura do academia-dinheiro-pt (branco em cima, mostarda embaixo, contorno petróleo). 1280x720, Pillow.

A base sai de `kit/lotes/miniatura/content.json` (motion-video, peças do kit, ativo `Original`), quadro final do
render. Uso, da pasta do episódio, com o Python que tem Pillow (ambiente do rembg):
    ~/.local/share/rembg-env/bin/python -I miniatura/compor.py
Gera miniatura/miniatura-<variante>.jpg e a cópia de 320 px de cada uma, para conferir a leitura na lista.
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
    "A-100-em-1994": ("R$ 100", "EM 1994"),
    "B-1994-x-hoje": ("1994", "× HOJE"),
    "C-100-so-isso": ("R$ 100", "SÓ ISSO?"),
}
MARGEM_X, TOPO, LARGURA_MAX, ALTURA_MAX = 168, 58, 760, 222  # o alto livre do quadro, antes das cestas


def fonte_que_cabe(textos: tuple[str, str]) -> ImageFont.FreeTypeFont:
    tam = 200
    while tam > 60:
        fonte = ImageFont.truetype(FONTE, tam)
        largo = all(fonte.getbbox(t)[2] - fonte.getbbox(t)[0] <= LARGURA_MAX for t in textos)
        if largo and 2 * fonte.getbbox("ÁG")[3] * 0.92 <= ALTURA_MAX:
            return fonte
        tam -= 4
    return ImageFont.truetype(FONTE, tam)


def escrever(img: Image.Image, textos: tuple[str, str]) -> Image.Image:
    fonte = fonte_que_cabe(textos)
    altura = fonte.getbbox("ÁG")[3]
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    texto = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(sombra), ImageDraw.Draw(texto)
    for i, (linha, cor) in enumerate(zip(textos, (BRANCO, MOSTARDA), strict=True)):
        y = TOPO + i * int(altura * 0.92)
        ds.text((MARGEM_X + 8, y + 10), linha, font=fonte, fill=(0, 0, 0, 140), stroke_width=14,
                stroke_fill=(0, 0, 0, 140))
        dt.text((MARGEM_X, y), linha, font=fonte, fill=cor, stroke_width=14, stroke_fill=PETROLEO)
    sombra = sombra.filter(ImageFilter.GaussianBlur(9))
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
