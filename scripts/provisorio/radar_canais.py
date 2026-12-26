"""Radar de canais: o que os canais de referência postaram e o que estourou (provisório).

Uso: `.venv/bin/python scripts/provisorio/radar_canais.py <comando> ...`

  foto                      lê os vídeos recentes de cada canal da lista e guarda uma foto das views
  resumo [--dias 14]        escreve o resumo do dia: vídeos novos, os que passaram de 3x a mediana do canal
  tema "<busca>" [...]      para um tema, mostra as views por tamanho de canal (até 10 mil, 10-50 mil, ...)

- A lista de canais fica em `scripts/provisorio/radar_canais.toml`.
- Só leitura de páginas públicas, pelo `yt-dlp`, sem cookies. Nada é baixado.
- As fotos ficam em `data/cache/radar-canais/fotos/<data>.jsonl` (fora do Git); o resumo, em
  `data/cache/radar-canais/resumo-<data>.md`.
- O que este radar mostra é pista de tema. Vídeo de outro canal nunca é fonte (CLAUDE.md §2.2).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import statistics
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
LISTA = Path(__file__).with_suffix(".toml")
SAIDA = RAIZ / "data" / "cache" / "radar-canais"
FAIXAS = ((0, 10_000, "até 10 mil"), (10_000, 50_000, "10 a 50 mil"), (50_000, 200_000, "50 a 200 mil"),
          (200_000, 10**12, "acima de 200 mil"))
MIN_SEGUNDOS = 180
VEZES = 3.0
CABECALHO = "| Vezes | Views | Data | Canal | Título |"


def _ytdlp(*args: str, timeout: int = 180) -> str:
    cmd = ["yt-dlp", "--ignore-config", "--no-cache-dir", *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False).stdout


def _canais() -> list[dict[str, Any]]:
    return list(tomllib.loads(LISTA.read_text(encoding="utf-8"))["canal"])


def _hoje() -> str:
    return dt.date.today().isoformat()


def foto(ultimos: int) -> Path:
    """Uma linha por vídeo: canal, id, título, data, duração e views de agora."""
    destino = SAIDA / "fotos" / f"{_hoje()}.jsonl"
    destino.parent.mkdir(parents=True, exist_ok=True)
    campos = "%(id)s\t%(upload_date)s\t%(duration)s\t%(view_count)s\t%(channel_follower_count)s\t%(title)s"
    linhas: list[str] = []
    for canal in _canais():
        url = f"https://www.youtube.com/{canal['handle']}/videos"
        bruto = _ytdlp("--skip-download", "--playlist-end", str(ultimos), "--print", campos, url, timeout=600)
        achados = 0
        for linha in bruto.splitlines():
            partes = linha.split("\t", 5)
            if len(partes) != 6 or not partes[3].isdigit():
                continue
            achados += 1
            linhas.append(json.dumps({
                "canal": canal["nome"], "handle": canal["handle"], "id": partes[0], "data": partes[1],
                "duracao_s": int(float(partes[2])) if partes[2].replace(".", "").isdigit() else 0,
                "views": int(partes[3]), "inscritos": int(partes[4]) if partes[4].isdigit() else None,
                "titulo": partes[5], "lido_em": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            }, ensure_ascii=False))
        print(f"{canal['nome']}: {achados} vídeos", file=sys.stderr)
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return destino


def _ultima_foto() -> list[dict[str, Any]]:
    fotos = sorted((SAIDA / "fotos").glob("*.jsonl"))
    if not fotos:
        raise SystemExit("Nenhuma foto ainda: rode `foto` primeiro.")
    return [json.loads(x) for x in fotos[-1].read_text(encoding="utf-8").splitlines() if x.strip()]


def resumo(dias: int) -> Path:
    """Vídeos dos últimos `dias`, com a razão para a mediana do canal na mesma foto."""
    videos = [v for v in _ultima_foto() if v["duracao_s"] >= MIN_SEGUNDOS]
    corte = (dt.date.today() - dt.timedelta(days=dias)).strftime("%Y%m%d")
    por_canal: dict[str, list[int]] = {}
    for v in videos:
        por_canal.setdefault(v["canal"], []).append(v["views"])
    mediana = {c: statistics.median(vs) for c, vs in por_canal.items()}
    recentes = [v for v in videos if v["data"] >= corte]
    for v in recentes:
        v["vezes"] = v["views"] / mediana[v["canal"]] if mediana[v["canal"]] else 0.0
    recentes.sort(key=lambda v: -v["vezes"])
    destino = SAIDA / f"resumo-{_hoje()}.md"
    linhas = [f"# Radar de canais: {_hoje()}", "",
              f"Vídeos de {MIN_SEGUNDOS // 60} min ou mais, dos últimos {dias} dias. \"Vezes\" é a razão",
              "para a mediana do canal entre os vídeos lidos na mesma foto (amostra pequena; vídeo novo",
              "ainda cresce).", "",
              f"## Acima de {VEZES:g} vezes a mediana do canal", "",
              CABECALHO, "|---|---|---|---|---|"]
    fortes = [v for v in recentes if v["vezes"] >= VEZES]
    linhas += [_linha(v) for v in fortes] or ["| — | — | — | — | nenhum |"]
    linhas += ["", "## Todos os recentes", "", CABECALHO, "|---|---|---|---|---|"]
    linhas += [_linha(v) for v in recentes]
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return destino


def _linha(v: dict[str, Any]) -> str:
    data = f"{v['data'][6:8]}/{v['data'][4:6]}"
    titulo = v["titulo"].replace("|", "/")
    link = f"[{titulo}](https://youtu.be/{v['id']})"
    return f"| {v['vezes']:.1f} | {v['views']:,} | {data} | {v['canal']} | {link} |"


def tema(buscas: list[str], palavra: str | None, por_busca: int) -> None:
    """Views por tamanho de canal para um tema: mostra se canal pequeno também teve views."""
    videos: dict[str, dict[str, Any]] = {}
    for busca in buscas:
        bruto = _ytdlp("--flat-playlist", "-J", f"ytsearch{por_busca}:{busca}")
        for e in (json.loads(bruto).get("entries") if bruto.strip() else []) or []:
            titulo = e.get("title") or ""
            if (e.get("duration") or 0) < MIN_SEGUNDOS or not e.get("view_count"):
                continue
            if palavra and not re.search(re.escape(palavra), titulo, re.IGNORECASE):
                continue
            videos[e["id"]] = e
    inscritos: dict[str, int | None] = {}
    for e in videos.values():
        cid = e.get("channel_id") or ""
        if cid in inscritos:
            continue
        n = _ytdlp("--skip-download", "--print", "%(channel_follower_count)s",
                   f"https://www.youtube.com/watch?v={e['id']}", timeout=90).strip()
        inscritos[cid] = int(n) if n.isdigit() else None
    print(f"{len(videos)} vídeos longos" + (f" com \"{palavra}\" no título" if palavra else ""))
    print("| Tamanho do canal | Vídeos | Mediana de views | Com 10 mil views ou mais |\n|---|---|---|---|")
    for lo, hi, nome in FAIXAS:
        vs = sorted(e["view_count"] for e in videos.values()
                    if (n := inscritos.get(e.get("channel_id") or "")) is not None and lo <= n < hi)
        med = int(statistics.median(vs)) if vs else 0
        print(f"| {nome} | {len(vs)} | {med:,} | {sum(x >= 10_000 for x in vs)} |")
    pequenos = sorted((e for e in videos.values()
                       if (n := inscritos.get(e.get("channel_id") or "")) is not None and n < 50_000),
                      key=lambda e: -e["view_count"])
    print("\nCanais com menos de 50 mil inscritos, por views:")
    for e in pequenos[:12]:
        print(f"- {inscritos[e.get('channel_id') or '']:,} inscritos, {e['view_count']:,} views: "
              f"{e.get('channel')}, \"{e['title']}\" (https://youtu.be/{e['id']})")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="comando", required=True)
    p_foto = sub.add_parser("foto")
    p_foto.add_argument("--ultimos", type=int, default=15, help="vídeos mais recentes por canal")
    p_resumo = sub.add_parser("resumo")
    p_resumo.add_argument("--dias", type=int, default=14)
    p_tema = sub.add_parser("tema")
    p_tema.add_argument("buscas", nargs="+")
    p_tema.add_argument("--palavra", help="só vídeos com esta palavra no título")
    p_tema.add_argument("--por-busca", type=int, default=40)
    args = ap.parse_args()
    if args.comando == "foto":
        print(foto(args.ultimos))
    elif args.comando == "resumo":
        print(resumo(args.dias))
    else:
        tema(args.buscas, args.palavra, args.por_busca)


if __name__ == "__main__":
    main()
