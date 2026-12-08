"""Contornos da América do Sul para o asset `regions` do kit (o mapa recortado da colagem).

O kit não embute contornos: o asset aponta para um arquivo da pasta do projeto, no formato `[{id, rings}]`. Este
script converte os países de `video/src/geo/america-do-sul.json` (Natural Earth 1:50m, domínio público) e junta a
Guiana Francesa (`GUF`), que lá não existe por ser parte da França, a partir do anel sul-americano da `FRA` em
`video/src/geo/world-110m.json`. Sem ela, o mapa teria um buraco entre o Suriname e o Amapá. Ids ISO alfa-3
(`BRA`, `ARG`...). Rodar da raiz do repositório:

    python3 -I data/episodes/e-se-bomba-atomica-pt/kit/geo.py
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GEO = ROOT / "video" / "src" / "geo"
TARGET = HERE / "public" / "geo" / "america-do-sul.json"


def main() -> int:
    south = json.loads((GEO / "america-do-sul.json").read_text(encoding="utf-8"))
    world = json.loads((GEO / "world-110m.json").read_text(encoding="utf-8"))
    regions = [{"id": c["id"], "rings": c["rings"]} for c in south["countries"]]
    france = next(c for c in world if c["id"] == "FRA")
    guiana = [ring for ring in france["rings"] if all(lon < -30 for lon, _ in ring)]
    regions.append({"id": "GUF", "rings": guiana})
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(json.dumps(regions, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(regions)} regiões -> {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
