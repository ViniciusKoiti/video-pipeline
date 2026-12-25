"""Converte modelos do Downtown City MegaKit (Quaternius, CC0, versão Standard grátis) em malhas compactas.

Uso: python3 preparar_quaternius.py <pasta com Exports/ e Textures/ extraídos do zip> [modelo ...]
Lê só os .gltf/.bin (glTF Godot) e as texturas de cor base; grava em arte/quaternius/:
  malhas/<modelo>.npz  (posição, normal, uv e índices por material)
  texturas/<nome>.jpg  (cor base reduzida a 1024 px; RGBA fica em PNG)
  License_Standard.txt (cópia do arquivo de licença do pacote)
O vidro (MI_Glass, com transparência) não é gravado: o interior falso das janelas aparece direto.
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "arte" / "quaternius"
MODELOS = [
    "Building_Small_1",
    "Building_Medium_2_001",
    "Building_Large_2",
    "Sidewalk_NoCurb_3m",
    "Street_2Lane_noSidewalk",
    "Prop_Bollard",
    "Brick_Plain_3",
    "Brick_Window_Square_Single",
    "Floor_4x4",
    "Roof_4x4",
    "Metal_Plain_3",
    "Metal_Column_Center",
]
COMP = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def ler(d, buf, i):
    a = d["accessors"][i]
    v = d["bufferViews"][a["bufferView"]]
    n = NCOMP[a["type"]]
    dt = COMP[a["componentType"]]
    off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    arr = np.frombuffer(buf, dt, a["count"] * n, off)
    return arr.reshape(a["count"], n) if n > 1 else arr


def textura(src, nome):
    """Devolve o nome do arquivo gravado em texturas/ para a cor base."""
    dst_dir = OUT / "texturas"
    dst_dir.mkdir(parents=True, exist_ok=True)
    im = Image.open(src)
    if max(im.size) > 1024:
        im = im.resize(
            (1024, 1024) if im.size[0] == im.size[1] else (1024, max(1, im.size[1] * 1024 // im.size[0])),
            Image.LANCZOS,
        )
    if im.mode == "RGBA" and nome.startswith("T_Street"):
        arq = nome + ".png"
        im.save(dst_dir / arq)
    else:
        arq = nome + ".jpg"
        im.convert("RGB").save(dst_dir / arq, quality=92)
    return arq


def converter(raiz, nome):
    pasta = raiz / "Exports" / "glTF (Godot)"
    d = json.loads((pasta / (nome + ".gltf")).read_text())
    buf = (pasta / d["buffers"][0]["uri"]).read_bytes()
    grupos = {}
    for m in d["meshes"]:
        for p in m["primitives"]:
            mat = d["materials"][p["material"]]
            if mat["name"] == "MI_Glass":
                continue
            pbr = mat["pbrMetallicRoughness"]
            if "baseColorTexture" in pbr:
                img = d["images"][d["textures"][pbr["baseColorTexture"]["index"]]["source"]]
                tex = textura(raiz / "Textures" / img["uri"], Path(img["uri"]).stem)
            else:
                tex = None
            g = grupos.setdefault(
                mat["name"],
                {
                    "tex": tex,
                    "cor": pbr.get("baseColorFactor", [1, 1, 1, 1]),
                    "pos": [],
                    "nrm": [],
                    "uv": [],
                    "idx": [],
                    "base": 0,
                },
            )
            pos = ler(d, buf, p["attributes"]["POSITION"])
            nrm = ler(d, buf, p["attributes"]["NORMAL"])
            uv = (
                ler(d, buf, p["attributes"]["TEXCOORD_0"])
                if "TEXCOORD_0" in p["attributes"]
                else np.zeros((len(pos), 2), "f4")
            )
            idx = ler(d, buf, p["indices"]).astype("u4") + g["base"]
            g["pos"].append(pos)
            g["nrm"].append(nrm)
            g["uv"].append(uv)
            g["idx"].append(idx)
            g["base"] += len(pos)
    meta = []
    dados = {}
    for i, (mname, g) in enumerate(grupos.items()):
        meta.append({"material": mname, "textura": g["tex"], "cor": g["cor"]})
        dados[f"g{i}_pos"] = np.concatenate(g["pos"]).astype("f4")
        dados[f"g{i}_nrm"] = np.concatenate(g["nrm"]).astype("f4")
        dados[f"g{i}_uv"] = np.concatenate(g["uv"]).astype("f4")
        dados[f"g{i}_idx"] = np.concatenate(g["idx"]).astype("u4")
    (OUT / "malhas").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "malhas" / (nome + ".npz"), meta=np.array(json.dumps(meta)), **dados)
    return sum(len(v) // 3 for k, v in dados.items() if k.endswith("_idx"))


if __name__ == "__main__":
    raiz = Path(sys.argv[1])
    nomes = sys.argv[2:] or MODELOS
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy(raiz / "License_Standard.txt", OUT / "License_Standard.txt") if (
        raiz / "License_Standard.txt"
    ).exists() else None
    for n in nomes:
        print(n, converter(raiz, n), "triângulos")
