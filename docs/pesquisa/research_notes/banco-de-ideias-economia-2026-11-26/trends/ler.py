"""Lê os JSON gravados pelo trends_cdp.js e imprime médias, tendência, picos e relacionadas; grava CSVs.

Uso: python3 -I ler.py <pasta out-cdp> <saida csv dir>
"""

import csv
import json
import statistics as st
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse


def req_of(url):
    return json.loads(parse_qs(urlparse(url).query)["req"][0])


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("C*.json")):
        with open(f) as arq:
            d = json.load(arq)
        name = f.stem
        print(f"\n## {name}\n{d['url']}\nconsultado {d['consultado']}")
        for g in d["got"]:
            if "widgetdata/multiline" not in g["url"] or g["status"] != 200:
                continue
            terms = [
                c["complexKeywordsRestriction"]["keyword"][0]["value"]
                for c in req_of(g["url"])["comparisonItem"]
            ]
            tl = json.loads(g["body"])["default"]["timelineData"]
            with open(dst / f"{name}-tempo.csv", "w", newline="") as o:
                w = csv.writer(o)
                w.writerow(["data"] + terms)
                for p in tl:
                    w.writerow([p["formattedTime"]] + p["value"])
            n = len(tl)
            print("termo | média | média últimos 12 pts | média 1º terço | pico (data) | último")
            for i, t in enumerate(terms):
                v = [p["value"][i] for p in tl]
                k = max(n // 3, 1)
                pk = max(range(n), key=lambda j: v[j])
                print(
                    f"{t} | {st.mean(v):.1f} | {st.mean(v[-12:]):.1f} | {st.mean(v[:k]):.1f} | "
                    f"{v[pk]} ({tl[pk]['formattedTime']}) | {v[-1]}"
                )
        for g in d["got"]:
            if "relatedsearches" not in g["url"] or g["status"] != 200:
                continue
            r = req_of(g["url"])["restriction"]
            kw = r.get("complexKeywordsRestriction", {}).get("keyword", [{}])[0].get("value", "?")
            lists = json.loads(g["body"])["default"]["rankedList"]
            for label, lst in zip(("principais", "em_ascensao"), lists, strict=False):
                items = [(x["query"], x.get("formattedValue", x.get("value"))) for x in lst["rankedKeyword"]]
                with open(
                    dst / f"{name}-relacionadas-{kw.replace(' ', '_')}-{label}.csv", "w", newline=""
                ) as o:
                    csv.writer(o).writerows([("consulta", "valor"), *items])
                print(
                    f"  [{kw}] {label}: " + "; ".join(f"{q} ({v})" for q, v in items[:10])
                    if items
                    else f"  [{kw}] {label}: (vazio)"
                )


if __name__ == "__main__":
    main()
