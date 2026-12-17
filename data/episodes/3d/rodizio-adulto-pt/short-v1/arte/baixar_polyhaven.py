"""Baixa do Poly Haven (CC0, https://polyhaven.com/license) o que a cena usa: HDRI, modelos e texturas.

Uso, na raiz: python3 -I data/episodes/3d/rodizio-adulto-pt/short-v1/arte/baixar_polyhaven.py
Grava em data/cache/arte-3d/polyhaven/<tipo>/<id>/ com origem.json (URL e md5 que a API informa).
"""

import hashlib
import json
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[6]
DEST = RAIZ / "data" / "cache" / "arte-3d" / "polyhaven"
HDRIS = {"warm_restaurant_night": "4k"}
MODELOS = {"dining_chair_02": "1k"}
TEXTURAS = {"oak_wood_planks": "2k", "rough_linen": "1k"}
MAPAS = ("Diffuse", "nor_gl", "Rough")


def abrir(url: str) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": "asset-fetch"})
    with urllib.request.urlopen(pedido, timeout=120) as r:
        return r.read()


def salvar(info: dict, caminho: Path, registro: list) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if not caminho.exists():
        dados = abrir(info["url"])
        if hashlib.md5(dados).hexdigest() != info["md5"]:
            raise SystemExit(f"md5 não bate: {info['url']}")
        caminho.write_bytes(dados)
    registro.append({"url": info["url"], "md5": info["md5"], "arquivo": str(caminho.relative_to(DEST))})


def main() -> None:
    registro: list = []
    for nome, res in HDRIS.items():
        f = json.loads(abrir(f"https://api.polyhaven.com/files/{nome}"))
        salvar(f["hdri"][res]["hdr"], DEST / "hdris" / f"{nome}_{res}.hdr", registro)
    for nome, res in MODELOS.items():
        f = json.loads(abrir(f"https://api.polyhaven.com/files/{nome}"))["gltf"][res]["gltf"]
        salvar(f, DEST / "modelos" / nome / f"{nome}.gltf", registro)
        for rel, extra in f["include"].items():
            salvar(extra, DEST / "modelos" / nome / rel, registro)
    for nome, res in TEXTURAS.items():
        f = json.loads(abrir(f"https://api.polyhaven.com/files/{nome}"))
        for mapa in MAPAS:
            if mapa in f:
                salvar(f[mapa][res]["jpg"], DEST / "texturas" / nome / f"{mapa}.jpg", registro)
    (DEST / "origem.json").write_text(json.dumps(registro, indent=1))
    print(len(registro), "arquivos")


main()
