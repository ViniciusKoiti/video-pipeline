"""Íris do cliente maior e mais escura (v2), a partir da textura do elenco. Não altera o original."""
from pathlib import Path

import numpy as np
from PIL import Image

P = Path(__file__).resolve().parents[1] / "pacotes/rodizio-adulto/peles"
im = np.asarray(Image.open(P / "cliente_olho.png").convert("RGBA")).astype(np.float32)
yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32)
sai = im.copy()
R, K = 119.0, 1.20
for cx, cy in ((297, 726), (721, 304)):
    d = np.hypot(xx - cx, yy - cy)
    k = np.clip((d / R - K) / 0.35, 0, 1)
    fator = (1 / K) * (1 - k) + k  # dentro da íris amplia; volta ao normal na esclera
    x, y = np.clip(cx + (xx - cx) * fator, 0, 1023), np.clip(cy + (yy - cy) * fator, 0, 1023)
    novo = im[y.round().astype(int), x.round().astype(int)]
    escuro = 1 - 0.42 * np.clip((R * K + 3 - d) / 8, 0, 1)
    novo[..., :3] *= escuro[..., None]
    pupila = np.clip((R * K * 0.42 - d) / 6, 0, 1)[..., None]
    novo[..., :3] = novo[..., :3] * (1 - pupila) + 10 * pupila
    m = d < R * 1.6
    sai[m] = novo[m]
Image.fromarray(sai.clip(0, 255).astype(np.uint8)).save(P / "cliente_olho_v2.png")
