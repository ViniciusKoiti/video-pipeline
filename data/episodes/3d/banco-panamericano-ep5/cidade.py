"""Cenário urbano do Ep. 5: prédios, calçada, rua e muros do Downtown City MegaKit (Quaternius, CC0, versão Standard).

Só o cenário vem do pacote; cofre, balança, moedas, caixas e o elenco seguem como antes. O pacote não tem carros.
Escala: 1 m do pacote = K unidades do palco (a calçada de 3 m vira 1,14).
"""  # noqa: E501

from math import pi

from estudio import trans

K = 0.38
T = 3 * K  # lado da peça de calçada
SKY = "BFD2E2"
# nome do modelo, x do centro da fachada no modelo (m), largura (m), z do letreiro (m), x do letreiro (m), largura do letreiro (m)  # noqa: E501
MODELOS = {
    "small": ("Building_Small_1", -1.0, 12.5, 4.3, 0.8, 7.0),
    "medium": ("Building_Medium_2_001", 0.0, 15.0, 6.4, 0.0, 8.0),
    "large": ("Building_Large_2", 1.0, 20.6, 6.6, 0.0, 9.0),
}
FACHADA_Y = {"small": 0.0, "medium": 0.0, "large": 0.0}


def local(s, p, scale=1.0, rot=(0, 0, 0)):
    old = s.parent
    s.parent = old @ trans(p, (scale,) * 3, rot)
    return old


def chao(s):
    """Calçada, meio-fio, rua de duas faixas e calçada do outro lado, mais a fileira de prédios ao fundo."""
    s.bg = SKY
    for i in range(-16, 17):
        for j in range(-3, 7):  # calçada: y de -3,4 até 7,4
            s.mesh("Sidewalk_NoCurb_3m", (i * T, (j + 0.5) * T, 0), K, cull=1.2)
        for m in range(17):  # calçada do outro lado: y de -5,7 para baixo
            s.mesh("Sidewalk_NoCurb_3m", (i * T, -5.7 - (m + 0.5) * T, 0), K, cull=1.2)
    for i in range(-8, 9):
        s.mesh("Street_2Lane_noSidewalk", (i * 6 * K, -3.42 - 3 * K, 0), K, cull=2.4)
    for x in (-6.2, -1.2, 3.3, 7.6):
        poste(s, x, -3.15)
    for x in (-6.8, -2.6, 2.2, 6.4):
        s.mesh("Prop_Bollard", (x, -3.28, 0), K * 1.9, cull=1)
    fundo_urbano(s)


def poste(s, x, y, h=2.9):
    """Poste de rua simples (peças originais, cinza-chumbo) com a luminária voltada para a rua."""
    o = s.obj
    o("cyl", (x, y, h / 2), (0.07, 0.07, h), "2A3036")
    o("cyl", (x, y, 0.12), (0.16, 0.16, 0.24), "2A3036")
    o("box", (x, y - 0.26, h - 0.02), (0.08, 0.62, 0.06), "2A3036")
    o("box", (x, y - 0.52, h - 0.08), (0.2, 0.34, 0.09), "E9E4C8")


def fundo_urbano(s):
    """Duas fileiras de prédios ao fundo (y≈6 e y≈11): enchem o quadro sem competir com a ação."""
    fila1 = [
        ("large", -14.5),
        ("medium", -9.6),
        ("small", -5.4),
        ("large", -1.0),
        ("medium", 4.4),
        ("small", 9.0),
        ("large", 13.2),
        ("medium", 18.5),
    ]
    fila2 = [
        ("medium", -12.0),
        ("small", -7.5),
        ("medium", -3.0),
        ("large", 2.8),
        ("small", 8.2),
        ("medium", 13.2),
        ("large", 18.5),
    ]
    for fila, y, k, tint in ((fila2, 11.5, 0.36, (0.78, 0.82, 0.9)), (fila1, 6.4, 0.3, (0.9, 0.93, 0.98))):
        for key, x in fila:
            nome, cx, w, *_ = MODELOS[key]
            s.mesh(nome, (x - cx * k, y, 0), k, tint=tint, cull=9)


def garagem(s, x, y, kg=0.45):
    """Garagem aberta na frente: fundo e laterais em chapa escura do pacote e laje de cobertura. (x, y) = centro da planta."""  # noqa: E501
    W, D, H = 6 * kg, 4 * kg, 3 * kg
    for i in range(3):
        s.mesh("Metal_Plain_3", (x - W / 2 + kg + i * 2 * kg, y + D / 2, 0), kg, (0, 0, pi), cull=3)
    for j in range(2):
        s.mesh("Metal_Plain_3", (x - W / 2, y - D / 2 + kg + j * 2 * kg, 0), kg, (0, 0, -pi / 2), cull=3)
        s.mesh("Metal_Plain_3", (x + W / 2, y - D / 2 + kg + j * 2 * kg, 0), kg, (0, 0, pi / 2), cull=3)
    s.mesh("Roof_4x4", (x, y, H + 0.2 * kg), (W / 4 * 1.04, D / 4 * 1.04, kg), cull=3)
    for sx in (-1, 1):
        s.mesh("Metal_Column_Center", (x + sx * W / 2, y - D / 2, 0), kg, cull=2)
    return W, D, H


def predio(
    s, x, y, key="small", k=1.0, tilt=0.0, sign=None, sign_bg="143A74", zs=1.0, rise=1.0, tint=(1, 1, 1)
):
    """Prédio inteiro do pacote. (x, y) = centro da fachada no chão; k = escala relativa; zs estica a altura; rise sobe do chão."""  # noqa: E501
    nome, cx, w, sz, sx, sw = MODELOS[key]
    kb = K * k
    old = local(s, (x, y, 0), 1.0, (0, tilt, 0))
    altura = {"small": 17.0, "medium": 25.0, "large": 28.0}[key]
    s.mesh(nome, (-cx * kb, 0, -(1 - rise) * altura * kb * zs), (kb, kb, kb * zs), tint=tint, cull=8)
    if sign:
        s.sign(sign, (sx * kb, -0.07, sz * kb * zs), sw * kb, 0.52 * k + 0.05, sign_bg, "FFF3D9")
    s.parent = old


def muro(s, x, y, rot, nome="Brick_Plain_3", k=K, z=0.0, tint=(1, 1, 1)):
    s.mesh(nome, (x, y, z), k, (0, 0, rot), tint=tint, cull=3)


def predio_oco(s, x, y, andares=3, largura=3, prof=2, tilt=0.0):
    """Corte do prédio: fundo e laterais em tijolo e lajes; a frente fica aberta para ver o que está dentro.

    largura e prof contam peças de 4 m de laje (a parede tem 2 m por peça). (x, y) = centro da planta.
    """
    old = local(s, (x, y, 0), 1.0, (0, tilt, 0))
    W = largura * 4 * K
    D = prof * 4 * K
    H = 3 * K
    for a in range(andares + 1):
        for i in range(largura):
            for j in range(prof):
                s.mesh(
                    "Floor_4x4", (-W / 2 + 2 * K + i * 4 * K, -D / 2 + 2 * K + j * 4 * K, a * H), K, cull=3
                )
    for a in range(andares):
        for i in range(largura * 2):
            nome = "Brick_Plain_3" if i % 3 else "Brick_Window_Square_Single"
            muro(s, -W / 2 + K + i * 2 * K, D / 2, pi, nome, z=a * H)
        for j in range(prof * 2):
            nome = "Brick_Plain_3" if j % 2 else "Brick_Window_Square_Single"
            muro(s, -W / 2, -D / 2 + K + j * 2 * K, -pi / 2, nome, z=a * H)
            muro(s, W / 2, -D / 2 + K + j * 2 * K, pi / 2, nome, z=a * H)
        for sx in (-1, 1):
            s.mesh("Metal_Column_Center", (sx * W / 2, -D / 2, a * H), K, cull=2)
    s.parent = old
    return W, D, H * andares
