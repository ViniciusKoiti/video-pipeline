"""Junta base.js + pecas.js + <bloco>.js + fim.js em ../<bloco>/cena.js e prepara a pasta para o render.py."""

import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for nome in sys.argv[1:]:
    pasta = AQUI.parent / nome
    (pasta / "saida").mkdir(parents=True, exist_ok=True)
    partes = [AQUI / "base.js", AQUI / "pecas.js", AQUI / f"{nome}.js", AQUI / "fim.js"]
    (pasta / "cena.js").write_text("\n".join(p.read_text() for p in partes))
    shutil.copy(AQUI.parent / "cap2" / "index.html", pasta / "index.html")
    (pasta / "render.py").write_text(
        (AQUI.parent / "cap2" / "render.py").read_text().replace("serie-ilha/cap2/", f"serie-ilha/{nome}/")
    )
    for link, alvo in (
        ("vendor", "../../onca-na-choca/short-v1/vendor"),
        ("pacotes", "../../../data/cache/arte-3d"),
    ):
        if not (pasta / link).exists():
            (pasta / link).symlink_to(alvo)
    print(pasta / "cena.js")
