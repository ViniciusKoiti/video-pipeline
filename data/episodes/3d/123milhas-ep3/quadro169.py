"""Quadro 16:9 (1920x1080): animação em tela cheia, sem faixas superior e inferior.

Legenda e identificações ficam por cima da animação, com contorno (sem faixa de fundo).
A dramatização e os exemplos hipotéticos continuam identificados na tela.
"""

from edicao import GOLD, PAPER, PLAN, RED, font
from PIL import Image, ImageDraw

W, H = 1920, 1080
ORANGE = "#FF9E67"
HYPO = {"bolos", "farinha", "venda", "custo", "pilha"}
OUTLINE = "#0E1E26"


def _wrap(draw, text, ft, width):
    words, lines = text.split(" "), [""]
    for w in words:
        cand = (lines[-1] + " " + w).strip()
        if draw.textlength(cand, font=ft) > width and lines[-1]:
            lines.append(w)
        else:
            lines[-1] = cand
    return lines


def _color(word):
    key = word.upper().strip(".,:!?")
    if any(ch.isdigit() for ch in key) or key == "MIL":
        return GOLD
    if key in ("LINHA", "PROMO"):
        return ORANGE
    if key.startswith(("VOUCHER", "SUSPENS", "CANCELAD")):
        return RED
    return PAPER


def _chip(overlay, text, x, y, bg, ink, size, anchor_right=False):
    d = ImageDraw.Draw(overlay)
    ft = font(size)
    tw = d.textlength(text, font=ft)
    pad_x, h = 26, size + 26
    x0 = x - tw - 2 * pad_x if anchor_right else x
    d.rounded_rectangle((x0, y, x0 + tw + 2 * pad_x, y + h), radius=12, fill=bg)
    d.text((x0 + pad_x, y + h / 2), text, font=ft, fill=ink, anchor="lm")


def compose(stage, shot, cap, t):
    """stage: imagem RGB 1920x1080 do palco. Devolve o quadro final."""
    label, head, context, stat = PLAN[shot]
    base = stage.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ident = "DRAMATIZAÇÃO 3D" + ("  ·  EXEMPLO HIPOTÉTICO" if shot in HYPO else "")
    _chip(ov, ident, 48, 48, (14, 30, 38, 215), "#F4F1E8", 44)
    _chip(ov, stat, W - 48, 48, (36, 93, 99, 225), "#FFF4DE", 44, anchor_right=True)
    d = ImageDraw.Draw(ov)
    if cap:
        ft = font(92)
        lines = _wrap(d, cap.replace("R$ ", "R$\u00a0"), ft, 1700)[:2]
        top = H - 70 - len(lines) * 108
        for i, ln in enumerate(lines):
            words = ln.split(" ")
            widths = [d.textlength(w, font=ft) for w in words]
            space = d.textlength(" ", font=ft)
            x = (W - sum(widths) - space * (len(words) - 1)) / 2
            y = top + i * 108 + 54
            for w, wd in zip(words, widths, strict=False):
                d.text((x, y), w, font=ft, fill=_color(w), anchor="lm", stroke_width=8, stroke_fill=OUTLINE)
                x += wd + space
    return Image.alpha_composite(base, ov).convert("RGB")
