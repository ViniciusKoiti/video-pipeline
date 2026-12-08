"""Tempos estimados (sem voz) para os quadros de teste: espalha as palavras de cada fala na janela dela.

Uso: python3 provisorio.py   -> grava tempos-provisorio.json ao lado. Nunca substitui tempos-final.json.
"""

from __future__ import annotations

import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
JANELAS = [(0.3, 4.8), (5.0, 9.0), (9.3, 15.5), (16.0, 21.5), (22.0, 25.5), (26.0, 32.0), (32.5, 35.5),
           (36.0, 42.0), (42.5, 48.0)]


def main() -> None:
    falas = json.loads((AQUI.parent / "narracao.json").read_text(encoding="utf-8"))["lines"]
    cenas = []
    for n, (fala, (ini, fim)) in enumerate(zip(falas, JANELAS, strict=True), start=1):
        palavras = fala["text"].split()
        passo = (fim - ini) / len(palavras)
        itens = [
            {
                "text": w,
                "start_ms": round((ini + i * passo) * 1000),
                "end_ms": round((ini + (i + 1) * passo) * 1000),
            }
            for i, w in enumerate(palavras)
        ]
        cenas.append({"n": n, "inicio": round(ini * 1000), "fim": round(fim * 1000), "palavras": itens})
    saida = {"total_ms": round((JANELAS[-1][1] + 0.4) * 1000), "cenas": cenas}
    (AQUI / "tempos-provisorio.json").write_text(json.dumps(saida, ensure_ascii=False), encoding="utf-8")
    print("palavras:", sum(len(c["palavras"]) for c in cenas), "| total:", saida["total_ms"], "ms")


if __name__ == "__main__":
    main()
