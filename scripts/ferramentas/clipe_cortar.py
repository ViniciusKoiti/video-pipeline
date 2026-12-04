"""Corta trechos de uma música de clipe: refaz o MP3 (com crossfade) e desloca os tempos da letra.

Provisório. Entrada: `letra-completa.json` (saída de `clipe_tempos.py`) e `corte.json`:
`{"cortes": [{"a", "b", "fade"}], "palavras": [{"linha", "palavra", "ini"}]}`. Cada corte tira de `a` a `b`
(s da música inteira): o áudio de antes termina em `a` e o de depois entra em `b - fade`, com `fade` s de
crossfade, então o que estava em `b` passa a tocar onde estava `a`. Versos inteiros dentro de um corte somem;
verso que cruza a borda de um corte é erro. `palavras` corrige o início de palavras antes do corte (quando o
Whisper errou).

Uso: python scripts/ferramentas/clipe_cortar.py letra-completa.json corte.json letra.json \
[musica.mp3 musica-curta.mp3]
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

Corte = dict[str, float]


def _desloca(t: float, cortes: list[Corte]) -> float:
    return t - sum(c["b"] - c["a"] for c in cortes if c["b"] <= t)


def cortar_letra(letra: dict[str, Any], corte: dict[str, Any]) -> dict[str, Any]:
    cortes: list[Corte] = sorted(corte["cortes"], key=lambda c: c["a"])
    linhas = json.loads(json.dumps(letra["linhas"]))
    for fix in corte.get("palavras", []):
        linha = linhas[fix["linha"]]
        linha["palavras"][fix["palavra"]]["ini"] = fix["ini"]
        if fix["palavra"] == 0:
            linha["ini"] = fix["ini"]
    saida = []
    for linha in linhas:
        ini, fim = linha["ini"], linha["fim"]
        if any(c["a"] <= ini and fim <= c["b"] for c in cortes):
            continue
        for c in cortes:
            if ini < c["b"] and fim > c["a"]:
                raise SystemExit(f"verso cruza o corte {c['a']}-{c['b']}: {linha['texto']!r} ({ini}-{fim})")
        for p in linha["palavras"]:
            p["ini"] = round(_desloca(p["ini"], cortes), 2)
        linha["ini"], linha["fim"] = round(_desloca(ini, cortes), 2), round(_desloca(fim, cortes), 2)
        saida.append(linha)
    duracao = letra["duracao"] - sum(c["b"] - c["a"] for c in cortes)
    return {"duracao": round(duracao, 2), "linhas": saida}


def filtro_audio(cortes: list[Corte]) -> str:
    """Grafo do ffmpeg: os trechos mantidos, ligados por `acrossfade`."""
    cortes = sorted(cortes, key=lambda c: c["a"])
    trechos = [(0.0, cortes[0]["a"])]
    for ant, prox in zip(cortes, cortes[1:], strict=False):
        trechos.append((ant["b"] - ant["fade"], prox["a"]))
    trechos.append((cortes[-1]["b"] - cortes[-1]["fade"], None))  # type: ignore[arg-type]
    partes = []
    for i, (ini, fim) in enumerate(trechos):
        limite = f":{fim}" if fim is not None else ""
        partes.append(f"[0:a]atrim={ini}{limite},asetpts=PTS-STARTPTS[s{i}]")
    atual = "s0"
    for i, c in enumerate(cortes):
        partes.append(f"[{atual}][s{i + 1}]acrossfade=d={c['fade']}:c1=tri:c2=tri[x{i}]")
        atual = f"x{i}"
    return ";".join(partes) + f";[{atual}]anull[o]"


def main(argv: list[str]) -> None:
    letra = json.loads(Path(argv[1]).read_text())
    corte = json.loads(Path(argv[2]).read_text())
    Path(argv[3]).write_text(json.dumps(cortar_letra(letra, corte), ensure_ascii=False, indent=1) + "\n")
    if len(argv) > 5:
        filtro = filtro_audio(corte["cortes"])
        comando = ["ffmpeg", "-v", "error", "-y", "-i", argv[4], "-filter_complex", filtro, "-map", "[o]"]
        subprocess.run([*comando, "-c:a", "libmp3lame", "-b:a", "192k", argv[5]], check=True)


if __name__ == "__main__":
    main(sys.argv)
