"""Põe os quadros refeitos (n3; n4 no plano de 6,7 s) sobre a cópia da c1 (c2)
e compara os vizinhos das emendas."""

import shutil
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

C = "../../../../cache/tmp-reduflacao/"
ref = [(112, 117), (202, 235), (340, 342), (382, 387), (573, 611), (695, 700), (849, 854), (901, 906)]


def dif(f):
    x, y = [np.asarray(Image.open(f"{C}{p}/{f:05d}.jpg")).astype(int) for p in ("c1", "n3")]
    return f, int(abs(x - y).max())


with ThreadPoolExecutor(4) as e:
    print("maior diferença nos vizinhos:", list(e.map(dif, [f for a, b in ref for f in (a - 1, b + 1)])))
n = 0
for a, b in ref:
    for f in range(a, b + 1):
        shutil.copy(f"{C}{'n4' if a == 202 else 'n3'}/{f:05d}.jpg", f"{C}c2/{f:05d}.jpg")
        n += 1
print(n, "quadros trocados")
