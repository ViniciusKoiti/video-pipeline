"""Cartelas e composição editorial em resolução nativa vertical."""

import bisect
import json
from functools import lru_cache

from estudio import HERE
from PIL import Image, ImageDraw, ImageFont

PAPER = "#F4F1E8"
INK = "#17333E"
MUTED = "#93AFAC"
GOLD = "#FFCC68"
RED = "#FC8A77"
TEAL = "#6DD2C5"
PLAN = {
    "pista": (
        "123 MILHAS",
        "O embarque que sumiu",
        "LINHA PROMO  /  CREDORES E DÍVIDA",
        "MAIS DE 700 MIL CREDORES",
    ),
    "grade": ("LINHA PROMO", "Pagou. E o bilhete?", "EMBARQUE  /  DRAMATIZAÇÃO 3D", "EMISSÃO SUSPENSA"),
    "lista": (
        "DÍVIDA DECLARADA",
        "R$ 2,3 bilhões",
        "PROCESSO DE RECUPERAÇÃO  /  VALOR DO PEDIDO",
        "DÍVIDA, NÃO CAIXA",
    ),
    "balcao": ("ANTES DA PROMO", "Milhas paradas", "MODELO INICIAL  /  COMO FUNCIONAVA", "INTERMEDIAÇÃO"),
    "milhas": (
        "HOTMILHAS",
        "Da milha ao bilhete",
        "MODELO INICIAL  /  COMO FUNCIONAVA",
        "EMISSÃO COM MILHAS",
    ),
    "promo": (
        "LINHA PROMO",
        "A ordem mudou",
        "PRODUTO  /  ATÉ 50% OFF DIVULGADO PELA EMPRESA",
        "PAGAMENTO ANTECIPADO",
    ),
    "emissao": ("LINHA PROMO", "Emissão futura", "PRODUTO  /  DATAS FLEXÍVEIS", "BILHETE A EMITIR"),
    "bolos": (
        "O CONFEITEIRO",
        "1.000 bolos vendidos",
        "ANALOGIA  /  EXEMPLO HIPOTÉTICO",
        "PELA METADE DO PREÇO",
    ),
    "farinha": (
        "O CONFEITEIRO",
        "E se a farinha subir?",
        "ANALOGIA  /  EXEMPLO HIPOTÉTICO",
        "CUSTO EM ABERTO",
    ),
    "tarifa": (
        "VERSÃO DA EMPRESA",
        "Voos mais caros",
        "TARIFAS  /  SEGUNDO A 123 MILHAS",
        "DEMANDA POR VOOS",
    ),
    "venda": (
        "EXEMPLO HIPOTÉTICO",
        "Venda por R$ 500",
        "CONTA ILUSTRATIVA  /  POR ASSENTO",
        "PREÇO COMBINADO",
    ),
    "custo": (
        "EXEMPLO HIPOTÉTICO",
        "Faltam R$ 700",
        "CONTA ILUSTRATIVA  /  POR ASSENTO",
        "R$ 1.200 − R$ 500",
    ),
    "publicidade": (
        "PROPAGANDA",
        "Na TV e na internet",
        "PUBLICIDADE DA EMPRESA  /  SEM ESCALA",
        "MARKETING PESADO",
    ),
    "pedidos": ("LINHA PROMO", "Vendendo mais", "ALEGAÇÃO DA PROMOTORIA  /  MP-MG", "VENDA JÁ INVIÁVEL"),
    "pilha": (
        "HIPÓTESE",
        "Bola de neve",
        "SE A CONTA DEPENDIA DE GENTE NOVA  /  DRAMATIZAÇÃO",
        "EXEMPLO HIPOTÉTICO",
    ),
    "calendario": (
        "AGOSTO DE 2023",
        "A conta não fecha",
        "LINHA PROMO  /  DRAMATIZAÇÃO",
        "DIA 18: SUSPENSÃO",
    ),
    "suspensao": (
        "LINHA PROMO",
        "Setembro a dezembro",
        "EMBARQUES DE 2023  /  COMUNICADO DA EMPRESA",
        "PASSAGENS JÁ EMITIDAS VALEM",
    ),
    "voucher": (
        "VOUCHERS",
        "Só no próprio site",
        "OFERTA DA EMPRESA  /  SENACON",
        "CLIENTE PODE PEDIR DINHEIRO",
    ),
    "recuperacao": (
        "11 DIAS DEPOIS",
        "R$ 2,3 bilhões",
        "DÍVIDA DECLARADA  /  PEDIDO DE RECUPERAÇÃO",
        "123 MILHAS + 3 EMPRESAS DO GRUPO",
    ),
    "posicao": (
        "A DEFESA",
        "Juros e tarifas",
        "POSIÇÃO DA EMPRESA  /  MP-MG DENUNCIOU 5 SÓCIOS",
        "EMPRESA NEGA CRIMES E MÁ-FÉ",
    ),
    "risco": ("NO SEU BOLSO", "O risco do desconto", "ENCERRAMENTO  /  DRAMATIZAÇÃO 3D", "DESCONTO = RISCO"),
    "virada": (
        "O FARAÓ DOS BITCOINS",
        "A promessa de 10%",
        "PRÓXIMO EPISÓDIO  /  PROMESSA DE 10% AO MÊS",
        "EP. 4  •  AMANHÃ",
    ),
}


@lru_cache(maxsize=96)
def font(sz, bold=True):
    return ImageFont.truetype(str(HERE / "arte" / ("Lato-Heavy.ttf" if bold else "Lato-Regular.ttf")), sz)


def fit(d, txt, size, width):
    while d.textlength(txt, font=font(size)) > width:
        size -= 1
    return font(size)


def center(d, x, y, text, ft, color):
    d.text((x, y), text, font=ft, fill=color, anchor="mm")


class Edit:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.shots = json.loads((HERE / "timeline.json").read_text())
        self.caps = json.loads((HERE / "legendas.json").read_text())
        self.sa = [q["start"] for q in self.shots]
        self.ca = [q["start"] for q in self.caps]

    def when(self, t):
        sh = self.shots[max(0, bisect.bisect_right(self.sa, t) - 1)]
        c = self.caps[max(0, bisect.bisect_right(self.ca, t) - 1)]
        return sh, c["text"] if c["start"] <= t < c["end"] else ""

    @lru_cache(maxsize=60)  # noqa: B019
    def card(self, k, cap, opening):
        label, head, context, stat = PLAN[k]
        im = Image.new("RGB", (1080, 1920), PAPER)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 1080, 432), fill=INK)
        d.rectangle((62, 83, 74, 117), fill=GOLD)
        d.text((91, 80), "CENA E CONCEITO", font=font(31), fill="#F4F1E8")
        d.text((997, 80), "ECONOMIA   /   EP. 03", font=font(27), fill="#BBD1C9", anchor="ra")
        d.line((62, 149, 997, 149), fill="#49616A", width=2)
        d.text((61, 191), label, font=fit(d, label, 37, 925), fill=GOLD)
        d.text((57, 250), head, font=fit(d, head, 90, 935), fill=PAPER, stroke_width=0)
        d.text((65, 374), context, font=fit(d, context, 24, 950), fill="#B8CAC5")
        d.text((65, 468), "DRAMATIZAÇÃO 3D", font=font(23), fill="#486862")
        # Tarja inferior no centro da zona segura, independente da legenda.
        f = fit(d, stat, 41 if opening else 29, 875)
        sw = d.textlength(stat, font=f) + 56
        d.rounded_rectangle(
            ((1080 - sw) / 2, 1248, (1080 + sw) / 2, 1323),
            radius=8,
            fill="#A83631" if opening or k in ("suspensao", "grade") else "#245D63",
        )
        center(d, 540, 1283, stat, f, "#FFF4DE")
        d.rectangle((0, 1374, 1080, 1920), fill=INK)
        for x in range(63, 1000, 24):
            d.line((x, 1407, x + 10, 1407), fill="#587179", width=2)
        # Legenda em duas linhas no máximo. Quantias nunca separam o símbolo do número.
        cap = cap.replace("R$ ", "R$\u00a0")
        ws = cap.split(" ")
        lines = [""]
        for w in ws:
            if d.textlength((lines[-1] + " " + w).strip(), font=font(58)) > 836 and lines[-1]:
                lines.append(w)
            else:
                lines[-1] = (lines[-1] + " " + w).strip()
        for i, ln in enumerate(lines):
            words = ln.split(" ")
            ww = [d.textlength(x, font=font(58)) for x in words]
            space = d.textlength(" ", font=font(58))
            x = (1080 - sum(ww) - space * (len(words) - 1)) / 2
            for j, w in enumerate(words):
                key = w.upper().strip(".,:!?")
                cc = (
                    GOLD
                    if any(ch.isdigit() for ch in key) or key == "MIL"
                    else (
                        "#FF9E67"
                        if key in ("LINHA", "PROMO")
                        else RED
                        if key.startswith(("VOUCHER", "SUSPENS", "CANCELAD"))
                        else PAPER
                    )
                )
                if k == "recuperacao" and ("2,3" in key or key == "BILHÕES"):
                    cc = RED
                d.text((x, 1519 + (i - (len(lines) - 1) / 2) * 73), w, font=font(58), fill=cc, anchor="lm")
                x += ww[j] + space
        return im if self.w == 1080 else im.resize((self.w, self.h), Image.Resampling.LANCZOS)

    def compose(self, stage, shot, cap, t):
        im = self.card(shot, cap, t < 3).copy()
        w = self.w
        h = round(w * 738 / 1080)
        y = round(w * 510 / 1080)
        im.paste(stage.resize((w, h), Image.Resampling.LANCZOS), (0, y))
        return im
