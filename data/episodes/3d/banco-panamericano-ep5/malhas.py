"""Carrega malhas do Downtown City MegaKit (CC0) convertidas por preparar_quaternius.py."""

import json
from pathlib import Path

import numpy as np
from PIL import Image

Q = Path(__file__).resolve().parent / "arte" / "quaternius"


def textura(studio, arq):
    if arq not in studio.texturas:
        im = Image.open(Q / "texturas" / arq).convert("RGBA")
        t = studio.ctx.texture(im.size, 4, im.tobytes())
        t.build_mipmaps()
        t.filter = (studio.ctx.LINEAR_MIPMAP_LINEAR, studio.ctx.LINEAR)
        t.anisotropy = 4.0
        studio.texturas[arq] = t
    return studio.texturas[arq]


def carregar(studio, name):
    z = np.load(Q / "malhas" / (name + ".npz"))
    out = []
    for i, m in enumerate(json.loads(str(z["meta"]))):
        vbo = np.hstack([z[f"g{i}_pos"], z[f"g{i}_nrm"], z[f"g{i}_uv"]]).astype("f4")
        va = studio.ctx.vertex_array(
            studio.mp,
            [(studio.ctx.buffer(vbo), "3f 3f 2f", "pos", "nrm", "tex")],
            index_buffer=studio.ctx.buffer(z[f"g{i}_idx"].astype("u4")),
        )
        out.append((va, textura(studio, m["textura"]) if m["textura"] else None, m["cor"]))
    return out
