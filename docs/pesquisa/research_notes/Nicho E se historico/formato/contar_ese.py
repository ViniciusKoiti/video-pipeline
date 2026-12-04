"""Conta as batidas da camada "E se" (<id>.ese.tsv) e cruza com as views da amostra.

Uso: python3 -I contar_ese.py <pasta batidas-ese> <amostra.tsv> <saida.csv>
"""
import csv
import statistics as st
import sys
from pathlib import Path

TIPOS = ["GANCHO", "PROMESSA", "REAL", "DIVERGENCIA", "JUSTIFICA", "CONSEQUENCIA", "CRONICA", "ANALOGIA",
         "BIFURCACAO", "RESSALVA", "CUSTO", "PRESENTE", "VOCE", "OPINIAO", "HUMOR", "CHAMADA", "PATROCINIO"]


def seg(t: str) -> int:
    p = [int(x) for x in t.strip().split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def ler(arq: Path) -> dict:
    cab, linhas = {}, []
    for ln in arq.read_text(encoding="utf-8").splitlines():
        if ln.startswith("#"):
            k, _, v = ln[1:].partition(":")
            cab[k.strip()] = v.strip()
        elif ln.strip():
            c = ln.split("\t")
            linhas.append((seg(c[0]), c[1].strip().upper()))
    fim = linhas[-1][0] if linhas else 1
    dur = {t: 0 for t in TIPOS}
    cont = {t: 0 for t in TIPOS}
    primeiro = {}
    for i, (ini, tipo) in enumerate(linhas[:-1]):
        prox = linhas[i + 1][0]
        if tipo in dur:
            dur[tipo] += max(prox - ini, 0)
            cont[tipo] += 1
            primeiro.setdefault(tipo, ini)
    r = {"video_id": arq.name.split(".")[0], "duracao_s": fim, **cab}
    for t in TIPOS:
        r[f"pct_{t}"] = round(100 * dur[t] / fim, 1)
        r[f"n_{t}"] = cont[t]
        r[f"ini_{t}"] = primeiro.get(t, "")
    r["pct_ini_DIVERGENCIA"] = (
        round(100 * primeiro["DIVERGENCIA"] / fim, 1) if "DIVERGENCIA" in primeiro else ""
    )
    return r


def main() -> None:
    pasta, amostra, saida = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    with open(amostra) as arq_amostra:
        views = {r["video_id"]: int(r["views"]) for r in csv.DictReader(arq_amostra, delimiter="\t")}
    rows = [ler(a) for a in sorted(pasta.glob("*.ese.tsv"))]
    for r in rows:
        r["views"] = views.get(r["video_id"], "")
    campos = list(dict.fromkeys(k for r in rows for k in r))
    with open(saida, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(rows)
    rows.sort(key=lambda r: -int(r["views"] or 0))
    n = len(rows)
    terco = max(n // 3, 1)
    cima, baixo = rows[:terco], rows[-terco:]
    print(f"n={n}, terço={terco}")
    print(f"{'medida':24} {'mediana':>8} {'cima':>8} {'baixo':>8}")
    for t in TIPOS + ["pct_ini_DIVERGENCIA"]:
        k = t if t.startswith("pct_") else f"pct_{t}"

        def med(rs, k=k):
            v = [float(r[k]) for r in rs if r.get(k) not in ("", None)]
            return round(st.median(v), 1) if v else "-"
        print(f"{k:24} {med(rows):>8} {med(cima):>8} {med(baixo):>8}")
    for t in ["ANALOGIA", "BIFURCACAO", "RESSALVA", "VOCE", "CUSTO", "PROMESSA"]:
        tem = sum(1 for r in rows if r[f"n_{t}"] > 0)
        print(f"vídeos com {t}: {tem}/{n} (cima {sum(1 for r in cima if r[f'n_{t}'])}/{terco}, "
              f"baixo {sum(1 for r in baixo if r[f'n_{t}'])}/{terco})")
    for k in ["estilo", "tipo_divergencia"]:
        print(k, [(r["video_id"], r.get(k), r["views"]) for r in rows])


if __name__ == "__main__":
    main()
