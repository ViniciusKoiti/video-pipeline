"""Texturas originais das comidas, do barro do piso e do rótulo, calculadas em numpy (nada de foto de
terceiros).

Uso, na raiz: <python com pillow e numpy> data/episodes/3d/rodizio-adulto-pt/short-v1/arte/comidas.py
Grava data/cache/arte-3d/rodizio-adulto/comida/*.jpg. Cada cor vem com um mapa de altura, de onde sai o
relevo (_nrm).
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[6]
SAIDA = RAIZ / "data/cache/arte-3d/rodizio-adulto/comida"
rng = np.random.default_rng(7)


def ruido(h: int, w: int, celula: float, anis: tuple = (1.0, 1.0), oitavas: int = 4) -> np.ndarray:
    """Ruído suave entre 0 e 1, que repete nas bordas."""
    soma, peso, total = np.zeros((h, w)), 1.0, 0.0
    for o in range(oitavas):
        ch, cw = max(2, int(h / (celula * anis[0]) * 2**o)), max(2, int(w / (celula * anis[1]) * 2**o))
        g = rng.random((ch, cw))
        y, x = np.linspace(0, ch, h, endpoint=False), np.linspace(0, cw, w, endpoint=False)
        y0, x0 = y.astype(int), x.astype(int)
        fy, fx = (y - y0)[:, None], (x - x0)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        y1, x1 = (y0 + 1) % ch, (x0 + 1) % cw
        a = g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x1)] * fx
        b = g[np.ix_(y1, x0)] * (1 - fx) + g[np.ix_(y1, x1)] * fx
        soma += peso * (a * (1 - fy) + b * fy)
        total += peso
        peso *= 0.5
    return soma / total


def passo(x: np.ndarray, a: float, b: float) -> np.ndarray:
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def cor(*c: float) -> np.ndarray:
    return np.array(c)[None, None, :]


def mist(a: np.ndarray, b: np.ndarray, k: np.ndarray) -> np.ndarray:
    return a * (1 - k[..., None]) + b * k[..., None]


def salvar(
    nome: str,
    rgb: np.ndarray,
    altura: np.ndarray | None = None,
    forca: float = 3.0,
    rug: np.ndarray | None = None,
) -> None:
    Image.fromarray((np.clip(rgb, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(
        SAIDA / f"{nome}.jpg", quality=92
    )
    if altura is not None:
        dx = (np.roll(altura, -1, 1) - np.roll(altura, 1, 1)) * forca * altura.shape[1] / 64
        dy = (np.roll(altura, -1, 0) - np.roll(altura, 1, 0)) * forca * altura.shape[0] / 64
        n = np.dstack([-dx, dy, np.ones_like(dx)])
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(SAIDA / f"{nome}_nrm.jpg", quality=92)
    if rug is not None:
        r = np.clip(rug, 0, 1)
        Image.fromarray((np.dstack([np.ones_like(r), r, np.zeros_like(r)]) * 255).astype(np.uint8)).save(
            SAIDA / f"{nome}_rug.jpg", quality=92
        )


def crosta(h: int, w: int) -> tuple[np.ndarray, np.ndarray]:
    """Crosta de churrasco: marrom-avermelhado com pontos queimados e sal."""
    n1, n2, n3 = ruido(h, w, 160), ruido(h, w, 40), ruido(h, w, 12)
    c = mist(cor(0.20, 0.052, 0.018) * np.ones((h, w, 1)), cor(0.36, 0.115, 0.035), passo(n1, 0.35, 0.7))
    c = mist(c, cor(0.085, 0.022, 0.010), passo(n2, 0.52, 0.75) * 0.8)
    c = mist(c, cor(0.025, 0.010, 0.006), passo(n2 * 0.6 + n1 * 0.4, 0.60, 0.72))
    c *= (0.75 + 0.5 * n3)[..., None]
    return c, n2 * 0.6 + n3 * 0.4


def ruido3d(p: np.ndarray, celula: float, oitavas: int = 4) -> np.ndarray:
    """Ruído avaliado no ponto 3D da superfície: a textura não estica onde o UV aperta."""

    def h(i: np.ndarray) -> np.ndarray:
        v = np.sin(i[..., 0] * 127.1 + i[..., 1] * 311.7 + i[..., 2] * 74.7) * 43758.5453
        return v - np.floor(v)

    soma, peso, total = 0.0, 1.0, 0.0
    for o in range(oitavas):
        q = p / celula * 2**o + 17.3 * o
        i = np.floor(q)
        f = q - i
        f = f * f * (3 - 2 * f)
        r = 0.0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (
                        (f[..., 0] if dx else 1 - f[..., 0])
                        * (f[..., 1] if dy else 1 - f[..., 1])
                        * (f[..., 2] if dz else 1 - f[..., 2])
                    )
                    r = r + w * h(i + np.array([dx, dy, dz]))
        soma = soma + peso * r
        total += peso
        peso *= 0.5
    return soma / total


def superficie_picanha(semente: int, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """A mesma conta de geoPicanha em objetos.js. Mudou lá, muda aqui."""

    def r3(x, y, z):  # noqa: ANN001, ANN202
        return (
            np.sin(x * 3.1 + y * 1.7) + np.sin(y * 4.3 + z * 2.3 + 1.3) + np.sin(z * 3.7 + x * 2.9 + 4.1)
        ) / 3

    abre = np.radians(138)
    ang = -abre + 2 * abre * u
    ponta = np.sqrt(np.maximum(0, 1 - np.abs(2 * u - 1) ** 7))
    f = v * 2 * np.pi
    c, s = -np.cos(f), -np.sin(f)
    sup = lambda x: np.sign(x) * np.abs(x) ** 0.62  # noqa: E731
    n = 1 + 0.16 * r3(u * 5 + semente * 3, v * 5, semente * 7) + 0.05 * r3(u * 17, v * 15, semente)
    r = 0.034 + sup(c) * 0.0245 * ponta * n
    y = sup(s) * 0.034 * ponta * n * (0.92 + 0.12 * np.sin(u * 4 + semente))
    return np.stack([y, np.sin(ang) * r, np.cos(ang) * r - 0.018], -1)


def peca_picanha() -> None:
    """Peça dobrada em C no espeto: crosta de brasa por fora, capa de gordura dourada no arco de fora."""
    n = 1024
    u, v = np.meshgrid((np.arange(n) + 0.5) / n, 1 - (np.arange(n) + 0.5) / n)
    for semente in (1, 2, 3):
        p = superficie_picanha(semente, u, v)
        grande, medio, fino = ruido3d(p, 0.030), ruido3d(p + 1, 0.009), ruido3d(p + 2, 0.0025, 3)
        c = mist(
            cor(0.155, 0.040, 0.015) * np.ones((n, n, 1)), cor(0.27, 0.082, 0.026), passo(grande, 0.35, 0.65)
        )
        c = mist(c, cor(0.060, 0.017, 0.008), passo(medio, 0.50, 0.70) * 0.85)
        c = mist(c, cor(0.015, 0.007, 0.005), passo(medio * 0.5 + grande * 0.5, 0.58, 0.68))
        raio = np.hypot(p[..., 1], p[..., 2] + 0.018) + (medio - 0.5) * 0.006
        gord = passo(raio, 0.0470, 0.0505)
        cg = mist(
            cor(0.50, 0.235, 0.065) * np.ones((n, n, 1)), cor(0.72, 0.46, 0.19), passo(grande, 0.40, 0.68)
        )
        cg = mist(cg, cor(0.17, 0.048, 0.013), passo(medio, 0.50, 0.72) * 0.9)
        corte = np.abs(((p[..., 0] + p[..., 1] * 0.25) / 0.0125) % 1 - 0.5)
        cg = mist(cg, cor(0.20, 0.060, 0.018), (1 - passo(corte, 0.03, 0.10)) * 0.75)
        c = mist(c, cg, gord) * (0.72 + 0.56 * fino)[..., None]
        ponta = np.sqrt(
            np.maximum(0, 1 - np.abs(2 * u - 1) ** 7)
        )  # no polo da ponta o UV converge: cor lisa, sem estrela
        c = mist(c, cor(0.20, 0.058, 0.020) * np.ones((n, n, 1)), 1 - passo(ponta, 0.35, 0.85))
        sal = passo(ruido3d(p + 5, 0.0011, 1), 0.93, 0.97) * 0.75 * passo(ponta, 0.5, 0.9)
        c = mist(c, cor(0.80, 0.74, 0.66), sal)
        rug = np.clip(0.20 + 0.45 * medio + 0.25 * sal, 0, 1)  # partes úmidas de gordura brilham
        salvar(
            f"picanha{semente}",
            c,
            fino * 0.5 + medio * 0.6 - gord * 0.25 * (1 - passo(corte, 0.03, 0.10)),
            0.55,
            rug,
        )


def fatia_picanha() -> None:
    """Face cortada da fatia, no quadrado -1..1: meia-lua com gordura no arco de cima, miolo rosado."""
    n = 1024
    y, x = np.mgrid[0:n, 0:n] / n * 2 - 1
    y = -y
    n1, n2 = ruido(n, n, 120), ruido(n, n, 24, (1.0, 3.2))
    fora = np.hypot(x, (y + 0.45) / 1.32) + (n1 - 0.5) * 0.04  # arco de cima
    base = y + 0.62 + (n1 - 0.5) * 0.06
    borda = np.minimum(1 - fora, np.minimum(base, 1.0))
    c = mist(cor(0.33, 0.066, 0.040) * np.ones((n, n, 1)), cor(0.23, 0.040, 0.024), passo(n2, 0.35, 0.7))
    c = mist(c, cor(0.50, 0.150, 0.090), passo(ruido(n, n, 18, (1.0, 5.0)), 0.6, 0.8) * 0.5)
    c = mist(c, cor(0.20, 0.070, 0.032), 1 - passo(borda, 0.06, 0.42))
    c = mist(c, cor(0.060, 0.020, 0.010), 1 - passo(borda, 0.02, 0.12))
    gord = passo(fora, 0.74, 0.79) * passo(y + 0.25, 0.0, 0.22)
    cg = mist(cor(0.66, 0.42, 0.18) * np.ones((n, n, 1)), cor(0.50, 0.25, 0.08), passo(n1, 0.45, 0.7))
    cg = mist(cg, cor(0.30, 0.11, 0.03), passo(fora, 0.93, 0.985))
    c = mist(c, cg, gord)
    sal = passo(ruido(n, n, 6, oitavas=1), 0.91, 0.96) * 0.6
    salvar("fatia", mist(c, cor(0.9, 0.86, 0.8), sal), n2 * 0.6 + n1 * 0.3 + gord * 0.3, 1.4, 0.22 + 0.3 * n1)


def linguica() -> None:
    h, w = 512, 1024
    n1, n2, n3 = ruido(h, w, 120), ruido(h, w, 26), ruido(h, w, 9)
    c = mist(cor(0.235, 0.048, 0.018) * np.ones((h, w, 1)), cor(0.33, 0.085, 0.030), passo(n1, 0.35, 0.7))
    c = mist(c, cor(0.46, 0.19, 0.085), passo(n3, 0.68, 0.84) * 0.45)
    c = mist(c, cor(0.16, 0.040, 0.016), passo(n2, 0.55, 0.75) * 0.7)
    x = np.arange(w)[None, :] / w + (np.arange(h)[:, None] / h - 0.5) * 0.12
    marca = 1 - passo(np.abs(((x * 7) % 1) - 0.5) + (n2 - 0.5) * 0.06, 0.055, 0.11)
    c = mist(c, cor(0.050, 0.016, 0.008), marca * 0.85)
    salvar("linguica", c, n3 * 0.5 + n2 * 0.3 - marca * 0.25, 1.2, 0.20 + 0.25 * n2 + 0.2 * marca)


def frango() -> None:
    h, w = 1024, 1024
    n1, n2, n3 = ruido(h, w, 150), ruido(h, w, 36), ruido(h, w, 10)
    c = mist(cor(0.46, 0.170, 0.035) * np.ones((h, w, 1)), cor(0.62, 0.270, 0.060), passo(n1, 0.35, 0.7))
    c = mist(c, cor(0.20, 0.052, 0.012), passo(n2 * 0.6 + n1 * 0.4, 0.45, 0.70) * 0.9)
    c = mist(c, cor(0.09, 0.028, 0.010), passo(n2, 0.70, 0.84) * 0.8)
    salvar("frango", c * (0.8 + 0.4 * n3)[..., None], n3 * 0.25 + n2 * 0.5, 0.8, 0.22 + 0.3 * n2)


def pudim() -> None:
    """v de cima (0) para baixo (1): calda no topo, escorrendo pela lateral, e o creme com furinhos."""
    h, w = 1024, 2048
    v = (np.arange(h) / h)[:, None] * np.ones((1, w))
    n1, n2 = ruido(h, w, 220), ruido(h, w, 50)
    creme = mist(cor(0.86, 0.58, 0.22) * np.ones((h, w, 1)), cor(0.92, 0.68, 0.32), passo(n1, 0.35, 0.7))
    furos = passo(ruido(h, w, 15, oitavas=2), 0.76, 0.84)
    creme = mist(creme, cor(0.55, 0.30, 0.085), furos * 0.8)
    onda = ruido(1, w, 90, oitavas=3)[0]
    linha = 0.50 + 0.42 * np.clip((onda - 0.42) * 2.2, 0, 1)  # até onde a calda desce em cada ângulo
    calda = 1 - passo(v - linha[None, :], -0.03, 0.02)
    cc = mist(cor(0.30, 0.085, 0.012) * np.ones((h, w, 1)), cor(0.46, 0.160, 0.022), passo(n2, 0.4, 0.7))
    fina = passo(v, 0.48, 0.60) * 0.35  # na lateral a calda é mais fina
    cc = mist(cc, cor(0.66, 0.30, 0.06), fina)
    salvar(
        "pudim", mist(creme, cc, calda), calda * 0.5 - furos * 0.35 * (1 - calda), 0.9, 0.40 - 0.34 * calda
    )


def piso() -> None:
    """Lajota de barro, para a vista de cima (no resto do vídeo o piso é o do panorama)."""
    n, k = 1024, 4
    y, x = np.mgrid[0:n, 0:n] / n * k
    tom = rng.random((k, k))[y.astype(int) % k, x.astype(int) % k]
    bx, by = np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1)
    rejunte = 1 - passo(np.minimum(bx, by) + (ruido(n, n, 30) - 0.5) * 0.012, 0.014, 0.028)
    c = cor(0.36, 0.135, 0.055) * (0.72 + 0.5 * tom[..., None]) * (0.75 + 0.5 * ruido(n, n, 90))[..., None]
    salvar(
        "piso",
        mist(c, cor(0.16, 0.085, 0.05), rejunte),
        ruido(n, n, 24) * 0.2 - rejunte * 0.6,
        1.0,
        0.42 + 0.35 * rejunte,
    )


def rotulo() -> None:
    im = Image.new("RGB", (512, 512), "#efe3c6")
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, 493, 493), outline="#7a2a1a", width=8)
    d.rectangle((34, 34, 477, 477), outline="#b98a3a", width=3)
    for i in range(5):  # cacho de uva desenhado com círculos
        for j in range(5 - i):
            x, y = 256 + (j - (4 - i) / 2) * 44, 150 + i * 38
            d.ellipse((x - 23, y - 23, x + 23, y + 23), fill="#5b1730", outline="#3a0d1e", width=3)
    d.line((256, 130, 262, 88), fill="#5a3a1a", width=9)
    d.ellipse((262, 78, 330, 118), fill="#4f6b2a")
    for y, w in ((372, 150), (398, 110), (424, 130)):
        d.line((256 - w, y, 256 + w, y), fill="#7a2a1a", width=5)
    im.save(SAIDA / "rotulo.jpg", quality=93)


SAIDA.mkdir(parents=True, exist_ok=True)
for f in (peca_picanha, fatia_picanha, linguica, frango, pudim, piso, rotulo):
    f()
print("ok", SAIDA)
