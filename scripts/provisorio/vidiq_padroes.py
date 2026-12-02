"""Junta as leituras do `vidiq_otimizar.py` numa tabela e mostra o que se repete entre os vídeos.

Só leitura local. Uso, na raiz do auto-play (depois de rodar o `vidiq_otimizar.py` nos vídeos):

  .venv/bin/python scripts/provisorio/vidiq_padroes.py

Lê a leitura mais recente de cada vídeo em data/cache/vidiq/<id>/*/resumo.json, cruza com a tabela de
números do canal (vidiq-canal-2026-11-27.md) e grava data/cache/vidiq/padroes.csv. Correlação de Spearman
com amostra pequena: aponta onde olhar, não prova causa.
"""

from __future__ import annotations

import csv
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vidiq_otimizar import ler_review  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
CACHE = RAIZ / "data" / "cache" / "vidiq"
TABELA = RAIZ / "docs/pesquisa/research_notes/banco-de-ideias-2026-11-27" / "vidiq-canal-2026-11-27.md"
CAMPOS = ["video_id", "titulo", "duracao_s", "impressoes", "ctr", "views", "pct_assistido", "nota_review",
          "hook", "pacing", "editing", "value", "retention", "nota_titulo", "nota_miniatura",
          "nao_ficaram_pct", "usual_pct", "abertura_queda_pts", "abertura_queda_inicio_s",
          "momentos_ruins", "momentos_bons"]


def numero(texto: str) -> float | None:
    limpo = texto.replace(".", "").replace(",", ".").replace("%", "").strip()
    try:
        return float(limpo)
    except ValueError:
        return None


def segundos(tempo: str) -> int:
    m, s = tempo.split(":")
    return int(m) * 60 + int(s)


def tabela_do_canal() -> dict[str, dict[str, Any]]:
    saida: dict[str, dict[str, Any]] = {}
    for linha in TABELA.read_text(encoding="utf-8").splitlines():
        colunas = [c.strip() for c in linha.strip("|").split("|")]
        if len(colunas) != 12 or not re.fullmatch(r"[\w-]{11}", colunas[1]):
            continue
        saida[colunas[1]] = {
            "titulo": colunas[0], "duracao_s": segundos(colunas[3]), "impressoes": numero(colunas[4]),
            "ctr": numero(colunas[5]), "views": numero(colunas[6]), "pct_assistido": numero(colunas[10]),
        }
    return saida


def primeiro(padrao: str, texto: str) -> float | None:
    achado = re.search(padrao, texto)
    return float(achado.group(1)) if achado else None


def linha_do_video(resumo: dict[str, Any]) -> dict[str, Any]:
    abas = {k: re.sub(r"^\s*History\s*\n\d+\s*\n", "", v) for k, v in resumo.get("abas", {}).items()}
    review = ler_review(abas["Review"]) if abas.get("Review") else {}
    sub = review.get("subnotas", {})

    def parte(chave: str) -> float | None:
        return float(sub[chave].split("/")[0]) if chave in sub else None

    quedas = [m for m in review.get("momentos", []) if any("Down" in d for d in m["detalhes"])]
    altas = [m for m in review.get("momentos", []) if any("Up" in d for d in m["detalhes"])]
    abertura = [m for m in quedas if segundos(m["tempo"].split("–")[0]) < 35]
    pior = max(abertura, key=lambda m: float(re.sub(r"\D", "", m["detalhes"][0]) or 0), default=None)
    return {
        "nota_review": primeiro(r"^Review\s*\n(\d+)", abas.get("Review", "").strip()),
        "hook": parte("Hook"), "pacing": parte("Pacing"), "editing": parte("Editing"),
        "value": parte("Value"), "retention": parte("Retention"),
        "nota_titulo": primeiro(r"^Title\s*\n[^\n]+\n(\d+)", abas.get("Title", "").strip()),
        "nota_miniatura": primeiro(r"Published\s*\n\s*(\d+)", abas.get("Thumbnail", "")),
        "nao_ficaram_pct": primeiro(r"(\d+)% of viewers didn't stay", abas.get("Retention", "")),
        "usual_pct": primeiro(r"Your usual (\d+)%", abas.get("Retention", "")),
        "abertura_queda_pts": float(re.sub(r"\D", "", pior["detalhes"][0])) if pior else 0.0,
        "abertura_queda_inicio_s": segundos(pior["tempo"].split("–")[0]) if pior else None,
        "momentos_ruins": len(quedas), "momentos_bons": len(altas),
    }


def mostrar(x: dict[str, Any], chave: str) -> str:
    return "-" if x.get(chave) is None else f"{x[chave]:g}"


def ranks(valores: list[float]) -> list[float]:
    ordem = sorted(range(len(valores)), key=lambda i: valores[i])
    r = [0.0] * len(valores)
    i = 0
    while i < len(ordem):
        j = i
        while j + 1 < len(ordem) and valores[ordem[j + 1]] == valores[ordem[i]]:
            j += 1
        for k in range(i, j + 1):
            r[ordem[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(linhas: list[dict[str, Any]], a: str, b: str) -> tuple[float, int] | None:
    pares = [(x[a], x[b]) for x in linhas if x.get(a) is not None and x.get(b) is not None]
    if len(pares) < 5:
        return None
    ra, rb = ranks([p[0] for p in pares]), ranks([p[1] for p in pares])
    try:
        return statistics.correlation(ra, rb), len(pares)
    except statistics.StatisticsError:
        return None


def main() -> None:
    canal = tabela_do_canal()
    linhas: list[dict[str, Any]] = []
    for pasta in sorted(CACHE.glob("*/")):
        leituras = sorted(pasta.glob("*/resumo.json"))
        if not leituras or pasta.name not in canal:
            continue
        resumo = json.loads(leituras[-1].read_text(encoding="utf-8"))
        linhas.append({"video_id": pasta.name, **canal[pasta.name], **linha_do_video(resumo)})
    with (CACHE / "padroes.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows({c: x.get(c) for c in CAMPOS} for x in linhas)
    print(f"{len(linhas)} vídeos -> {CACHE / 'padroes.csv'}\n")
    cab = ("vídeo", "dur", "rev", "hook", "ret", "tit", "min", "nãoficou%", "queda0-35s", "%assist")
    print(f"{cab[0]:44} " + " ".join(f"{c:>6}" for c in cab[1:]))
    for x in sorted(linhas, key=lambda y: y["duracao_s"]):
        dur = f"{x['duracao_s'] // 60}:{x['duracao_s'] % 60:02d}"
        campos = [mostrar(x, k) for k in ("nota_review", "hook", "retention", "nota_titulo", "nota_miniatura",
                                          "nao_ficaram_pct", "abertura_queda_pts", "pct_assistido")]
        print(f"{x['titulo'][:44]:44} {dur:>6} " + " ".join(f"{c:>6}" for c in campos))
    print("\nCorrelação de Spearman (n entre parênteses):")
    for a, b in [("hook", "pct_assistido"), ("retention", "pct_assistido"), ("nota_review", "pct_assistido"),
                 ("duracao_s", "pct_assistido"), ("abertura_queda_pts", "pct_assistido"),
                 ("nota_titulo", "ctr"), ("nota_miniatura", "ctr"), ("nao_ficaram_pct", "pct_assistido")]:
        r = spearman(linhas, a, b)
        print(f"  {a:20} x {b:15} " + ("sem dados" if r is None else f"{r[0]:+.2f} (n={r[1]})"))


if __name__ == "__main__":
    main()
