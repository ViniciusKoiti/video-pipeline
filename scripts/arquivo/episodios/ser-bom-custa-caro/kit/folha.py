"""Folha de quadros de um lote: o começo, a leitura e o fim de cada cena, tirados do `review` do kit.

Uma linha por cena do kit, na ordem do `content.json`, com o id da cena no canto. Uso, da raiz do auto-play:

    python3 data/episodes/ser-bom-custa-caro/kit/folha.py <lote> [pasta do review]   # sem -I: o Pillow vem do site do usuário

Sem a pasta, usa a execução mais recente em `out/production/` cujo `content.json` tem as mesmas cenas do lote.
Grava `folha-<lote>.jpg` ao lado deste arquivo.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

KIT = Path(__file__).resolve().parent
W, H, GAP = 480, 270, 6


def execucao(lote: str, ids: list[str]) -> Path:
    for d in sorted((KIT / "out" / "production").iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        c = d / "content.json"
        if c.exists() and [s["id"] for s in json.loads(c.read_text())["scenes"]] == ids:
            return d
    raise SystemExit(f"nenhum review do lote {lote} em out/production/")


def quadro(pasta: Path, cid: str, tipo: str) -> Path | None:
    achados = sorted(pasta.glob(f"*-{cid}-{tipo}-f*.png"))
    return achados[0] if achados else None


def main() -> None:
    lote = sys.argv[1]
    ids = [s["id"] for s in json.loads((KIT / "lotes" / lote / "content.json").read_text())["scenes"]]
    pasta = Path(sys.argv[2]) if len(sys.argv) > 2 else execucao(lote, ids)
    folha = Image.new("RGB", (3 * W + 2 * GAP, len(ids) * (H + GAP) - GAP), "white")
    desenho = ImageDraw.Draw(folha)
    for n, cid in enumerate(ids):
        for k, tipo in enumerate(("start", "read", "end")):
            f = quadro(pasta, cid, tipo) or (quadro(pasta, cid, "detail") if tipo == "read" else None)
            if f is None:
                continue
            x, y = k * (W + GAP), n * (H + GAP)
            folha.paste(Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS), (x, y))
            if k == 0:
                desenho.rectangle((x, y, x + 8 + 7 * len(cid), y + 16), fill="black")
                desenho.text((x + 4, y + 2), cid, fill="white")
    alvo = KIT / f"folha-{lote}.jpg"
    folha.save(alvo, quality=85)
    print(f"{alvo} ({len(ids)} cenas, de {pasta.name})")


if __name__ == "__main__":
    main()
