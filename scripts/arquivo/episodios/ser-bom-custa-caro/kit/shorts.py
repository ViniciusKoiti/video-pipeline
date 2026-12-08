"""Prova parada da tela dos Shorts do ser-bom-custa-caro (9:16), pedido do dono em 2026-11-24: o título bem grande no
alto, a pixel art do longo no meio e um vídeo satisfatório (CC BY) embaixo, com molduras douradas em degraus.

    python3 data/episodes/ser-bom-custa-caro/kit/shorts.py <pasta do review do lote miniatura>
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gancho import CLIPE, CLIPE_INI, FUNDO, HERE, moldura, quadro, titulo_img  # noqa: E402

W, H = 1080, 1920
TIT = (60, 330)            # topo e altura máxima do título
PIX = (36, 420, 1008, 567)  # x, y, w, h da pixel art (16:9)
JAN = (36, 1035, 1008, 840)  # o satisfatório
LOTES = dict(line.split(" ", 1) for line in (HERE / "renders.txt").read_text().splitlines() if not line.startswith("kit "))

# Short: (cena do título, lote, segundo dentro do lote para o quadro da prova)
PROVAS = {"short1": ("t-short1", "abertura", 3.0), "short2": ("t-short2", "painel", 33.0), "short3": ("t-short3", "painel", 72.0)}


def tela(pasta, cena, lote, t):
    img = Image.new("RGB", (W, H), FUNDO)
    pix = quadro(Path(LOTES[lote]), t).resize((PIX[2], PIX[3]), Image.LANCZOS)
    img.paste(pix, PIX[:2])
    q = quadro(CLIPE, CLIPE_INI + 5)
    q = q.resize((JAN[2], round(q.height * JAN[2] / q.width)))
    top = (q.height - JAN[3]) // 2
    img.paste(q.crop((0, top, JAN[2], top + JAN[3])), JAN[:2])
    moldura(img, PIX); moldura(img, JAN)
    tt = titulo_img(pasta, cena, W - 80)
    if tt.height > TIT[1]:
        tt = tt.resize((round(tt.width * TIT[1] / tt.height), TIT[1]), Image.NEAREST)
    img.paste(tt, ((W - tt.width) // 2, TIT[0] + (TIT[1] - tt.height) // 2), tt)
    return img


if __name__ == "__main__":
    pasta = Path(sys.argv[1])
    out = HERE / "gancho"
    ims = [tela(pasta, *v) for v in PROVAS.values()]
    for nome, im in zip(PROVAS, ims):
        im.save(out / f"short-{nome}.jpg", quality=92)
    folha = Image.new("RGB", (W * 3 // 2, H // 2))
    for i, im in enumerate(ims):
        folha.paste(im.resize((W // 2, H // 2)), (i * W // 2, 0))
    folha.save(out / "folha-shorts.jpg", quality=90)
