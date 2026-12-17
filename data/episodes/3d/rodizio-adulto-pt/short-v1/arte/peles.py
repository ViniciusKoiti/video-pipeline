"""Peles, olhos e roupas do elenco: misturas das texturas do sistema do MakeHuman (CC0 declarado em cada
arquivo) e da pele da Mindfront (CC0 escrito na própria imagem), no mesmo UV hm08. A barba do garçom é
desenhada aqui.

Uso, na raiz: <python com pillow e numpy> data/episodes/3d/rodizio-adulto-pt/short-v1/arte/peles.py Grava
data/cache/arte-3d/rodizio-adulto/peles/*.png
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parents[6]
PELES = RAIZ / "data/cache/blender-mpfb/mpfb/data/skins"
SAIDA = RAIZ / "data/cache/arte-3d/rodizio-adulto/peles"
JOVEM = PELES / "young_caucasian_male2/young_lightskinned_male_diffuse2.png"
MEIA = PELES / "middleage_caucasian_male/middleage_lightskinned_male_diffuse.png"
NEGRO = PELES / "mindfront_skin_male_african_middleage/skin_male_african_middleage.png"


def ler(p: Path) -> np.ndarray:
    return (np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0) ** 2.2


def gravar(a: np.ndarray, nome: str) -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(SAIDA / nome)


def borrar(a: np.ndarray, raio: float) -> np.ndarray:
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(raio))
    return np.asarray(im, dtype=np.float32) / 255.0


def mascara_barba(h: int, w: int) -> np.ndarray:
    """Barba e bigode no UV do rosto, que está deitado (boca em x 0,908 e y 0,5185; o queixo aponta para a
    direita)."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, dy = x / w, np.abs(y / h - 0.5185)
    inicio = np.where(dy > 0.06, 0.882 - (dy - 0.06) * 0.55, 0.882)  # sobe pela costeleta
    m = (
        np.clip((x - inicio) / 0.008, 0, 1)
        * np.clip((0.142 - dy) / 0.02, 0, 1)
        * np.clip((0.988 - x) / 0.02, 0, 1)
    )
    labios = np.clip((((x - 0.908) / 0.0155) ** 2 + (dy / 0.027) ** 2 - 0.85) / 0.5, 0, 1)
    return m * labios


def main() -> None:
    jovem, meia, negro = ler(JOVEM), ler(MEIA), ler(NEGRO)
    fora = (negro.sum(axis=2) < 0.004)[..., None]  # fora das ilhas do UV a textura é preta
    negro = np.where(fora, meia * np.array([0.35, 0.2, 0.13]), negro)

    n = jovem.shape[0]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    vermelho = meia[..., 0] > meia[..., 1] * 3.2  # só as ilhas vermelhas: a mão fica encostada nelas no UV
    boca = (
        ((x > 0.745) & (x < 0.94) & (y > 0.845)) | ((x < 0.16) & (y > 0.35) & (y < 0.47))
    ) & vermelho  # céu da boca
    for a in (jovem, meia, negro):
        a[boca] *= np.array([0.10, 0.06, 0.06], np.float32)

    cliente = jovem * np.array([1.0, 0.97, 1.02], np.float32) * 0.86 + negro * 0.14
    gravar(cliente, "cliente.png")

    garcom = meia * 0.36 + negro * 0.64
    rng = np.random.default_rng(11)
    densidade = borrar(mascara_barba(n, n), 11) * 0.97
    fios = borrar(
        rng.random((n, n)).astype(np.float32), 0.9
    )  # pelo curto: ruído fino, com falhas largas e suaves
    fios = np.clip((fios - fios.mean()) / fios.std() * 0.28 + 1, 0.3, 1.7)
    falhas = borrar(borrar(rng.random((n, n)).astype(np.float32), 14) ** 1, 4)
    falhas = np.clip((falhas - falhas.mean()) / falhas.std() * 0.10 + 0.95, 0.7, 1.0)
    k = 1 - densidade * falhas * (1 - np.clip(0.19 * fios, 0.05, 0.6))
    garcom = garcom * k[..., None] + np.array([0.006, 0.005, 0.005]) * densidade[..., None]
    gravar(garcom, "garcom.png")
    print("ok", SAIDA)


main()


def relevo() -> None:
    """Normal e brilho da pele (Mindfront, CC0) em JPG menor; o brilho vira rugosidade no canal verde."""
    origem = PELES / "mindfront_skin_male_african_middleage/skin_male_african_middleage"
    for nome in ("cliente", "garcom"):
        n = Image.open(f"{origem}_NRM.png").convert("RGB")
        n.save(SAIDA / f"{nome}_nrm.jpg", quality=93)
        e = (
            np.asarray(Image.open(f"{origem}_SPEC.png").convert("L").resize((1024, 1024)), dtype=np.float32)
            / 255
        )
        r = np.clip(0.80 - 0.45 * e, 0.36, 0.85)
        Image.fromarray(
            np.stack([np.ones_like(r), r, np.zeros_like(r)], -1).__mul__(255).astype(np.uint8)
        ).save(SAIDA / f"{nome}_rug.jpg", quality=92)
        print(nome, n.size, "spec media", round(float(e.mean()), 3))


relevo()


def olhos() -> None:
    """O olho castanho do MakeHuman é vermelho: a íris ganha castanho de verdade e o branco perde o tom
    rosado."""
    a = ler(RAIZ / "data/cache/blender-mpfb/mpfb/data/eyes/materials/brown_eye.png")
    alfa = np.asarray(
        Image.open(RAIZ / "data/cache/blender-mpfb/mpfb/data/eyes/materials/brown_eye.png").convert("RGBA")
    )[..., 3]
    n = a.shape[0]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    iris = np.zeros((n, n), np.float32)
    dist = np.full((n, n), 9.0, np.float32)
    for cx, cy in ((0.7043, 0.2968), (0.2895, 0.7085)):  # centros medidos na textura
        d = np.hypot(x - cx, y - cy)
        dist = np.minimum(dist, d)
        iris = np.maximum(iris, np.clip((0.117 - d) / 0.006, 0, 1))
    lum = a.max(axis=2)
    fibra = np.clip((lum - 0.02) / 0.30, 0, 1)
    for nome, escuro, claro in (
        ("garcom", (0.030, 0.012, 0.005), (0.22, 0.095, 0.032)),
        ("cliente", (0.045, 0.020, 0.008), (0.40, 0.20, 0.070)),
    ):
        perto = np.clip(1.25 - np.abs(dist - 0.062) / 0.055, 0, 1)[..., None]
        cor = (
            np.array(escuro)
            + (np.array(claro) - np.array(escuro)) * np.clip(fibra * 1.1 + 0.18, 0, 1)[..., None] * perto
        )
        pupila = np.clip((0.040 - dist) / 0.004, 0, 1)[..., None]
        cor = cor * (1 - pupila) + 0.002 * pupila
        cinza = a.mean(axis=2, keepdims=True)
        branco = (a * 0.45 + cinza * 0.55) * np.array([1.02, 1.0, 0.97]) * 0.92
        img = cor * iris[..., None] + branco * (1 - iris[..., None])
        rgba = np.dstack([(np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), alfa])
        Image.fromarray(rgba).resize((1024, 1024)).save(SAIDA / f"{nome}_olho.png")


def camisa_cliente() -> None:
    """A camisa listrada do male_casualsuit03 (CC0) vira azul com risca fina; a calça fica como está."""
    a = ler(
        RAIZ / "data/cache/blender-mpfb/mpfb/data/clothes/male_casualsuit03/male_casualsuit03_diffuse.png"
    )
    lum = a @ np.array([0.3, 0.55, 0.15], np.float32)
    n = a.shape[0]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    calca = ((x > 0.055) & (x < 0.445) & (y < 0.59)) | ((x > 0.44) & (x < 0.825) & (y < 0.585))
    tira = ((x < 0.145) & (y > 0.26)) | ((x > 0.435) & (x < 0.476) & (y > 0.29)) | ((x > 0.79) & (y > 0.2))
    azul = a[..., 2] > a[..., 0] * 1.04
    manga = ~(calca & azul) & ~(calca & ~tira)
    risca = np.clip((borrar(lum, 1.2) - 0.03) / 0.35, 0, 1)
    botao = np.clip((lum - 0.42) / 0.2, 0, 1)[..., None]
    nova = (
        np.array([0.030, 0.115, 0.36]) * (0.92 + 2.0 * np.clip(lum, 0, 0.05))[..., None]
        + np.array([0.016, 0.03, 0.05]) * risca[..., None]
    )
    nova = nova * (1 - botao) + 0.7 * botao
    gravar(np.where(manga[..., None], nova, a * 0.8), "cliente_roupa.png")


def roupa_garcom() -> None:
    """A roupa do male_casualsuit01 (CC0) vira uniforme: camisa branca, colete escuro no tronco e calça
    preta. A dobra do pano vem da própria textura, dividida pelo tom médio da camisa."""
    a = ler(
        RAIZ / "data/cache/blender-mpfb/mpfb/data/clothes/male_casualsuit01/male_casualsuit01_diffuse.png"
    )
    n = a.shape[0]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    tronco, calca = (x < 0.352) & (y > 0.30), (x > 0.352) & (x < 0.712)
    lum = a @ np.array([0.3, 0.55, 0.15], np.float32)
    dobra = np.clip(lum / np.median(lum[(y > 0.45) & (x < 0.15)]), 0.35, 1.35)[..., None]
    camisa = np.array([0.60, 0.585, 0.56], np.float32) * (0.45 + 0.55 * dobra)
    colete = np.array([0.020, 0.014, 0.013], np.float32) * dobra
    gravar(
        np.where(tronco[..., None], colete, np.where(calca[..., None], a * 0.16, camisa)), "garcom_roupa.png"
    )


olhos()
camisa_cliente()
roupa_garcom()
