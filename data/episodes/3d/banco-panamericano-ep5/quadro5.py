"""Quadro 9:16 (1080x1920) do Ep. 5, com a zona segura do roteiro do dono.

Topo 0–14%: livre (barra do Instagram). HUD entre 14% e 20% (y 269 a 384). Ação entre 20% e 66%.
Margem direita (16%): nada além de x = 907. Legenda fixa entre 68% e 74% (y 1306 a 1421).
"""

from functools import lru_cache

from estudio import HERE
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
XR = 907  # limite direito (84% da largura)
HUD_Y0, HUD_Y1 = 270, 383  # 14% a 20%
CAP_Y0, CAP_Y1 = 1306, 1421  # 68% a 74%
GREEN, RED, YEL, ORG, WHITE, MUTED = "#3FE37F", "#FF4B4B", "#FFC93C", "#FF9E67", "#FFF4DE", "#9DB4B0"
GOLD = "#FFCC68"
OUTLINE = "#0E1E26"
DARK = (12, 26, 34, 222)
EP = {"verde": GREEN, "vermelho": RED, "amarelo": YEL, "laranja": ORG}


@lru_cache(maxsize=64)
def font(sz):
    return ImageFont.truetype(str(HERE / "arte" / "Lato-Heavy.ttf"), sz)


# (rótulo esquerdo, texto, cor) e (rótulo direito, texto, cor) por plano; funções de p quando o estado muda.
def _hud(shot, p):
    L, R = "VALOR NO BALANÇO", "ROMBO REAL"
    t = {
        "pista": (("CHEIO", "verde") if p < 0.38 else ("RACHANDO", "vermelho"), ("R$ 4,3 BI", "vermelho")),
        "garantia": (("RACHADO", "vermelho"), ("R$ 4,3 BI", "vermelho")),
        "truque": (("INFLADO", "amarelo"), ("ESCONDIDO", "amarelo")),
        "socorro": (("RACHADO", "vermelho"), ("FGC ENTRA", "verde")),
        "banco": (("LUCRO NO PAPEL", "verde"), ("ESCONDIDO", "amarelo")),
        "carro": (("LUCRO NO PAPEL", "verde"), ("ESCONDIDO", "amarelo")),
        "carteiras": (("INFLADO", "verde"), ("ESCONDIDO", "amarelo")),
        "bolsa": (("INFLADO", "verde"), ("ESCONDIDO", "amarelo")),
        "bonus": (("INFLADO", "verde"), ("ESCONDIDO", "amarelo")),
        "raiox": (("DESCOBERTO", "laranja"), ("R$ 2,5 BI", "amarelo")),
        "rombo": (
            ("RACHADO", "vermelho"),
            ("R$ 2,5 BI", "amarelo") if p < 0.52 else ("R$ 4,3 BI", "vermelho"),
        ),
        "emprestimo": (
            ("REESTRUTURADO", "amarelo"),
            ("R$ 2,5 BI", "amarelo") if p < 0.6 else ("~R$ 4 BI", "verde"),
        ),
        "garantia2": (("REESTRUTURADO", "amarelo"), ("44 EMPRESAS", "amarelo")),
        "btg": (("VENDIDO", "amarelo"), ("R$ 450 MI", "verde")),
        "condenados": (("2018", "amarelo"), ("7 CONDENADOS", "vermelho")),
    }
    if shot in t:
        L2, R2 = {
            "emprestimo": ("SITUAÇÃO", "EMPRÉSTIMO DO FGC" if p < 0.6 else "DÍVIDA COM O FGC"),
            "garantia2": ("SITUAÇÃO", "GARANTIA"),
            "btg": ("SITUAÇÃO", "PAGO AO FGC"),
            "condenados": ("SITUAÇÃO", "JUSTIÇA FEDERAL"),
            "socorro": (L, "SOCORRO"),
        }.get(shot, (L, R))
        return (L2,) + t[shot][0], (R2,) + t[shot][1]
    return ("DÍVIDA COM O FGC, 2010–11",) + ("~R$ 4 BI", "verde"), ("FGC NO MASTER",) + (
        "~R$ 50 BI",
        "vermelho",
    )


IDENT = {
    "pista": "2010–2011",
    "garantia": "2010–2011",
    "truque": "2006–2010",
    "socorro": "2010–2011",
    "banco": "2006–2010",
    "carro": "EXEMPLO HIPOTÉTICO",
    "carteiras": "2006–2010",
    "bolsa": "2007 E 2009",
    "bonus": "2007–2010",
    "raiox": "2010",
    "rombo": "FEV/2011",
    "emprestimo": "2010–2011",
    "garantia2": "NOV/2010",
    "btg": "JAN/2011",
    "condenados": "FEV/2018",
}


def _chip(ov, text, x, y, size=26, bg=(14, 30, 38, 215), ink=WHITE):
    d = ImageDraw.Draw(ov)
    ft = font(size)
    tw = d.textlength(text, font=ft)
    d.rounded_rectangle((x, y, x + tw + 36, y + size + 22), radius=10, fill=bg)
    d.text((x + 18, y + (size + 22) / 2), text, font=ft, fill=ink, anchor="lm")


def _word_color(word, cue):
    k = word.upper().strip(".,:;!?")
    if k == "FGC":
        return GREEN
    if k in ("SBT",):
        return GOLD
    if k.startswith(("CONDEN",)) or "EX-DIRIGENTES" in k:
        return RED
    if k.startswith(("DUPLIC",)):
        return ORG
    if any(c.isdigit() for c in k) or k in ("BILHÕES", "MILHÕES", "R$", "R$\u00a0"):
        return RED if any(x in cue for x in ("4,3", "4 bilh", "50", "2,5")) else GOLD
    return WHITE


def _wrap(d, text, ft, width):
    lines = [""]
    for w in text.split(" "):
        cand = (lines[-1] + " " + w).strip()
        if d.textlength(cand, font=ft) > width and lines[-1]:
            lines.append(w)
        else:
            lines[-1] = cand
    return lines


def compose(stage, shot, p, cap, t):
    base = stage.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    left, right = _hud(shot, p)
    boxes = [(40, 468, left), (478, XR, right)]
    for x0, x1, (label, text, col) in boxes:
        c = EP[col]
        pulse = col == "vermelho" and int(t * 4) % 2 == 0
        d.rounded_rectangle(
            (x0, HUD_Y0, x1, HUD_Y1), radius=14, fill=DARK, outline=c, width=7 if pulse else 4
        )
        d.text(((x0 + x1) / 2, HUD_Y0 + 24), label, font=font(22), fill=MUTED, anchor="mm")
        size = 62
        while d.textlength(text, font=font(size)) > (x1 - x0) - 28:
            size -= 2
        d.text(((x0 + x1) / 2, HUD_Y0 + 71), text, font=font(size), fill=c, anchor="mm")
    ident = IDENT.get(shot)
    if shot in IDENT:
        label = ident if shot == "carro" else "DRAMATIZAÇÃO  ·  " + ident
        _chip(ov, label, 40, 398, 25)
    elif shot == "convite":
        _chip(ov, "SÉRIE: 5 ESCÂNDALOS", 40, 398, 25)
    else:
        _chip(ov, "COMPARAÇÃO: 2010 × 2025", 40, 398, 25)
    if cap:
        ft = font(56)
        cap = cap.replace("R$ ", "R$\u00a0")
        lines = _wrap(d, cap, ft, 860)[:2]
        n = len(lines)
        pitch = 62
        cy = (CAP_Y0 + CAP_Y1) / 2
        for i, ln in enumerate(lines):
            y = cy + (i - (n - 1) / 2) * pitch
            words = ln.split(" ")
            widths = [d.textlength(w, font=ft) for w in words]
            sp = d.textlength(" ", font=ft)
            x = (40 + XR) / 2 - (sum(widths) + sp * (len(words) - 1)) / 2
            for w, wd in zip(words, widths, strict=False):
                d.text(
                    (x, y),
                    w,
                    font=ft,
                    fill=_word_color(w, cap),
                    anchor="lm",
                    stroke_width=8,
                    stroke_fill=OUTLINE,
                )
                x += wd + sp
    return Image.alpha_composite(base, ov).convert("RGB")
