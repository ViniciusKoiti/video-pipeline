"""Folha de quadros parados de um lote, a partir dos quadros do `review` do kit (sem render de vídeo). Usa o Pillow do usuário (por isso -P e não -I).

Pega os quadros de leitura (`read`) e de fim (`end`) de cada cena do kit na execução de review mais nova do lote
(ou na pasta passada), põe em grade de duas colunas, com a cena e o segundo do lote em cada quadro, e grava
`lotes/<lote>/folha.jpg`. Rodar da raiz do repositório, depois do review:

    python3 -P data/episodes/e-se-bomba-atomica-pt/kit/folha.py <lote> [pasta-do-review]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE / "public" / "fonts" / "patrick-hand" / "PatrickHand-Regular.ttf"
CELL = (960, 540)


def latest_review(lote: str) -> Path:
    runs = []
    for result in (HERE / "out" / "production").glob("*/result.json"):
        data = json.loads(result.read_text(encoding="utf-8"))
        if data.get("command") == "review" and data.get("success") and str(data.get("contentFile", "")).endswith(f"lotes/{lote}/content.json"):
            runs.append(result.parent)
    if not runs:
        raise SystemExit(f"nenhum review do lote {lote} em out/production/")
    return max(runs, key=lambda p: p.stat().st_mtime)


def main(argv: list[str]) -> int:
    if not argv:
        raise SystemExit(__doc__)
    lote = argv[0]
    run = Path(argv[1]) if len(argv) > 1 else latest_review(lote)
    result = json.loads((run / "result.json").read_text(encoding="utf-8"))
    frames = [a for a in result["artifacts"] if a.get("kind") == "frame" and a.get("state") in ("read", "end")]
    if not frames:  # o result do kit guarda o estado no nome do arquivo
        frames = [a for a in result["artifacts"] if a.get("kind") == "frame" and ("-read-" in a["file"] or "-end-" in a["file"])]
    frames.sort(key=lambda a: a["frame"])
    font = ImageFont.truetype(str(FONT), 34)
    rows = (len(frames) + 1) // 2
    sheet = Image.new("RGB", (CELL[0] * 2, CELL[1] * rows), "#1d211f")
    for k, art in enumerate(frames):
        cell = Image.open(run / art["file"]).convert("RGB").resize(CELL)
        label = f"{art['sceneId'].upper()} · {art['timeSec']:.1f} s"
        draw = ImageDraw.Draw(cell)
        box = draw.textbbox((0, 0), label, font=font)
        draw.rectangle((CELL[0] - box[2] - 28, 8, CELL[0] - 8, box[3] + 22), fill="#000000")
        draw.text((CELL[0] - box[2] - 18, 12), label, font=font, fill="#f4f1e8")
        sheet.paste(cell, ((k % 2) * CELL[0], (k // 2) * CELL[1]))
    target = HERE / "lotes" / lote / "folha.jpg"
    sheet.save(target, quality=88)
    print(f"{len(frames)} quadros de {run.name} -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
