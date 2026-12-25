"""Pátio, aeronave, portão de embarque e passageiros. Ações em segundos."""

from math import acos, atan2, cos, pi, sin, sqrt

from estudio import clamp, smooth, trans

NAVY = "193747"
TEAL = "127D81"
WHITE = "FFF7E4"
GOLD = "F5B644"
RED = "CB463C"


def pad(s, x=0, y=0, w=9, h=6, top="A7C1BF"):
    o = s.obj
    o("box", (x, y, -0.31), (w + 0.06, h + 0.06, 0.32), "233F4C")
    o("box", (x, y, -0.115), (w, h, 0.22), top)
    for a in (-1, 1):
        for b in (-1, 1):
            o("cyl", (x + a * (w / 2 - 0.16), y + b * (h / 2 - 0.16), 0.002), (0.075, 0.075, 0.02), "67817D")


def jet(s, p, size, angle=0, fold=0):
    old = s.parent
    s.parent = old @ trans(p, (size,) * 3, (0, 0, angle))
    o = s.obj
    # Fuselagem escalonada, cabine, empenagem, duas asas e naceles independentes.
    for x, l, w, h, z in [  # noqa: E741
        (-2.59, 0.44, 0.39, 0.38, 0.02),
        (-2.32, 0.53, 0.68, 0.58, 0.07),
        (-1.98, 0.45, 0.85, 0.78, 0.1),
        (0.00, 3.66, 0.93, 0.88, 0.12),
        (1.96, 0.66, 0.70, 0.65, 0.18),
        (2.49, 0.57, 0.48, 0.43, 0.25),
        (2.85, 0.24, 0.29, 0.28, 0.31),
    ]:
        o("box", (x, 0, z), (l, w, h), WHITE)
    for side in [-1, 1]:
        o("box", (-2.22, side * 0.364, 0.22), (0.38, 0.065, 0.24), NAVY, (0, -0.12, 0))
        for j in range(10):
            o("box", (-1.65 + j * 0.33, side * 0.463, 0.25), (0.155, 0.032, 0.14), "285361")
        o("box", (0.07, side * 0.472, -0.01), (3.58, 0.035, 0.075), "DC7739")
        wingroot = s.parent
        s.parent = wingroot @ trans((0, side * 0.38, 0.06), (1, 1, 1), (side * fold, 0, 0))
        o("wing", (0.45, side * 1.32, 0), (1.64, side * 2.65, 0.12), "DCE4E0", (0, 0, -side * 0.37))
        o("box", (0.90, side * 2.3, 0.10), (0.50, 0.14, 0.31), TEAL, (side * 0.19, 0, 0))
        o("cyl", (-0.27, side * 1.08, -0.31), (0.50, 0.50, 0.94), "CFDFDE", (0, pi / 2, 0))
        o("cyl", (-0.75, side * 1.08, -0.31), (0.38, 0.38, 0.045), NAVY, (0, pi / 2, 0))
        s.parent = wingroot
        o("wing", (2.44, side * 0.67, 0.27), (0.85, side * 1.25, 0.10), "D8E4DF", (0, 0, -side * 0.38))
        for x in [-1.82, 0.64]:
            o("cyl", (x, side * 0.3, -0.49), (0.23, 0.23, 0.12), NAVY, (pi / 2, 0, 0))
    o("fin", (2.27, 0, 0.76), (1.05, 0.98, 0.16), TEAL, (pi / 2, 0, 0))
    o("box", (2.46, 0, 1.12), (0.43, 0.18, 0.15), GOLD)
    s.parent = old


def paper(s, p, size, angle=0, roll=0):
    old = s.parent
    s.parent = old @ trans(p, (size,) * 3, (roll, 0, angle))
    for side in (-1, 1):
        s.obj(
            "wing",
            (0, side * 0.21, 0.0),
            (1.15, side * 0.67, 0.055),
            "FFFCED",
            (side * 0.23, 0, -side * 0.47),
        )
    s.obj("box", (0, 0, -0.023), (1.25, 0.05, 0.085), "B3CBC9")
    s.parent = old


def case(s, x, y, z, k, scale=1, tilt=0, torn=False):
    old = s.parent
    s.parent = old @ trans((x, y, z), (scale,) * 3, (0, tilt, 0))
    o = s.obj
    o("box", (0, 0, 0.32), (0.39, 0.23, 0.52), k)
    for xx in [-0.116, 0, 0.116]:
        o("box", (xx, -0.121, 0.32), (0.019, 0.019, 0.36), "E2D7B9")
    for xx in [-0.12, 0.12]:
        o("cyl", (xx, 0, 0.06), (0.092, 0.092, 0.13), NAVY, (pi / 2, 0, 0))
        o("box", (xx, 0, 0.70), (0.025, 0.025, 0.27), NAVY)
    o("box", (0, 0, 0.838), (0.26, 0.035, 0.046), NAVY)
    s.parent = old


def crowd(s, t, leaving=False):
    for i in reversed(range(7)):
        col = i % 2
        row = i // 2
        progress = smooth(t / 2) if not leaving else -clamp(t / 12)
        x = -1.1 - row * 0.72 + col * 0.14 + progress * 0.72
        y = -0.94 - row * 0.26 - col * 0.69 + progress * 0.48
        g = sin(t * 9 + i * 2.4) * (1 - smooth((t - 1.8) / 0.42)) if not leaving else sin(t * 5 + i)
        if leaving:
            x -= t * 0.09
            y -= t * 0.045
        sc = 0.76 * (1 + 0.07 * sin(i * 2))
        s.obj("cyl", (x, y, 0.012), (0.62, 0.34, 0.022), "819C99")
        role = "vendedor" if i in (2, 5) else "viajante"
        s.actor(
            role,
            (x, y, 0.025 + abs(g) * 0.037),
            sc,
            2.08 if not leaving else -0.65,
            g,
            0,
            [(0.91, 1, 0.85), (1, 0.78, 0.66), (0.87, 0.89, 1)][i % 3],
        )
        case(s, x - 0.27, y - 0.10, 0.025, ["D9723B", "EBAF44", "739B95", "416C86"][i % 4], 0.83, -0.12 * g)


def runway(s):
    pad(s, top="A6BFBD")
    o = s.obj
    o("box", (0, 0.79, 0.018), (8.62, 2.65, 0.034), "678488")
    for x in [-3.6, -2.5, -1.4, -0.3, 0.8, 1.9, 3.0]:
        o("box", (x, 0.84, 0.041), (0.56, 0.061, 0.029), "F7EBD5")
    for y in [0.14, 1.91]:
        o("box", (0, y, 0.037), (8.43, 0.055, 0.026), GOLD)
    for x in [-3.7, -2.15, -0.6, 0.95, 2.50, 3.75]:
        o("box", (x, 2.33, 0.09), (0.18, 0.18, 0.14), TEAL)
        o("box", (x, 2.33, 0.19), (0.12, 0.12, 0.07), "FFF0AF")
    for i in range(5):
        height = 0.15 + i * 0.13
        o("box", (-0.53, -0.46 + i * 0.18, height / 2), (0.87, 0.22, height), "E8DCC0")
        o("box", (-0.53, -0.56 + i * 0.18, height - 0.012), (0.88, 0.055, 0.055), GOLD)


def gate(s, t, closed=None):
    o = s.obj
    u = smooth((t - 3.50) / 1.0) if closed is None else closed
    # Postes e grade diante da escada. As barras deslizam desde o alto.
    gx = 0.12
    gy = -0.57
    for xx in [-0.96, 0.64]:
        o("box", (gx + xx, gy, 1.08), (0.105, 0.13, 2.16), NAVY)
        o("box", (gx + xx, gy, 2.18), (0.17, 0.18, 0.11), GOLD)
    o("box", (gx - 0.16, gy, 2.14), (1.72, 0.15, 0.15), NAVY)
    if u > 0.007:
        h = 1.90 * u
        for i in range(8):
            o("box", (gx - 0.88 + 0.20 * i, gy, 2.02 - h / 2), (0.077, 0.10, h), RED)
        o("box", (gx - 0.18, gy, 2.02 - h), (1.56, 0.15, 0.13), RED)
        if u > 0.20:
            s.sign("CANCELADO", (gx - 0.16, gy - 0.085, 2.04 - h + 0.35), 1.58, 0.29, RED, WHITE)
    # Alavanca no alcance da mão direita. Cabo e punho giram pelo mesmo pivô.
    reach = 1 - smooth((t - 3.03) / 0.85)
    # Centro do punho medido no rig MakeHuman nas duas poses usadas pela malha.
    local = (-0.123 - 0.13 * reach, -0.337 - 0.16 * reach, 0.966 + 0.505 * reach)
    co, si = cos(0.24), sin(0.24)
    hx = 1.40 + 1.06 * (co * local[0] - si * local[1])
    hy = -0.87 + 1.06 * (si * local[0] + co * local[1])
    hz = 0.025 + 1.06 * local[2]
    x, y, z = 1.57, -1.46, 0.79
    o("box", (x, y, 0.355), (0.44, 0.40, 0.71), "344E56")
    o("box", (x, y, 0.73), (0.49, 0.48, 0.12), GOLD)
    dx, dy, dz = hx - x, hy - y, hz - z
    length = sqrt(dx * dx + dy * dy + dz * dz)
    o(
        "cyl",
        ((hx + x) / 2, (hy + y) / 2, (hz + z) / 2),
        (0.068, 0.068, length),
        NAVY,
        (0, acos(dz / length), atan2(dy, dx)),
    )
    o("oct", (hx, hy, hz), (0.139, 0.139, 0.14), RED)
    s.actor("vendedor", (1.40, -0.87, 0.025), 1.06, 0.24, 0, reach)


def opening(s, t):
    runway(s)
    crowd(s, t)
    gate(s, t)
    o = s.obj
    o("box", (-2.75, 2.24, 0.55), (2.65, 0.23, 1.1), TEAL)
    s.sign("123 MILHAS", (-2.75, 2.11, 0.40), 2.5, 0.50, TEAL)
    collapse = smooth((t - 1.99) / 0.8)
    if collapse < 0.995:
        jet(s, (0.25, 0.96, 0.83 - 0.35 * collapse), 1.0 - 0.94 * collapse, -0.04, collapse * 1.45)
    if collapse > 0.15:
        drop = smooth((t - 2.26) / 1.08)
        paper(
            s,
            (0.22 - 0.62 * drop, 0.52 - 0.83 * drop, 0.90 - 0.80 * drop + 0.32 * sin(drop * pi)),
            0.7 + 0.17 * drop,
            0.5 + drop * 0.69,
            0.24 * sin(pi * drop),
        )
    if t < 2.62:
        s.camera((-0.08, -0.05, 0.62), 8.7 - 0.85 * smooth(t / 2.5), 0.33 + 0.05 * smooth(t / 2.5), 0.49)
    elif t < 6.95:
        k = smooth((t - 2.62) / 4.3)
        s.camera((0.63 - 0.15 * k, -0.69, 1.04), 3.87 - 1.0 * k, 0.29 - 0.06 * k, 0.23)
    elif t < 10.8:
        s.camera((-0.86, -0.62, 0.68), 5.78 - 0.26 * smooth((t - 7) / 3.8), 0.55, 0.37)
    else:
        s.camera(
            (-0.34, -0.21, 0.79),
            7.42 - 0.41 * smooth((t - 10.8) / 4.2),
            0.22 + 0.08 * smooth((t - 10.8) / 4.2),
            0.53,
        )
