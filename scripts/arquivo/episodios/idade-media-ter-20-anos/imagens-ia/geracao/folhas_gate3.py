"""Folhas de contato do gate 3: todos os ativos do episódio, na ordem da primeira cena em que entram.

Uso (raiz do auto-play): python3 -I data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/folhas_gate3.py

Lê assets/*.json (gravados pelo registrar.py --aplicar) e grava em imagens-ia/gate3/ `folha-NN.jpg` (4 colunas ×
3 linhas, cada quadro com o id do ativo, as cenas e o estado da revisão) e `indice.txt` (id, cenas, arquivo).
Precisa de ffmpeg com drawtext e da fonte DejaVu Sans. Escrito na sessão de 2026-11-15; não aprova nada.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

EP = Path("data/episodes/idade-media-ter-20-anos")
OUT = EP / "imagens-ia" / "gate3"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
COLS, ROWS = 4, 3
CELL_W, CELL_H = 480, 300
EXTS = (".jpg", ".jpeg", ".png", ".webp")


def escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%")


def cell(image: Path, top: str, bottom: str, out: Path) -> None:
    filtro = (
        f"scale={CELL_W - 8}:{CELL_H - 60}:force_original_aspect_ratio=decrease,"
        f"pad={CELL_W}:{CELL_H}:(ow-iw)/2:30:color=0x111111,"
        f"drawtext=fontfile={FONT}:text='{escape(top)}':x=8:y=6:fontsize=18:fontcolor=0xffd400,"
        f"drawtext=fontfile={FONT}:text='{escape(bottom)}':x=8:y=h-24:fontsize=16:fontcolor=white,"
        "format=rgb24"  # mesmo formato em todos: mudar no meio da sequência reinicia o tile do ffmpeg
    )
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(image), "-frames:v", "1", "-vf", filtro,
                    str(out)], check=True)


def ordem_cena(cena: str) -> int:
    return int(cena.lstrip("S")) if cena.lstrip("S").isdigit() else 999


def main() -> int:
    ativos = []
    for js in sorted((EP / "assets").glob("*.json")):
        dados = json.loads(js.read_text(encoding="utf-8"))
        if "license_id" not in dados:
            continue  # music.json e afins não são ativos de imagem
        midia = [js.with_suffix(e) for e in EXTS if js.with_suffix(e).exists()]
        if not midia:
            continue
        cenas = sorted(dados.get("used_in_scenes", []), key=ordem_cena)
        ativos.append((ordem_cena(cenas[0]) if cenas else 999, dados["id"], cenas, dados["review_status"], midia[0]))
    ativos.sort()
    OUT.mkdir(parents=True, exist_ok=True)
    por_folha = COLS * ROWS
    indice = []
    with tempfile.TemporaryDirectory() as tmp:
        for n in range(0, len(ativos), por_folha):
            lote = ativos[n:n + por_folha]
            pasta = Path(tmp) / f"folha-{n // por_folha + 1:02d}"
            pasta.mkdir()
            for i, (_, ident, cenas, estado, midia) in enumerate(lote):
                numero = n + i + 1
                cell(midia, f"{numero}. {ident}", f"{', '.join(cenas)} · {estado}", pasta / f"{i + 1:03d}.png")
                indice.append(f"{numero:3d}  {ident:40s} {', '.join(cenas):28s} {midia.name}")
            for i in range(len(lote), por_folha):  # completa a grade com quadros vazios
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                                f"color=c=0x111111:s={CELL_W}x{CELL_H}", "-frames:v", "1",
                                str(pasta / f"{i + 1:03d}.png")], check=True)
            folha = OUT / f"folha-{n // por_folha + 1:02d}.jpg"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "1", "-i", str(pasta / "%03d.png"),
                            "-vf", f"tile={COLS}x{ROWS}", "-frames:v", "1", "-q:v", "3", str(folha)], check=True)
            print(folha)
    (OUT / "indice.txt").write_text("\n".join(indice) + "\n", encoding="utf-8")
    print(f"{len(ativos)} ativos; índice em {OUT / 'indice.txt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
