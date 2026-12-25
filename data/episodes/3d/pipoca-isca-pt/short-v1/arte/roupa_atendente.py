"""Recolore a roupa do garçom (CC0, MakeHuman) para o atendente do cinema: colete vermelho,
camisa e calça pretas.

Uso, em short-v1/: python3 arte/roupa_atendente.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

PELES = Path(__file__).resolve().parents[1] / "pacotes/rodizio-adulto/peles"
a = np.asarray(Image.open(PELES / "garcom_roupa.png").convert("RGB")).astype(float) / 255
lado = a.shape[0]
y, x = np.mgrid[0:lado, 0:lado] / lado
lum = a @ [0.3, 0.55, 0.15]
colete = (x < 0.352) & (y > 0.300)
calca = (x >= 0.352) & (x < 0.712)
camisa = ~colete & ~calca
saida = np.zeros_like(a)
trama = np.clip(lum / np.median(lum[colete]), 0.45, 1.9)[..., None]
saida[colete] = (np.array([0.66, 0.055, 0.06]) * trama**0.8)[colete]
trama = np.clip(lum / np.median(lum[camisa]), 0.3, 1.25)[..., None]
saida[camisa] = (np.array([0.115, 0.11, 0.12]) * trama**1.6)[camisa]
saida[calca] = (np.clip(lum, 0, 1)[..., None] * [0.75, 0.72, 0.75])[calca]
Image.fromarray((np.clip(saida, 0, 1) * 255).astype("uint8")).save(PELES / "atendente_roupa.png")
