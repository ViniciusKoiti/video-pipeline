"""Linha do tempo da colagem do e-se-bomba-atomica-pt: em que segundo cada item entra, sai ou é marcado.

Adaptado do `cem-reais-dinheiro-pt/kit/linha_do_tempo.py`. Lá uma mão só escrevia no quadro, e cada evento
esperava o anterior; na colagem o papel cai enquanto o giz escreve, então o evento com âncora começa na palavra
da âncora, e só o "+" espera o anterior terminar.

Lê `quadros.txt` (os eventos, presos a trechos da fala) e o `scenes.json` aprovado, e grava:

- `quadros.json`: cada quadro com os eventos e os tempos (do começo do vídeo e do começo do quadro);
- `linha-do-tempo.md`: a mesma coisa para ler.

Tempo de cada palavra: de `palavras/<cena>.json` (Whisper local sobre a voz), quando existir; sem a voz, pela
estimativa do `vp check` (14 caracteres por segundo). Rodar da raiz do repositório:

    python3 -I data/episodes/e-se-bomba-atomica-pt/kit/linha_do_tempo.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
CPS = 14.0
GAP = 0.08
FIELDS = ("quadro", "cena", "ancora", "acao", "id", "tipo", "texto", "obs")
BORN_SEC = {"palavra": 0.3, "mapa": 0.4, "recorte": 0.4, "documento": 0.4, "lupa": 0.3, "carimbo": 0.2,
            "selo": 0.2, "regua": 1.0, "seta": 0.6, "garfo": 1.2, "traco": 0.5}


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


def load_events() -> list[dict[str, str]]:
    events = []
    for n, raw in enumerate((HERE / "quadros.txt").read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip() or raw.startswith("#"):
            continue
        parts = [p.strip() for p in re.split(r"\s*\|\s*", raw.strip())]
        parts += [""] * (len(FIELDS) - len(parts))
        if len(parts) != len(FIELDS):
            raise SystemExit(f"quadros.txt:{n}: esperava {len(FIELDS)} campos, veio {len(parts)}")
        events.append({**dict(zip(FIELDS, parts, strict=True)), "linha": str(n)})
    return events


def duration(ev: dict[str, str]) -> float:
    """Quanto o evento ocupa na fila do "+" (o kit tem os próprios tempos de animação)."""
    forced = re.search(r"dur=([\d.]+)", ev["obs"])
    if forced:
        return float(forced.group(1))
    if ev["acao"] == "sai":
        return GAP
    if ev["acao"] in ("marca", "acende", "destaca"):
        return 0.45
    if ev["acao"] == "muda":
        return 0.6
    if ev["tipo"] == "texto":
        return round(0.05 * len(ev["texto"]), 2)
    return BORN_SEC.get(ev["tipo"], 0.4)


def heard(scene_id: str) -> dict | None:
    """O que o `palavras.py` mediu na voz da cena: duração e [texto, início, fim, casou] por palavra do roteiro."""
    path = HERE / "palavras" / f"{scene_id}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def word_times(scene_id: str) -> list[tuple[str, float, float]] | None:
    data = heard(scene_id)
    return [(str(w[0]), float(w[1]), float(w[2])) for w in data["words"]] if data else None


def anchor_offset(scene_id: str, narration: str, anchor: str) -> float | None:
    """Segundos do começo da cena até o trecho `anchor`; None se o trecho não está na fala."""
    pos = narration.lower().find(anchor.lower())
    if pos < 0:
        return None
    words = word_times(scene_id)
    if words is None:
        return pos / CPS
    index = len(narration[:pos].split())
    return words[min(index, len(words) - 1)][1]


def scene_length(scene_id: str, narration: str) -> float:
    data = heard(scene_id)
    return float(data["durationSec"]) if data else len(narration) / CPS


def build() -> tuple[list[dict], list[str]]:
    scenes = json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    blob = json.dumps(scenes, ensure_ascii=False)
    narr = {s["id"]: clean(s["narration"]) for s in scenes}
    start, t = {}, 0.0
    for s in scenes:
        start[s["id"]] = t
        t += scene_length(s["id"], narr[s["id"]])
    problems: list[str] = []
    boards: dict[str, dict] = {}
    born: dict[str, set[str]] = {}
    gone: dict[str, set[str]] = {}
    busy_until = 0.0
    for ev in load_events():
        board = boards.setdefault(ev["quadro"], {"id": ev["quadro"], "events": []})
        ids, left = born.setdefault(ev["quadro"], set()), gone.setdefault(ev["quadro"], set())
        if ev["cena"] not in narr:
            problems.append(f"linha {ev['linha']}: cena {ev['cena']} não existe no roteiro")
            continue
        if ev["ancora"] == "+":
            begin = busy_until + GAP
        else:
            offset = anchor_offset(ev["cena"], narr[ev["cena"]], ev["ancora"])
            if offset is None:
                problems.append(f"linha {ev['linha']}: âncora \"{ev['ancora']}\" não está na fala da {ev['cena']}")
                continue
            begin = start[ev["cena"]] + offset
        dur = duration(ev)
        busy_until = begin + dur
        base = ev["id"].split("#")[0]
        if ev["acao"] == "nasce":
            if base in ids:
                problems.append(f"linha {ev['linha']}: id repetido no quadro {ev['quadro']}: {base}")
            ids.add(base)
        elif base not in ids:
            problems.append(f"linha {ev['linha']}: {ev['acao']} em item que não nasceu no quadro {ev['quadro']}: {base}")
        elif base in left:
            problems.append(f"linha {ev['linha']}: {ev['acao']} em item que já saiu: {base}")
        if ev["acao"] == "sai":
            left.add(base)
        for number in re.findall(r"\d[\d.]*(?:,\d+)?", ev["texto"]):
            if number not in blob:
                problems.append(f"linha {ev['linha']}: número \"{number}\" não está no scenes.json")
        board["events"].append({
            **{k: ev[k] for k in ("cena", "ancora", "acao", "id", "tipo", "texto", "obs")},
            "videoSec": round(begin, 2), "durSec": round(dur, 2),
        })
    out = []
    for board in boards.values():
        first = min(e["videoSec"] for e in board["events"])
        for e in board["events"]:
            e["atSec"] = round(e["videoSec"] - first, 2)
        board["startSec"], board["endSec"] = first, round(max(e["videoSec"] + e["durSec"] for e in board["events"]), 2)
        out.append(board)
    return out, problems


def clock(sec: float) -> str:
    return f"{int(sec // 60)}:{sec % 60:04.1f}"


def describe(e: dict) -> str:
    text = f" `{e['texto']}`" if e["texto"] else ""
    obs = f" ({e['obs']})" if e["obs"] else ""
    return f"{e['acao']} {e['tipo']} **{e['id']}**{text}{obs}"


def render(boards: list[dict], problems: list[str], source: str) -> str:
    lines = ["# Linha do tempo da colagem: e-se-bomba-atomica-pt", "",
             f"Gerada por `linha_do_tempo.py` a partir de `quadros.txt` e do `scenes.json` aprovado. Tempos: {source}.", ""]
    lines += [f"## Problemas de dados ({len(problems)})", ""] + ([f"- {p}" for p in problems] or ["Nenhum."])
    for b in boards:
        lines += ["", f"## Quadro {b['id']} ({clock(b['startSec'])} a {clock(b['endSec'])})", "",
                  "| No vídeo | No quadro | Cena | Na fala | O que acontece |", "|---|---|---|---|---|"]
        lines += [f"| {clock(e['videoSec'])} | {e['atSec']:.2f} s | {e['cena']} | {e['ancora']} | {describe(e)} |" for e in b["events"]]
    return "\n".join(lines) + "\n"


def main() -> int:
    boards, problems = build()
    measured = len(list((HERE / "palavras").glob("S*.json"))) if (HERE / "palavras").exists() else 0
    source = (f"medidos na voz de {measured} cenas (Whisper local); o resto, estimado" if measured
              else "estimativa de 14 caracteres por segundo, a do `vp check` (ainda sem voz)")
    (HERE / "quadros.json").write_text(json.dumps({"episode_id": EPISODE.name, "timing": source, "boards": boards}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (HERE / "linha-do-tempo.md").write_text(render(boards, problems, source), encoding="utf-8")
    events = [e for b in boards for e in b["events"]]
    print(f"quadros: {len(boards)} | eventos: {len(events)} | problemas de dados: {len(problems)}")
    for p in problems:
        print("  problema:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
