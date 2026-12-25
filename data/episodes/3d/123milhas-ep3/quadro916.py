"""Quadro 9:16 (1080x1920) para Shorts: animação em tela cheia, identificações no alto, legenda acima da área do rodapé do Shorts.

Sem faixas: legenda e identificação ficam sobre a animação, com contorno.
A dramatização e os exemplos hipotéticos continuam identificados na tela.
"""  # noqa: E501

from edicao import PLAN, font
from PIL import Image, ImageDraw
from quadro169 import HYPO, OUTLINE, _chip, _color, _wrap

W, H = 1080, 1920
# Área segura dos letreiros 3D: margem de 40 px dos lados e abaixo das duas tarjas do alto (a de baixo termina em y=286).  # noqa: E501
SAFE = (40, 300, W - 40, H)
CAPTION_TOP = 1230  # bloco da legenda começa aqui; o rodapé do Shorts cobre a parte de baixo.


def compose(stage, shot, cap, t):
    """stage: imagem RGB 1080x1920 do palco. Devolve o quadro final."""
    label, head, context, stat = PLAN[shot]
    base = stage.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ident = "DRAMATIZAÇÃO 3D" + ("  ·  EXEMPLO HIPOTÉTICO" if shot in HYPO else "")
    _chip(ov, ident, 48, 130, (14, 30, 38, 215), "#F4F1E8", 40)
    _chip(ov, stat, 48, 220, (36, 93, 99, 225), "#FFF4DE", 40)
    d = ImageDraw.Draw(ov)
    if cap:
        ft = font(84)
        lines = _wrap(d, cap.replace("R$ ", "R$\u00a0"), ft, 960)[:2]
        top = CAPTION_TOP
        for i, ln in enumerate(lines):
            words = ln.split(" ")
            widths = [d.textlength(w, font=ft) for w in words]
            space = d.textlength(" ", font=ft)
            x = (W - sum(widths) - space * (len(words) - 1)) / 2
            y = top + i * 104 + 52
            for w, wd in zip(words, widths, strict=False):
                d.text((x, y), w, font=ft, fill=_color(w), anchor="lm", stroke_width=8, stroke_fill=OUTLINE)
                x += wd + space
    return Image.alpha_composite(base, ov).convert("RGB")
