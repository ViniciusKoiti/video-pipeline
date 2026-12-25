"""Planos 3D dos blocos 2 a 5 (t >= 15 s), no mesmo palco isométrico do bloco 1.

Cada plano recebe u = segundos desde o início do plano e d = duração do plano.
Adereços em voxel (box, cyl, oct, cone) e elenco MPFB das peças em arte/*.npz.
"""

from math import pi, sin

from aeroporto import GOLD, NAVY, RED, TEAL, WHITE, case, crowd, jet, pad
from estudio import clamp, smooth

CREAM = "E9E1CC"
WOOD = "C9B48A"
YELLOW = "F3D16A"
COIN = "F5B644"
GREY = "B9C4C2"
INK = "17333E"


def camera(s, u=0, d=1, target=(0, 0, 0.7), radius=8.6):
    s.camera(target, radius, 0.46, 0.48)


def balcao(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (0, -0.6, 0.45), (2.8, 0.75, 0.9), CREAM)
    s.obj("box", (0, -0.6, 0.93), (3.0, 0.85, 0.07), WOOD)
    # 16:9: no close do vendedor (2,8 a 4,6 s) o letreiro sobe acima da cabeça, para aparecer inteiro
    s.sign("123 MILHAS", (-0.35, 0.9, 1.78) if 2.8 <= u <= 4.7 else (0, -0.96, 1.85), 2.6, 0.55, TEAL)
    s.actor("vendedor", (0, 0.25, 0.025), 1.0, pi, 0, 0, (0.91, 1, 0.85))
    s.actor("viajante", (-1.5, -1.4, 0.025), 0.85, 0.3, 0, 0, (1, 0.78, 0.66))
    k = smooth(u / 1.6)
    s.obj("box", (-1.5 + 1.5 * k, -1.2 + 0.9 * k, 0.95 + 0.35 * sin(pi * k)), (0.35, 0.02, 0.22), YELLOW)
    for j in range(3):
        s.obj(
            "cyl",
            (0.45, -0.3, 0.97 + 0.09 * j * smooth((u - 1.7 - 0.15 * j) / 0.5)),
            (0.16, 0.16, 0.04),
            COIN,
        )
    if u > 2.2:
        s.obj("box", (-0.45, 0.25, 1.02), (0.34, 0.02, 0.2), WHITE)


def milhas(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (-2.0, -0.4, 0.35), (1.2, 1.2, 0.7), "DDE7E3")
    s.obj("box", (0.0, -0.4, 0.6), (1.6, 1.0, 1.2), TEAL)
    s.sign("HOTMILHAS", (0, -0.94, 1.3), 1.5, 0.38, TEAL)
    s.obj("box", (1.8, -0.4, 0.45), (1.2, 1.0, 0.9), CREAM)
    s.sign("PASSAGENS", (1.8, -0.92, 1.05), 1.3, 0.32, "142D3A")
    for i in range(4):
        q = clamp((u - 0.35 * i) / 1.6)
        p = smooth(q)
        s.obj(
            "box",
            (-2.0 + 3.9 * p, -0.4 + 0.05 * sin(pi * p), 0.95 + 0.3 * sin(pi * p)),
            (0.35, 0.02, 0.22),
            YELLOW,
        )
    s.actor("viajante", (-2.4, -1.5, 0.025), 0.85, 0.3, sin(u * 5) * 0.5, 0, (0.91, 1, 0.85))


def promo(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (0, -0.5, 0.4), (2.6, 0.9, 0.8), CREAM)
    press = 0 if not (1.0 < u < 1.9) else sin(pi * (u - 1.0) / 0.9) * 0.08
    s.obj("box", (0, -0.55, 0.85 - press), (0.9, 0.7, 0.18), ORANGE_BTN)
    s.sign("LINHA PROMO", (0, -0.95, 1.6), 2.4, 0.5, "142D3A", "FFCC68")
    s.sign("ATÉ 50% OFF", (0, -1.0, 1.1), 1.8, 0.32, ORANGE_BTN, "17333E")
    s.actor("vendedor", (0.9, 0.35, 0.025), 1.0, -0.6 + pi, 0, 0, (0.91, 1, 0.85))
    s.actor("viajante", (-1.6, -1.5, 0.025), 0.85, 0.3, 0, 0, (0.87, 0.89, 1))


ORANGE_BTN = "EF7B3B"


def emissao(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (0, -0.2, 0.3), (2.4, 0.9, 0.6), CREAM)
    for i in range(5):
        s.obj("box", (-0.8 + 0.4 * i, -0.2, 0.65 + 0.01 * i), (0.36, 0.02, 0.22), YELLOW)
    s.sign("A EMITIR", (0, -0.8, 1.25), 1.6, 0.4, "142D3A", "FFCC68")
    s.obj("cyl", (1.7, -0.4, 0.9), (0.5, 0.5, 0.06), WHITE)
    s.obj("box", (1.7, -0.4, 0.95), (0.04, 0.04, 0.36), INK, (0, 0, u * 0.8))
    s.obj("box", (1.7, -0.4, 0.95), (0.04, 0.04, 0.24), INK, (0, 0, u * 0.8 + pi / 2))
    s.actor("viajante", (-1.5, -1.4, 0.025), 0.85, 0.3, 0, 0, (1, 0.78, 0.66))


def bolos(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (-0.4, -0.2, 0.4), (2.0, 0.9, 0.8), WOOD)
    for i in range(3):
        s.obj("cyl", (-1.0 + 0.5 * i, -0.25, 0.9), (0.28, 0.28, 0.18), "F0D9C0")
    stack = int(4 + 9 * smooth(u / d))
    for i in range(stack):
        x = 1.2 + (i % 4) * 0.22
        y = -0.35 + (i // 4) * 0.22
        s.obj("cyl", (x, y, 0.05 + 0.07 * (i // 4)), (0.17, 0.17, 0.05), COIN)
    s.actor("confeiteiro", (-0.4, -1.2, 0.025), 1.0, 0.4, sin(u * 3) * 0.05, 0, (1, 1, 1))
    grow = 0.7 + 0.9 * smooth(u / d)
    s.obj("box", (0.6, 0.25, 1.4 + 0.2 * smooth(u / d)), (0.9, 0.6, 0.9), CREAM)
    s.sign(
        "PREÇO DO ASSENTO", (0.6, 0.15, 1.4 + 0.2 * smooth(u / d)), 1.1 * grow, 0.4 * grow, "C9463C", "FFF7E4"
    )


def farinha(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (-0.4, -0.2, 0.4), (2.0, 0.9, 0.8), WOOD)
    s.actor("confeiteiro", (-0.4, -1.2, 0.025), 1.0, 0.4, 0, 0, (1, 1, 1))
    s.obj("box", (1.1, 0.05, 0.5 + 0.15 * smooth(u / d)), (0.7, 0.6, 1.0), "FFFFFF")
    s.sign("FARINHA", (1.1, -0.27, 0.85 + 0.15 * smooth(u / d)), 0.9, 0.3, "142D3A", "FFCC68")
    s.sign("SUBIU?", (-0.9, -0.9, 1.95), 1.0, 0.36, RED, "FFF7E4")


def tarifa(s, u, d):
    pad(s, top="A6BFBD")
    heights = [0.5, 0.8, 1.1, 1.4, 1.8]
    for i, h in enumerate(heights):
        grow = h * smooth((u - 0.25 * i) / 1.2)
        s.obj(
            "box", (-1.6 + 0.8 * i, 0.4, grow / 2 + 0.02), (0.5, 0.6, max(grow, 0.02)), TEAL if i < 4 else RED
        )
    s.sign("TARIFA ALTA", (0, -0.6, 2.1), 2.4, 0.5, "142D3A", "FFCC68")
    s.actor("viajante", (-1.6, -1.4, 0.025), 0.9, 0.3, sin(u * 4) * 0.4, 0, (0.87, 0.89, 1))


def venda(s, u, d):
    pad(s, top="A6BFBD")
    s.actor("vendedor", (0, -0.6, 0.025), 1.1, 0.2, 0, 0.3, (0.91, 1, 0.85))
    s.obj("box", (0.4, -1.0, 1.0), (0.8, 0.34, 0.4), "C9E4C5")
    s.sign("R$ 500", (0.4, -1.2, 1.0), 0.8, 0.25, "C9E4C5", "17333E")


def custo(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (0, 0.6, 1.0), (3.0, 0.2, 2.0), CREAM)
    s.obj("box", (0, -0.2, 0.3), (2.0, 0.6, 0.6), WOOD)
    price = "R$ 500" if u < 1.4 else ("R$ 700" if u < 2.6 else "R$ 1.200")
    s.sign(price, (0, -0.5, 1.05), 1.8, 0.6, "142D3A", "FFCC68")
    s.actor("viajante", (-1.4, -1.4, 0.025), 0.85, 0.3, sin(u * 4) * 0.3, 0, (0.87, 0.89, 1))
    s.actor("vendedor", (1.3, -1.0, 0.025), 1.0, -0.5, 0, 0, (0.91, 1, 0.85))


def publicidade(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (-1.2, 0.8, 1.1), (1.6, 0.5, 0.9), CREAM)
    s.sign("LINHA PROMO", (-1.2, 0.54, 1.1), 1.4, 0.34, "EF7B3B", "17333E")
    s.obj("box", (1.2, 0.8, 1.1), (1.6, 0.5, 0.9), CREAM)
    s.sign("MARKETING", (1.2, 0.54, 1.1), 1.4, 0.34, "142D3A", "FFCC68")
    for i in range(3):
        s.obj("cone", (-0.9 + 0.9 * i, -0.6, 1.6), (0.22, 0.22, 0.6), COIN, (0, 0, pi / 2 * 0))
    for i in range(4):
        p = smooth((u * 1.2 + i * 0.25) % 1.0)
        s.obj("cyl", (-1.6 + 0.5 * i, -1.1 + 0.8 * p, 0.3 + 1.2 * p), (0.16, 0.16, 0.04), COIN)
    s.actor("viajante", (-1.6, -1.6, 0.025), 0.85, 0.3, sin(u * 5) * 0.5, 0, (1, 0.78, 0.66))
    s.actor("viajante", (0.6, -1.6, 0.025), 0.85, 0.3, sin(u * 5 + 1) * 0.5, 0, (0.91, 1, 0.85))


def pedidos(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (1.8, 0.2, 1.0), (1.0, 3.0, 2.0), CREAM)
    count = 3 + int(9 * smooth(u / d))
    for i in range(count):
        x = -1.5 + (i % 3) * 0.5
        y = -0.8 + (i // 3) * 0.25
        z = 0.15 + 0.07 * (i // 3)
        s.obj("box", (x, y, z), (0.38, 0.02, 0.22), YELLOW)
    s.sign("PEDIDOS PENDENTES", (0, -1.3, 1.6), 2.6, 0.42, "142D3A", "FFCC68")
    s.actor("viajante", (-0.3, -2.0, 0.025), 0.85, 0.3, sin(u * 5) * 0.5, 0, (1, 0.78, 0.66))


def pilha(s, u, d):
    pad(s, top="A6BFBD")
    roll = smooth(u / d)
    s.obj("oct", (-0.2 + 1.8 * roll, 0.4, 0.9), (1.6, 1.6, 1.6), YELLOW, (roll * 2 * pi, 0, 0))
    s.sign("BOLA DE NEVE", (-0.2 + 1.8 * roll, 0.4, 1.8), 1.8, 0.38, "142D3A", "FFCC68")
    s.actor("viajante", (-2.0, -1.4, 0.025), 0.85, 0.3, 0, 0, (0.87, 0.89, 1))


def calendario(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (0, 0, 1.1), (2.2, 0.2, 2.0), "FFFFFF")
    s.obj("box", (0, -0.12, 2.05), (2.2, 0.05, 0.5), RED)
    s.sign("AGOSTO 2023", (0, -0.14, 1.35), 1.9, 0.42, "142D3A", "FFCC68")
    bar = smooth((u - 1.0) / 0.8)
    s.obj("box", (0, -0.18, 1.1 + 0.9 * bar), (2.3, 0.06, 0.14), RED)


def suspensao(s, u, d):
    pad(s, top="A6BFBD")
    for i, x in enumerate([-1.6, 0, 1.6]):
        size = 0.35 * (1 - smooth((u - 0.4 - 0.3 * i) / 1.6))
        if size > 0.02:
            jet(s, (x, 0.5 + 0.2 * i, 0.9 + 0.2 * i), size, -0.04)
    drop = smooth((u - 1.5) / 1.2)
    for i in range(3):
        case(s, -1.2 + i * 1.2, -1.2, 0.02, "D9723B", 0.83, 0)
    s.sign("HOTEL PAGO", (-0.3, -1.2, 0.6 + 0.8 * drop), 0.9, 0.3, "142D3A", "FFCC68")
    s.actor("vendedor", (1.5, -1.0, 0.025), 1.0, -0.5, 0, 0, (0.91, 1, 0.85))
    s.obj("box", (1.5, -1.5, 0.4), (0.3, 0.3, 0.7), RED, (0, 0, 0))


def voucher(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (1.8, 0.6, 1.0), (1.2, 1.2, 2.0), CREAM)
    s.sign("VOUCHERS", (1.8, 0.0, 1.5), 1.1, 0.3, "142D3A", "FFCC68")
    for i in range(4):
        p = smooth((u * 0.9 + i * 0.25) % 1.0)
        x = 1.2 - 2.6 * p
        y = 0.2 - 1.6 * p
        z = 1.2 - 0.4 * p + 0.25 * sin(pi * p)
        s.obj("box", (x, y, z), (0.7, 0.02, 0.45), GREY, (0, 0, i * 0.4))
    s.actor("viajante", (-1.5, -1.6, 0.025), 0.85, 0.3, 0, 0, (1, 0.78, 0.66))
    s.actor("viajante", (-0.4, -1.8, 0.025), 0.85, 0.3, 0, 0, (0.87, 0.89, 1))


def recuperacao(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (0, 0.2, 1.0), (2.6, 1.8, 2.0), CREAM)
    s.obj("box", (0, 0.2, 2.05), (2.8, 2.0, 0.12), WOOD)
    fall = smooth(u / 1.2)
    s.obj("box", (-1.8, -1.2, 0.4 + 1.6 * (1 - fall)), (1.3, 1.0, 0.8), RED)
    s.sign("R$ 2,3 BI", (-1.8, -1.7, 0.4 + 1.6 * (1 - fall)), 1.1, 0.34, RED, "FFF4DE")
    s.sign("RECUPERAÇÃO JUDICIAL", (0, 0.2, 3.0 - 1.8 * fall), 3.2, 0.5, "142D3A", "FFCC68")
    s.actor("viajante", (1.3, -1.5, 0.025), 0.85, 0.3, 0, 0, (0.87, 0.89, 1))


def posicao(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (1.8, -0.2, 0.5), (1.4, 1.0, 1.0), CREAM)
    s.sign("POSIÇÃO DA EMPRESA", (1.8, -0.7, 1.2), 1.6, 0.32, "142D3A", "FFCC68")
    crowd(s, u, leaving=True)


def risco(s, u, d):
    pad(s, top="A6BFBD")
    drop = smooth(u / 1.2)
    s.obj("box", (0, 0, 2.5 - 0.5 * drop), (2.6, 0.15, 0.9), COIN)
    s.sign("DESCONTO = RISCO", (0, -0.08, 2.5 - 0.5 * drop), 2.5, 0.6, COIN, INK)


def virada(s, u, d):
    pad(s, top="A6BFBD")
    s.obj("box", (0, 0, 0.25), (1.8, 1.8, 0.5), "C99B2F")
    s.obj("box", (0, 0, 1.2), (2.6, 2.2, 2.2), GOLD)
    s.sign("10% AO MÊS", (0, -1.12, 1.6), 2.0, 0.55, "1B1B1B", "FFE35A")
    land = smooth((u - 1.0) / 2.2)
    hy = 1.9  # noqa: F841
    s.obj("box", (1.2 - 1.2 * land, 0.6, 2.45 + 0.6 * (1 - land)), (0.9, 0.4, 0.3), NAVY)
    s.obj("box", (1.2 - 1.2 * land, 0.6, 2.75 + 0.6 * (1 - land)), (2.0, 0.05, 0.05), INK, (0, 0, u * 20))
    s.sign("EP. 4 — AMANHÃ", (0, -1.5, 0.6), 2.2, 0.42, RED, "FFF4DE")
    if u > d - 4:
        spin = smooth((u - (d - 4)) / 4)
        camera_angle = 0.46 + spin * pi / 2
        s.camera((0, 0, 0.7), 8.6, camera_angle, 0.48)


DISPATCH = {
    "balcao": balcao,
    "milhas": milhas,
    "promo": promo,
    "emissao": emissao,
    "bolos": bolos,
    "farinha": farinha,
    "tarifa": tarifa,
    "venda": venda,
    "custo": custo,
    "publicidade": publicidade,
    "pedidos": pedidos,
    "pilha": pilha,
    "calendario": calendario,
    "suspensao": suspensao,
    "voucher": voucher,
    "recuperacao": recuperacao,
    "posicao": posicao,
    "risco": risco,
    "virada": virada,
}


# Close-ups no rosto para passar o sentimento: (início, fim, posição do ator, escala) em segundos do plano.
FOCUS = {
    "balcao": [(1.0, 2.6, (-1.5, -1.4, 0.025), 0.85), (2.8, 4.6, (0, 0.25, 0.025), 1.0)],
    "milhas": [(2.0, 4.2, (-2.4, -1.5, 0.025), 0.85)],
    "promo": [(1.0, 2.3, (0.9, 0.35, 0.025), 1.0), (3.2, 5.4, (-1.6, -1.5, 0.025), 0.85)],
    "emissao": [(2.0, 4.4, (-1.5, -1.4, 0.025), 0.85)],
    "bolos": [(1.4, 3.2, (-0.4, -1.2, 0.025), 1.0), (3.6, 5.4, (-0.4, -1.2, 0.025), 1.0)],
    "farinha": [(1.0, 2.9, (-0.4, -1.2, 0.025), 1.0), (3.3, 5.6, (-0.4, -1.2, 0.025), 1.0)],
    "tarifa": [(2.0, 4.4, (-1.6, -1.4, 0.025), 0.9)],
    "venda": [(1.0, 3.4, (0, -0.6, 0.025), 1.1)],
    "custo": [(0.8, 2.4, (-1.4, -1.4, 0.025), 0.85)],
    "publicidade": [(1.5, 3.4, (-1.6, -1.6, 0.025), 0.85), (4.4, 6.6, (0.6, -1.6, 0.025), 0.85)],
    "pedidos": [(4.0, 7.0, (-0.3, -2.0, 0.025), 0.85)],
    "pilha": [(2.0, 5.2, (-2.0, -1.4, 0.025), 0.85)],
    "suspensao": [(1.0, 2.8, (1.5, -1.0, 0.025), 1.0)],
    "voucher": [(1.5, 3.4, (-1.5, -1.6, 0.025), 0.85), (4.0, 6.0, (-0.4, -1.8, 0.025), 0.85)],
    "recuperacao": [(1.5, 3.4, (1.3, -1.5, 0.025), 0.85)],
}
# Bloco 1 (tempo absoluto): o vendedor no momento da alavanca.
FOCUS_BLOCK1 = [(3.1, 4.9, (1.40, -0.87, 0.025), 1.06)]


def _close(stage, pos, scale):
    x, y, z = pos
    if pos == (
        0,
        0.25,
        0.025,
    ):  # close do vendedor no balcão: abre o quadro para mostrar o letreiro inteiro e a cabeça
        stage.camera((x, y, 1.65), 2.7 / getattr(stage, "zoom", 1.0), 0.46, 0.2)
        return
    # Altura dos olhos do modelo: ~1,6 m em escala 1. Raio 1,0 deixa adereços e letreiros no quadro.
    # Divide pelo zoom do palco: o close fica igual em 16:9 e 9:16 (o zoom do 9:16 não o aperta a mais).
    stage.camera((x, y, z + 1.55 * scale), 1.15 / getattr(stage, "zoom", 1.0), 0.46, 0.2)


def _backdrop(stage, x, y):
    # Parede atrás do ator no close, com a marca: o fundo deixa de ser bege liso.
    stage.obj("box", (x, y + 0.95, 1.05), (2.6, 0.08, 2.6), "9FC4C0")
    stage.sign("123 MILHAS", (x, y + 0.9, 1.6), 1.7, 0.42, TEAL)


def focus(stage, name, u):
    for u0, u1, pos, scale in FOCUS.get(name, []):
        if u0 <= u <= u1:
            _close(stage, pos, scale)
            return


def focus_block1(stage, t):
    for t0, t1, pos, scale in FOCUS_BLOCK1:
        if t0 <= t <= t1:
            _close(stage, pos, scale)
            return


# Expressão de cada personagem em cada plano, pela posição do ator: (posição, expressão). Vale o plano inteiro.  # noqa: E501
EXPR_SHOT = {
    "balcao": [((-1.5, -1.4, 0.025), "preocupado"), ((0, 0.25, 0.025), "feliz")],
    "milhas": [((-2.4, -1.5, 0.025), "feliz")],
    "promo": [((0.9, 0.35, 0.025), "serio"), ((-1.6, -1.5, 0.025), "feliz")],
    "emissao": [((-1.5, -1.4, 0.025), "preocupado")],
    "bolos": [((-0.4, -1.2, 0.025), "preocupado")],
    "farinha": [((-0.4, -1.2, 0.025), "surpresa")],
    "tarifa": [((-1.6, -1.4, 0.025), "triste")],
    "venda": [((0, -0.6, 0.025), "serio")],
    "custo": [((-1.4, -1.4, 0.025), "surpresa"), ((1.3, -1.0, 0.025), "preocupado")],
    "publicidade": [((-1.6, -1.6, 0.025), "feliz"), ((0.6, -1.6, 0.025), "serio")],
    "pedidos": [((-0.3, -2.0, 0.025), "preocupado")],
    "pilha": [((-2.0, -1.4, 0.025), "triste")],
    "suspensao": [((1.5, -1.0, 0.025), "raiva")],
    "voucher": [((-1.5, -1.6, 0.025), "raiva"), ((-0.4, -1.8, 0.025), "triste")],
    "recuperacao": [((1.3, -1.5, 0.025), "triste")],
}
# Bloco 1: o vendedor na alavanca, com expressão séria.
FACE_BLOCK1 = [((1.40, -0.87, 0.025), "serio")]


def face_block1(stage):
    stage.face_map = FACE_BLOCK1


def draw(stage, t, shot, ed):
    # Entre o fim do bloco 1 e o início do balcão, a linha do tempo ainda devolve o último plano do bloco 1.
    fn = DISPATCH.get(shot["shot"], balcao)
    u = max(0.0, t - shot["start"])
    d = max(shot["end"] - shot["start"], 1e-6)
    camera(stage, u, d)
    stage.face_map = EXPR_SHOT.get(shot["shot"], [])
    fn(stage, u, d)
    focus(stage, shot["shot"], u)
