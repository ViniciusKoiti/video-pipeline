"""Planos do Ep. 5 (Banco Panamericano): diorama isométrico único, do começo ao fim.

Cada plano recebe p (0 a 1, progresso do plano) e u (segundos desde o início). As ações são ditas em p,
então a duração do plano segue a voz: o vídeo se ajusta à fala, nunca o contrário.
Adereços em voxel (box, cyl, oct, cone) e elenco MPFB de arte/*.npz (vendedor, viajante, diretor, silvio).
"""

from math import cos, pi, sin

import cidade
from estudio import clamp, trans
from estudio import smooth as sm

BLUE = "2B5DA8"
DBLUE = "17386E"
GREEN = "2E9B5E"
DGREEN = "1F7A47"
GOLD = "F5B644"
RED = "CB463C"
CREAM = "E9E1CC"
GREY = "B9C4C2"
INK = "17333E"
WHITE = "FFF7E4"
PAPER = "F4F1E8"
ORANGE = "E8873A"
GHOST = "C7D7EA"
ROYAL = "1D4ED8"
GROUND = "A6BFBD"


def cam(s, target, radius, yaw=0.46, pitch=0.48):
    s.camera(target, radius, yaw, pitch)


def face(a):
    """Ângulo do ator para olhar na direção (dx, dy)."""
    return a


def look(dx, dy):
    from math import atan2

    return atan2(-dx, dy)


def local(s, p, scale=1.0, rot=(0, 0, 0)):
    old = s.parent
    s.parent = old @ trans(p, (scale,) * 3, rot)
    return old


# ---------- adereços ----------
def predio(
    s,
    x,
    y,
    tilt=0,
    sign="PANAMERICANO",
    hollow=False,
    h=3.2,
    k=1.0,
    col=BLUE,
    roof=DBLUE,
    windows=True,
    sign_bg="143A74",
):
    """Prédio do pacote Quaternius no lugar do voxel. (x, y) segue sendo o centro da planta antiga; a fachada fica em y - .95k."""  # noqa: E501
    if hollow:
        w, d, hh = cidade.predio_oco(s, x, y, 3, 3, 1, tilt)
        return
    key, tint = {
        BLUE: ("small", (1, 1, 1)),
        "7E8FA6": ("medium", (0.88, 0.9, 0.95)),
        "A9A9B5": ("large", (0.9, 0.92, 1)),
        ROYAL: ("small", (0.72, 0.84, 1.3)),
    }.get(col, ("small", (1, 1, 1)))
    cidade.predio(
        s,
        x,
        y - 0.95 * k,
        key,
        k * (0.5 if key == "large" else 0.66 if key == "medium" else 0.6),
        tilt,
        sign,
        sign_bg,
        zs=max(0.78, min(1.25, h / 3.2)),
        tint=tint,
    )


def cofre(s, x, y, open=0.0, k=1.0):
    old = local(s, (x, y, 0), k)
    o = s.obj
    o("box", (0, 0, 0.95), (2.0, 1.7, 1.9), GREEN)
    o("box", (0, 0, 1.98), (2.1, 1.8, 0.12), DGREEN)
    s.sign("FGC", (0, -0.93, 1.35), 1.5, 0.5, DGREEN, "FFF3D9") if open < 0.2 else None
    hinge = local(s, (-0.85, -0.9, 0.95), 1.0, (0, 0, -open * 1.95))
    o("box", (0.85, 0, 0), (1.7, 0.14, 1.6), DGREEN)
    o("cyl", (0.85, -0.1, 0), (0.5, 0.5, 0.08), GOLD, (pi / 2, 0, 0))
    o("box", (0.85, -0.1, 0), (0.08, 0.08, 0.6), GOLD)
    s.parent = hinge
    if open > 0.3:
        o("box", (0, -0.05, 0.45), (1.5, 1.2, 1.4), "0F3D2A")  # interior escuro
        for i in range(5):
            o("cyl", (-0.5 + 0.25 * i, -0.6, 0.12 + 0.1 * (i % 2)), (0.34, 0.34, 0.07), GOLD)
    s.parent = old


def moeda(s, x, y, z, r=0.3, rot=(0, 0, 0)):
    s.obj("cyl", (x, y, z), (r * 2, r * 2, 0.07), GOLD, rot)


def coluna(s, x, y, hh, r=0.34):
    n = max(1, int(hh / 0.09))
    for i in range(n):
        s.obj("cyl", (x + 0.02 * sin(i * 1.7), y, 0.04 + i * 0.09), (r * 2, r * 2, 0.075), GOLD)


def balanca(s, x, y, tilt=0.0, zb=2.2):
    """Devolve as posições (x, z) dos pratos esquerdo e direito."""
    o = s.obj
    o("box", (x, y, 0.15), (1.4, 1.0, 0.3), DBLUE)
    o("cyl", (x, y, 1.2), (0.22, 0.22, 2.1), "344E56")
    beam = local(s, (x, y, zb), 1.0, (0, tilt, 0))
    o("box", (0, 0, 0), (3.4, 0.16, 0.14), GOLD)
    s.parent = beam
    L = (x - 1.6 * cos(tilt), zb + 1.6 * sin(tilt))
    R = (x + 1.6 * cos(tilt), zb - 1.6 * sin(tilt))
    for px, pz in (L, R):
        o("cyl", (px, y, pz - 1.0), (1.3, 1.3, 0.08), "D9B35A")
        for dx in (-0.5, 0.5):
            o("box", (px + dx * 0.55, y, pz - 0.5), (0.03, 0.03, 1.0), "344E56")
    return L, R


def caixa(s, x, y, z, col=GOLD, label=None, sz=0.5, k=1.0):
    s.obj("box", (x, y, z), (sz * k, sz * k, sz * k), col)
    if label:
        s.sign(
            label,
            (x, y - sz * k / 2 - 0.01, z - sz * k * 0.2),
            sz * k * 0.95,
            sz * k * 0.4,
            "6B4F1F",
            "FFF3D9",
        )


def maleta(s, x, y, z, label="BÔNUS"):
    s.obj("box", (x, y, z), (0.8, 0.3, 0.55), GOLD)
    s.obj("box", (x, y, z + 0.32), (0.3, 0.1, 0.06), DBLUE)
    s.sign(label, (x, y - 0.17, z - 0.18), 0.7, 0.3, "6B4F1F", "FFF3D9")


def prancheta(s, x, y, z, w=0.7, h=0.9):
    s.obj("box", (x, y, z), (w, 0.06, h), "2B2F35")
    s.obj("box", (x, y - 0.04, z), (w * 0.86, 0.03, h * 0.86), PAPER)
    s.obj("box", (x, y - 0.05, z + h * 0.48), (0.24, 0.06, 0.08), GOLD)


def fila(s, x0, y0, n, u, gait_amp=0.4, scale=0.8, ang=2.1, leaving=False, mover=0.0):
    for i in range(n):
        x = x0 - (i % 3) * 0.75 + (i // 3) * 0.18 + mover
        y = y0 - (i // 3) * 0.75
        g = sin(u * 6 + i * 2.1) * gait_amp
        s.actor(
            "viajante" if i % 2 else "vendedor",
            (x, y, 0.025),
            scale,
            ang,
            g,
            0,
            [(0.91, 1, 0.6, 1), (1, 0.78, 0.66), (0.87, 0.89, 1)][i % 3],
        )  # 4º valor: o tom pinta só a roupa; a pele fica natural


def silvio(s, x, y, ang, reach=0.0, gait=0.0):
    ang = s.ang_rosto(ang)
    s.actor("silvio", (x, y, 0.025), 1.0, ang, gait, reach)
    # microfone preso no peito: pequeno cilindro escuro e fio (posição no sistema do ator, rodada pelo ângulo).  # noqa: E501
    lx, ly, lz = 0.13, 0.13, 1.32
    wx = x + lx * cos(ang) - ly * sin(ang)
    wy = y + lx * sin(ang) + ly * cos(ang)
    s.obj("cyl", (wx, wy, lz), (0.05, 0.05, 0.13), "0C0C0F")
    s.obj("box", (wx, wy, lz - 0.13), (0.016, 0.016, 0.18), "0C0C0F")


def diretor(s, x, y, ang, reach=0.0, gait=0.0):
    ang = s.ang_rosto(ang)
    s.actor("diretor", (x, y, 0.025), 1.0, ang, gait, reach)


def chao(s, w=9, h=6):
    cidade.chao(s)


def fundo(s, kind="cofre"):
    """Referências ao fundo para não deixar o quadro vazio (regra anti-vazio)."""
    if kind != "predio":
        predio(s, 3.4, 2.3, sign="PANAMERICANO", k=0.55, h=3.0)
    if kind != "cofre":
        cofre(s, -3.5, 2.4, 0, 0.6)


# ---------- planos ----------
def pista(s, p, u):
    chao(s)
    cam(s, (-0.2, 0, 1.2), 8.4 - 0.8 * sm(p), 0.5, 0.46)
    abre = 0.55 + 0.45 * sm(p / 0.1)
    cofre(s, -3.0, -0.6, abre)
    hh = 3.3 * sm((p - 0.04) / 0.3)
    coluna(s, -0.55, -0.4, hh)
    if hh > 0.4:
        s.sign("R$ 4,3 BI", (-0.55, -0.85, hh + 0.1), 1.5, 0.38, RED, WHITE)
    predio(s, 1.6, 0.5, -0.26 * sm((p - 0.12) / 0.6), "PANAMERICANO")
    for i in range(7):
        t = (p * 3.2 - i * 0.17) % 1
        if p > 0.02:
            moeda(s, -2.3 + 1.8 * t, -0.9, 1.1 + 1.6 * sin(pi * t), 0.22, (u * 6 + i, 0, 0))
    fila(s, -0.6, -2.2, 3, u, 0.15)


def garantia(s, p, u):
    chao(s)
    cam(s, (-0.3, 0, 1.4), 7.6 - 0.5 * sm(p), 0.44, 0.44)
    tilt = 0.27 - 0.05 * sin(pi * sm((p - 0.25) / 0.3)) * 0
    L, R = balanca(s, 0, 0, tilt)
    drop = sm((p - 0.12) / 0.35)
    zz = L[1] - 1.0 + 0.05 + (1 - drop) * 2.0
    s.obj("box", (L[0], 0, zz + 0.3), (0.95, 0.7, 0.55), "D8D2C0")
    s.obj("box", (L[0], 0, zz + 0.62), (1.0, 0.75, 0.08), GREY)
    s.sign("SBT", (L[0], -0.38, zz + 0.08), 0.9, 0.32, "8E2B3B", "FFF3D9")
    s.obj("box", (R[0], 0, R[1] - 1.0 + 0.5), (1.1, 0.9, 0.6), RED)
    s.sign("R$ 4,3 BI", (R[0], -0.46, R[1] - 1.0 + 0.22), 1.0, 0.32, "8E1F26", "FFF3D9")
    silvio(s, -2.6, -0.9, look(1, 0.5), reach=clamp(sin(pi * sm((p - 0.08) / 0.5))))
    fundo(s, "predio")
    cofre(s, -3.6, 2.2, 0, 0.55)


def truque(s, p, u):
    chao(s)
    cam(s, (0.4 - 0.3 * p, -1.0, 1.9), 6.0 - 1.2 * sm(p), 0.5, 0.36)
    predio(s, 0, 0, 0, "PANAMERICANO")
    out = sm(p / 0.3)
    if p < 0.42:
        z = 1.74 - 1.45 * sm((p - 0.22) / 0.2)
        caixa(s, 1.26 + 1.0 * out, -1.05 - 0.5 * out, z, "B5483D", "DÍVIDAS", 0.55)
    if 0.12 < p < 0.5:
        pass
    diretor(s, 1.5, -2.2, look(-0.3, 1), reach=clamp(sin(pi * sm(p / 0.45))))
    # dinheiro vivo
    if 0.35 < p < 0.7:
        s.obj("box", (0.55 + 0.1 * sm((p - 0.35) / 0.2), -2.1, 1.0), (0.5, 0.24, 0.16), "5FBF74")
    # adesivo EM CAIXA no espaço vazio
    pop = sm((p - 0.62) / 0.15)
    if pop > 0.01:
        s.sign("EM CAIXA", (-0.8, -1.02, 1.55 + 0.15 * (1 - pop)), 1.2 * pop, 0.4 * pop, GREEN, WHITE)


def socorro(s, p, u):
    chao(s)
    cam(s, (-0.4, 0, 1.4), 9.2 - 0.5 * sm(p), 0.5, 0.46)
    cofre(s, -3.0, -0.4, 1.0)
    for i in range(10):
        xx = -2.0 + 0.42 * i
        s.obj(
            "cyl",
            (xx, -0.5, 1.0 + 0.9 * sin(pi * i / 9)),
            (0.5, 0.5, 0.08),
            GOLD,
            (0, 0.5 * cos(pi * i / 9), 0),
        )
    predio(s, 1.8, 0.5, -0.07 * (1 - sm(p / 0.6)), "PANAMERICANO")
    fila(s, -0.3, -2.0, 6, u, 0.12 * (1 - sm(p)))


def banco(s, p, u):
    chao(s, 11, 6)
    cam(s, (0.2, 0, 1.7), 8.4 - 0.5 * p, 0.5 + 0.1 * p, 0.46)
    predio(s, 0.8, 0.6, 0, "PANAMERICANO", sign_bg="143A74")
    s.sign("LUCRO", (0.8, -0.4, 4.1), 2.0, 0.55, "2E9B5E", WHITE)
    for i in range(3):
        z = 1.2 + 3.8 * sm(p * 1.3 - i * 0.12)
        x = -0.5 + 0.9 * i + 1.0
        s.obj("cyl", (x, -1.1, z), (0.3, 0.3, 0.9), "3FB36B")
        s.obj("cone", (x, -1.1, z + 0.62), (0.3, 0.3, 0.4), "8BE5A5")
    fila(s, -0.9, -2.0, 4, u, 0.35, 0.8, 2.1, mover=0)
    cofre(s, -3.6, 2.2, 0, 0.55)


def visto(s, x, y, z, k=1.0):
    """Visto verde desenhado com peças (a fonte Lato não tem o caractere ✓), acima do telhado da garagem."""
    s.obj("box", (x, y, z), (1.0 * k, 0.08 * k, 1.0 * k), "1E9E53")
    s.obj(
        "box",
        (x - 0.17 * k, y - 0.07 * k, z - 0.12 * k),
        (0.18 * k, 0.06 * k, 0.42 * k),
        WHITE,
        (0, -0.78, 0),
    )
    s.obj(
        "box", (x + 0.12 * k, y - 0.07 * k, z + 0.02 * k), (0.18 * k, 0.06 * k, 0.66 * k), WHITE, (0, 0.78, 0)
    )


def carro_p(s, p, u):
    chao(s, 11, 6)
    cam(s, (-1.3 + 0.9 * sm(p), -0.2, 1.0), 8.6, 0.5, 0.46)
    # garagem (peças do pacote); o pacote não tem carro, então a venda aparece na chave e no dinheiro
    o = s.obj
    W, D, Hg = cidade.garagem(s, -3.0, 0.1)
    s.sign("SUA GARAGEM", (-3.0, -0.72, Hg + 0.12), 2.0, 0.38, DBLUE, WHITE)
    # outro banco (o vizinho)
    predio(s, 4.0, 0.8, 0, "OUTRO BANCO", h=2.2, k=0.75, col="7E8FA6", roof="55657A", sign_bg="33445A")
    drive = sm((p - 0.28) / 0.3)  # noqa: F841
    papelao = sm((p - 0.62) / 0.12)
    if papelao > 0.01:
        o("box", (-3.0, -0.25, 0.35 + 0.25 * (1 - papelao)), (1.15 * papelao, 0.05, 0.6 * papelao), "D9382E")
        s.sign("foto", (-3.0, -0.3, 0.1), 0.7 * papelao, 0.18 * papelao, "F4F1E8", INK)
    chave = sm(p / 0.22)
    diretor(s, -0.6, -1.9, look(1, 0), reach=clamp(sin(pi * sm(p / 0.55))))
    s.actor(
        "viajante",
        (3.9, -1.3, 0.025),
        0.9,
        look(-1, 0),
        0,
        clamp(sin(pi * sm((p - 0.1) / 0.4))),
        (0.87, 0.89, 1),
    )
    if p < 0.3:
        s.obj("box", (-0.2 + 3.6 * chave, -1.6, 1.35), (0.12, 0.04, 0.08), GOLD)
    if 0.18 < p < 0.62:
        s.obj("cyl", (3.4 - 3.4 * sm((p - 0.18) / 0.3), -1.6, 1.15), (0.3, 0.3, 0.34), "7A5A2C")
    tick = sm((p - 0.84) / 0.1)
    if tick > 0.01:
        visto(s, -3.0, -0.5, 2.75 + 0.35 * (1 - tick), tick)


def carteiras(s, p, u):
    chao(s, 11, 6)
    cam(s, (0.9, 0, 1.4), 8.2 - 0.4 * p, 0.52, 0.5)
    predio(s, -0.4, 0.4, 0, "PANAMERICANO", hollow=True, h=3.2)
    n = int(14 * sm(p / 0.9))
    for i in range(n):
        s.obj(
            "box",
            (-1.2 + 0.5 * (i % 4), 0.6 - 0.45 * ((i // 4) % 2), 0.3 + 0.5 * (i // 8) + 0.0),
            (0.42, 0.42, 0.42),
            GHOST,
        )
    s.obj("box", (2.2, -0.1, 0.4), (3.6, 0.6, 0.12), "5E6B72")
    for i in range(4):
        m = (p * 2.4 + i * 0.27) % 1
        x = 0.9 + 3.1 * m
        caixa(s, x, -0.1, 0.64, GOLD, "CRÉDITO", 0.5)
    predio(s, 4.7, 0.9, 0, "OUTRO BANCO", h=2.0, k=0.7, col="7E8FA6", roof="55657A", sign_bg="33445A")
    for j in range(int(5 * sm(p))):
        moeda(s, 4.0, -1.7, 0.05 + 0.08 * j, 0.3)
    fundo(s, "cofre")


def bolsa(s, p, u):
    chao(s, 11, 6)
    cam(s, (-0.1 - 1.0 * sm(p), 0.1, 1.8), 9.0, 0.5, 0.46)
    predio(s, -3.2, 0.7, 0, "CAIXA", h=3.0, k=0.9, col=ROYAL, roof="143A9E", sign_bg="0E2E7A")
    predio(s, 2.4, 0.5, 0, "PANAMERICANO", h=3.2 + 0.6 * sm(p))
    for i in range(10):
        m = (p * 2.5 + i * 0.1) % 1
        moeda(s, -1.6 + 3.0 * m, -0.4, 0.9 + 0.5 * sin(pi * m), 0.25, (u * 5 + i, 0, 0))
    for i in range(10):
        s.obj("box", (-1.6 + 0.33 * i, -0.4, 0.45), (0.3, 0.5, 0.1), "D8B050")
    s.sign("2007: BOLSA", (-0.2, -1.1, 2.4), 2.2, 0.42, "143A74", WHITE) if p < 0.45 else s.sign(
        "2009: CAIXA", (-0.2, -1.1, 2.4), 2.2, 0.42, "0E2E7A", WHITE
    )
    cofre(s, 4.6, -1.2, 0, 0.5)


def bonus(s, p, u):
    chao(s)
    cam(s, (0.3, 0.3, 0.6), 5.4 - 0.5 * sm(p), 0.5, 0.36)
    # fachada e gráfico verde ao fundo
    s.obj("box", (0.5, 1.6, 1.4), (5.0, 0.2, 2.8), BLUE)
    s.sign("PANAMERICANO", (0.5, 1.46, 2.5), 3.2, 0.4, "143A74", WHITE)
    for i in range(5):
        hh = (0.5 + 0.55 * i) * sm(p * 1.4 - 0.1 * i)
        s.obj("box", (-1.2 + 0.5 * i, 1.35, hh / 2 + 0.02), (0.34, 0.2, max(hh, 0.02)), "3FB36B")
    for i in range(3):
        s.obj("box", (2.4, 1.0 - 0.3 * i, 0.2 + 0.0), (0.6, 0.5, 0.4), PAPER)
        s.obj("box", (2.4, 1.0 - 0.3 * i, 0.5), (0.6, 0.5, 0.15), "D9E2EC")
    diretor(s, -0.5, -0.2, look(0.0, -1) + pi, reach=clamp(sin(pi * sm(p / 0.6))))
    z = 0.55 + 0.5 * sm((p - 0.15) / 0.35)
    maleta(s, 0.75 - 0.1 * sm((p - 0.15) / 0.35), -0.5, z)
    for i in range(3):
        moeda(s, 1.4 + 0.25 * i, -0.9, 0.05 + 0.08 * i, 0.22)


def raiox(s, p, u):
    chao(s)
    cam(s, (0, 0, 1.4), 8.4, 0.5, 0.85 - 0.1 * p)
    predio(s, 0, 0, 0, None, hollow=True, h=3.2)
    beam = 3.2 * (1 - sm(p / 0.85))
    posts = [(-1.7, -1.2), (1.7, -1.2), (-1.7, 1.2), (1.7, 1.2)]
    for x, y in posts:
        s.obj("box", (x, y, 1.6), (0.1, 0.1, 3.2), "5E6B72")
    s.obj("box", (0, -1.3, 3.4), (3.8, 0.3, 0.25), "344E56")
    s.sign("BANCO CENTRAL", (0, -1.47, 3.2), 3.2, 0.38, "1F2A33", WHITE)
    s.obj("box", (0, 0, beam), (3.4, 2.5, 0.07), "39D977")
    for i in range(12):
        z0 = 0.45 + 0.5 * (i // 4)
        x = -1.1 + 0.72 * (i % 4)
        y = -0.2 + 0.0
        if z0 < beam + 0.1 or p > 0.95:
            pass
        sc = 1.0 if z0 + 0.2 < beam else clamp(1 - (z0 + 0.2 - beam) * 0) if False else 0  # noqa: F841
        # caixa evapora quando o feixe passa abaixo dela
        k = 1.0 if (z0 + 0.25) < beam else 0.0
        if beam < z0 + 0.35 and beam > z0 - 0.15:
            k = clamp((beam - (z0 - 0.15)) / 0.5)
        if k > 0.02:
            s.obj("box", (x, y, z0), (0.5 * k, 0.5 * k, 0.5 * k), GHOST)
    s.obj("box", (0, 0.55, 0.3), (0.6, 0.5, 0.5), "F5B644") if p > 0.9 else None


def rombo(s, p, u):
    chao(s)
    cam(s, (0, -0.4, 1.9 + 0.0), 8.2 - 3.0 * sm(p), 0.5, 0.42)
    predio(s, 0, 0.4, 0, "PANAMERICANO", h=3.4)
    out = sm(p / 0.35)
    for i, x in enumerate((-0.85, 0, 0.85)):
        s.obj("box", (x, -1.0 - 0.75 * out, 1.0 + 0.35 * i % 2 * 0), (0.78, 0.75, 0.5), "8A97A0")
        s.obj("box", (x, -1.38 - 0.75 * out, 1.0), (0.5, 0.05, 0.1), GOLD)
    for j in range(int(26 * sm((p - 0.1) / 0.5))):
        s.obj(
            "box",
            (-1.2 + 0.09 * j % 2.4, -1.9 + (j % 5) * 0.12, 0.08 + 0.02 * j % 0.2),
            (0.34, 0.24, 0.015),
            RED,
            (0, 0, j * 0.6),
        )
    if p < 0.52:
        s.sign(
            "R$ 2,5 BI", (0, -1.9, 3.6 + 0.3 * sin(p * 30)), 2.0 + 0.3 * sm(p / 0.5), 0.55, "B8860B", WHITE
        )
    else:
        k = sm((p - 0.52) / 0.12)
        s.sign("R$ 4,3 BI", (0, -1.9, 3.6), (2.4 + 0.6 * k), 0.62, "B2262E", WHITE)
        for j in range(14):
            a = j * 0.9
            r = 1.8 * clamp((p - 0.52) / 0.3)
            if (p - 0.52) < 0.4:
                s.obj(
                    "box",
                    (r * cos(a), -1.9 + r * sin(a) * 0.3, 3.7 + r * sin(a) * 0.8),
                    (0.2, 0.2, 0.2),
                    RED,
                    (a, a, 0),
                )


def emprestimo(s, p, u):
    chao(s, 11, 6)
    cam(s, (-0.2 + 0.5 * sm(p), 0, 1.4), 9.2 - 1.6 * sm(p), 0.5 - 0.06 * sm(p), 0.46)
    cofre(s, -3.0, -0.5, 1.0)
    # moedas correm do cofre ao prédio pelo arco; o fluxo mantém o plano em movimento
    for i in range(9):
        m = (u * 0.45 + i / 9.0) % 1.0
        xx = -2.0 + 4.6 * m
        s.obj("cyl", (xx, -0.55, 1.0 + 0.85 * sin(pi * m)), (0.5, 0.5, 0.08), GOLD, (0, 0.5 * cos(pi * m), 0))
    s.sign("EMPRÉSTIMO", (-2.0, -1.2, 2.5), 2.0, 0.38, DGREEN, WHITE)
    predio(s, 1.8, 0.5, -0.04 * (1 - sm(p)), "PANAMERICANO")
    # coluna da dívida cresce de 2,5 para ~4 junto da fala
    hh = 0.9 + 0.7 * sm((p - 0.55) / 0.3)
    s.obj("box", (3.5, -0.6, hh / 2), (0.7, 0.7, hh), RED)
    s.sign("R$ 2,5 BI" if p < 0.6 else "~R$ 4 BI", (3.5, -1.0, hh + 0.15), 1.6, 0.4, "8E1F26", WHITE)
    fila(s, -1.3, -2.1, 5, u, 0.1)
    silvio(s, 1.6 - 0.7 * sm(p / 0.5), -2.5, look(0.4, 1), gait=0.3 * sin(u * 5) if p < 0.5 else 0)


def garantia2(s, p, u):
    chao(s)
    cam(s, (0, 0, 1.6), 7.4 - 0.4 * sm(p), 0.44, 0.46)
    tilt = 0.22 * (1 - sm((p - 0.1) / 0.75))
    L, R = balanca(s, 0, 0, tilt)
    minis = [("SBT", "8E2B3B", 0.15), ("JEQUITI", "B05F8A", 0.38), ("BAÚ", "8A6A1F", 0.62)]
    for i, (name, col, t0) in enumerate(minis):
        d = sm((p - t0) / 0.2)
        if d < 0.001:
            continue
        zz = L[1] - 1.0 + 0.1 + 0.46 * i + (1 - d) * 2.2
        xx = L[0] + (-0.25 + 0.25 * i)
        s.obj("box", (xx, 0, zz + 0.22), (0.8, 0.6, 0.4), col)
        s.sign(name, (xx, -0.32, zz + 0.06), 0.76, 0.24, "2B2F35", WHITE)
    s.obj("box", (R[0], 0, R[1] - 1.0 + 0.5), (1.1, 0.9, 0.8), GREEN)
    s.sign("FGC", (R[0], -0.46, R[1] - 1.0 + 0.22), 0.9, 0.32, DGREEN, WHITE)
    silvio(s, -2.7, -0.8, look(1, 0.5), reach=clamp(sin(pi * ((p * 3) % 1))))
    s.sign("44 EMPRESAS", (L[0] + 0.1, -0.5, L[1] + 1.3), 2.3, 0.4, "1F2A33", "F5B644")
    fundo(s, "predio")
    cofre(s, -3.6, 2.2, 0, 0.55)


def btg(s, p, u):
    chao(s, 11, 6)
    cam(s, (0.2, 0, 1.8), 9.0 - 0.6 * sm(p), 0.5, 0.46)
    pan = sm((p - 0.3) / 0.3)  # noqa: F841
    predio(
        s,
        1.2,
        0.3,
        0,
        "PANAMERICANO" if p < 0.45 else "BANCO PAN",
        sign_bg="143A74" if p < 0.45 else "0B6B5B",
    )
    # guindaste voxel do BTG
    o = s.obj
    o("box", (4.0, 1.2, 0.3), (1.2, 1.2, 0.6), "344E56")
    o("box", (4.0, 1.2, 2.4), (0.28, 0.28, 4.2), "C8A24A")
    arm = 1.2 - 3.1 * sm(p / 0.4) + 3.1 * 0  # noqa: F841
    o("box", (2.6, 1.2, 4.55), (3.2, 0.26, 0.26), "C8A24A")
    s.sign("BTG", (3.9, 0.5, 3.1), 1.3, 0.45, "0F2A44", "F5B644")
    if 0.12 < p < 0.5:
        hook = sm((p - 0.12) / 0.3)
        o("box", (1.2, -0.6, 4.3 - 2.1 * (1 - hook) - 0), (0.05, 0.05, 1.0), "2B2F35")
    # R$ 450 mi em moedas, do BTG ao cofre FGC
    for i in range(8):
        m = (p * 2 + i * 0.125) % 1
        if p > 0.4:
            moeda(s, 3.0 - 6.2 * m, -1.5, 0.35 + 0.5 * sin(pi * m), 0.22, (u * 4 + i, 0, 0))
    cofre(s, -3.4, -1.0, 0.9)
    s.sign("R$ 450 MI", (-0.5, -1.8, 2.4), 2.1, 0.4, "0F2A44", "F5B644") if p > 0.4 else None
    silvio(s, -0.9, -2.0, look(1, 0.6), reach=0)


def condenados(s, p, u):
    chao(s)
    cam(s, (0.1, 0, 0.6), 6.2 - 0.6 * sm(p), 0.5, 0.42)
    predio(s, 0.4, 1.6, 0, "PANAMERICANO", k=0.8, h=3.0)
    for i in range(7):
        s.actor("diretor", (-2.1 + 0.7 * i, 0.6, 0.025), 0.6, pi, 0, 0, (0.8 + 0.03 * i, 0.85, 0.9))
    diretor(s, -0.9, -1.4, look(1, 0.3) + 0, reach=0)
    prancheta(s, 0.2, -1.6, 1.2)
    hit = sm((p - 0.5) / 0.08)
    arm = 0.9 * (1 - hit)
    old = local(s, (1.4, -1.6, 1.5 + arm * 1.2), 1.0, (0, 0.0, 0))
    s.obj("cyl", (0, 0, -0.55), (0.12, 0.12, 1.1), "6B4F1F")
    s.obj("box", (0, 0, 0.1), (0.55, 0.3, 0.3), "3D2B14")
    s.parent = old
    if hit > 0.5:
        s.sign("CONDENADOS", (0.2, -1.68, 1.15), 0.98, 0.32, "9E1F26", WHITE)


def compara(s, p, u, zoom=0):
    chao(s, 13, 6)
    cam(
        s,
        (0, 0, 2.3 - 0.5 * zoom),
        11.0 - 1.8 * zoom - 1.0 * p * (1 - zoom),
        0.5 + 0.03 * sm(p) * (1 - zoom),
        0.46,
    )
    cofre(s, 0, 0, 0, 1.0)
    if zoom == 0:
        for i in range(5):
            m = (u * 0.6 + i / 5.0) % 1.0
            moeda(s, 1.0 + 1.3 * m, -0.6, 3.4 * (1 - m) * sm(p / 0.85) + 0.3, 0.2, (u * 3 + i, 0, 0))
    hh_l = 0.45
    hh_r = 5.3 * sm(p / 0.85) if zoom == 0 else 5.3
    s.obj("box", (-3.5, -0.6, hh_l / 2), (0.9, 0.9, hh_l), GREEN)
    s.sign("DÍVIDA: ~R$ 4 BI", (-3.5, -1.1, hh_l + 0.12), 2.4, 0.38, DGREEN, WHITE)
    s.obj("box", (2.3, -0.6, hh_r / 2), (0.9, 0.9, hh_r), RED)
    s.sign("MASTER: ~R$ 50 BI", (2.3, -1.1, hh_r + 0.12), 2.6, 0.38, "8E1F26", WHITE)
    predio(s, -3.6, 1.8, 0, "PANAMERICANO", k=0.6, h=2.6)
    predio(s, 2.9, 1.8, 0.1, "BANCO MASTER", k=0.6, h=2.6, col="A9A9B5", roof="6E6E7C", sign_bg="4A4A58")


def convite(s, p, u):
    chao(s, 12, 6)
    xs = [-3.6, -1.8, 0, 1.8, 3.6]
    cores = ["A9A9B5", "C8453B", "127D81", "C9A23C", BLUE]  # noqa: F841
    cam(s, (0.4 * sm(p), 0, 1.6), 9.8 - 1.0 * sm(p), 0.5, 0.46)
    for i, (x, tint, key, kb) in enumerate(
        zip(
            xs,
            TINTS,
            ("small", "medium", "large", "medium", "small"),
            (0.14, 0.115, 0.085, 0.115, 0.14),
            strict=False,
        )
    ):
        alt = 0.8 + 1.6 * sm((p - 0.08 * i) / 0.3) + (0.5 if i == 4 else 0) * sm((p - 0.5) / 0.3)
        rise = alt / 2.9
        nome, cx, wm, sz, sx, sw = cidade.MODELOS[key]
        altm = {"small": 17.0, "medium": 25.0, "large": 28.0}[key]
        cidade.predio(s, x, 0.1, key, kb / cidade.K, 0, None, tint=tint, rise=rise)
        s.sign(
            "EP. %d" % (i + 1),  # noqa: UP031
            (x, -0.07, max(0.5, altm * kb * rise - 0.45)),
            1.1,
            0.4,
            "1F2A33",
            "FFF3D9",  # noqa: UP031
        )
    cofre(s, -2.4, -1.8, 0, 0.5)
    s.sign("SÉRIE COMPLETA NO PERFIL", (1.8, -1.9, 0.2), 3.4, 0.45, "1F2A33", GOLD)


def moral(s, p, u):
    compara(s, 1, u, zoom=sm(p))


TINTS = [(0.8, 0.8, 0.92), (1.25, 0.8, 0.75), (0.7, 1.0, 1.0), (1.25, 1.1, 0.7), (0.75, 0.9, 1.35)]

DISPATCH = {
    "pista": pista,
    "garantia": garantia,
    "truque": truque,
    "socorro": socorro,
    "banco": banco,
    "carro": carro_p,
    "carteiras": carteiras,
    "bolsa": bolsa,
    "bonus": bonus,
    "raiox": raiox,
    "rombo": rombo,
    "emprestimo": emprestimo,
    "garantia2": garantia2,
    "btg": btg,
    "condenados": condenados,
    "compara": lambda s, p, u: compara(s, p, u),
    "moral": moral,
    "convite": convite,
}


# Close no rosto (pedido do dono): plano -> (índice do ator na ordem de desenho, p de início, p de fim, expressão, raio da câmera).  # noqa: E501
# Só vendedor e viajante têm variantes de expressão; Silvio e o diretor entram de frente, com a expressão do modelo.  # noqa: E501
CLOSE = {
    "pista": (0, 0.52, 0.95, "preocupado", 0.6),
    "garantia": (0, 0.5, 0.92, "preocupado", 0.6),
    "truque": (0, 0.55, 0.95, "feliz", 0.6),
    "socorro": (3, 0.5, 0.95, "surpresa", 0.6),
    "banco": (3, 0.55, 0.95, "feliz", 0.6),
    "carro": (0, 0.4, 0.66, "feliz", 0.6),
    "bonus": (0, 0.55, 0.95, "feliz", 0.6),
    "emprestimo": (5, 0.7, 0.97, "preocupado", 0.6),
    "garantia2": (0, 0.55, 0.92, "preocupado", 0.6),
    "btg": (0, 0.55, 0.93, "triste", 0.6),
    "condenados": (7, 0.55, 0.95, "serio", 0.6),
}
# Expressão de todos os atores do plano (vendedor, viajante, Silvio e diretor têm as seis variantes em arte/).
SHOT_EXPR = {
    "pista": "preocupado",
    "garantia": "serio",
    "truque": "serio",
    "socorro": "preocupado",
    "banco": "feliz",
    "carro": "feliz",
    "carteiras": "serio",
    "bolsa": "feliz",
    "bonus": "feliz",
    "raiox": "surpresa",
    "rombo": "preocupado",
    "emprestimo": "preocupado",
    "garantia2": "serio",
    "btg": "triste",
    "condenados": "triste",
    "compara": "surpresa",
    "moral": "serio",
    "convite": "feliz",
}


# Planos de fila em que os figurantes saem da frente do rosto no close.
SOLO = {"pista", "socorro", "banco"}

# Planos em que o rosto ficava parado por mais de 1 s: o ator gira de leve e a câmera empurra devagar.
SWAY = {"garantia", "truque", "bonus", "btg", "condenados"}


def closeup_amount(shot, p):
    c = CLOSE.get(shot)
    if not c:
        return 0.0
    _, p0, p1, _, _ = c
    return sm((p - p0) / 0.12) * (1 - sm((p - (p1 - 0.05)) / 0.05)) if p1 < 1 else sm((p - p0) / 0.12)


def draw(stage, t, shot):
    from math import exp, log

    d = max(shot["end"] - shot["start"], 1e-6)
    u = max(0.0, t - shot["start"])
    p = clamp(u / d)
    c = CLOSE.get(shot["shot"])
    a = closeup_amount(shot["shot"], p) if c else 0.0
    stage.rosto = None
    stage.expr_shot = SHOT_EXPR.get(shot["shot"])
    if a > 0:
        sway = shot["shot"] in SWAY
        stage.rosto = (c[0], a, 0.22 + (0.12 * sin(u * 1.7) if sway else 0), c[3])
    DISPATCH[shot["shot"]](stage, p, u)
    if a > 0 and c[0] < len(stage.actors):
        _, m, *_ = stage.actors[c[0]]
        sc = float((m[:3, 0] ** 2).sum() ** 0.5)
        foco = (float(m[0, 3]), float(m[1, 3]), float(m[2, 3]) + 1.62 * sc)
        if (
            shot["shot"] in SOLO
        ):  # a fila abre caminho: quem estaria atrás ou na frente do rosto sai de quadro para o lado
            for k, (role, mk, g, r, tn) in enumerate(stage.actors):
                if k == c[0]:
                    continue
                dx = float(mk[0, 3]) - foco[0]
                dy = float(mk[1, 3]) - foco[1]
                lat = dx * cos(0.22) + dy * sin(0.22)
                if abs(lat) < 1.5:
                    mk = mk.copy()
                    side = 1 if lat >= 0 else -1
                    mk[0, 3] += side * (1.5 - abs(lat) + 0.3) * sm(a) * cos(0.22)
                    mk[1, 3] += side * (1.5 - abs(lat) + 0.3) * sm(a) * sin(0.22)
                    stage.actors[k] = (role, mk, g, r, tn)
        tgt, rad, yaw, pit = stage.cam_base

        def mix(x, y):
            return x + (y - x) * a

        push = 1 - (
            0.14 * sm((p - c[1]) / max(c[2] - c[1], 0.05)) if sway else 0
        )  # empurrada lenta sobre o rosto
        drift = 0.06 * sin(u * 0.9) * a if sway else 0
        stage.camera(
            tuple(mix(tgt[i], foco[i]) for i in range(3)),
            exp(mix(log(rad), log(c[4] * push))),
            mix(yaw, 0.22) + drift,
            mix(pit, 0.14),
        )
