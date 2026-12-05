"""Linha do tempo dos quadros do cem-reais-dinheiro-pt: em que segundo cada item nasce.

Lê `quadros.txt` (os eventos de cada quadro, presos a trechos da fala) e o `scenes.json` aprovado, e grava:

- `quadros.json`: cada quadro com os eventos e os tempos, contados do começo do quadro (a entrada do gerador do
  JSON do kit);
- `linha-do-tempo.md`: a mesma coisa para ler, com os apertos (onde o desenho não cabe no tempo da fala).

Tempo de cada palavra: de `palavras/<cena>.json` ([texto, início, fim] por palavra, do Whisper sobre a voz), quando
existir; sem a voz, pela estimativa do `vp check` (14 caracteres por segundo). Rodar da raiz do repositório:

    python3 -I data/episodes/cem-reais-dinheiro-pt/kit/linha_do_tempo.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
CPS = 14.0
GAP = 0.12
FIELDS = ("quadro", "cena", "ancora", "acao", "id", "tipo", "texto", "obs")
LATE = 0.8  # atraso, em segundos, a partir do qual o evento conta como aperto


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
    forced = re.search(r"dur=([\d.]+)", ev["obs"])
    if forced:
        return float(forced.group(1))
    acao, tipo = ev["acao"], ev["tipo"]
    if acao == "apaga":
        return {"quadro-gesto": 0.8, "quadro-close": 0.7, "regiao": 0.7}.get(tipo, 0.35)
    if acao == "marca":
        return 0.7 if tipo == "pinta" else 0.45
    if acao == "muda":
        return 0.8
    if tipo == "desenho":
        count = re.search(r"×(\d+)", ev["obs"])
        size = int(count.group(1)) if count else 1
        return 1.6 if size > 10 else 1.1 if size > 1 else 0.9
    if tipo == "barra":
        return 0.9
    if tipo == "balanca":
        return 1.3
    if tipo == "carga":
        return 1.2
    if tipo == "rotulo":
        return 0.5
    if tipo in ("linha-regua", "coluna"):
        return 1.0
    if tipo in ("seta", "traco"):
        return 0.5
    parts = [p.strip() for p in ev["texto"].split("//")]
    return max(0.3, min(1.4, 0.045 * len(parts[0]))) + (0.25 if len(parts) > 1 else 0.0)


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
    busy_until = 0.0
    for ev in load_events():
        board = boards.setdefault(ev["quadro"], {"id": ev["quadro"], "events": []})
        ids = born.setdefault(ev["quadro"], {"quadro", "metade-esquerda"})
        if ev["cena"] not in narr:
            problems.append(f"linha {ev['linha']}: cena {ev['cena']} não existe no roteiro")
            continue
        if ev["ancora"] == "+":
            wanted = busy_until + GAP
        else:
            offset = anchor_offset(ev["cena"], narr[ev["cena"]], ev["ancora"])
            if offset is None:
                problems.append(f"linha {ev['linha']}: âncora \"{ev['ancora']}\" não está na fala da {ev['cena']}")
                continue
            wanted = start[ev["cena"]] + offset
        begin = max(wanted, busy_until + GAP) if board["events"] else wanted
        dur = duration(ev)
        busy_until = begin + dur
        if ev["acao"] == "nasce":
            if ev["id"] in ids:
                problems.append(f"linha {ev['linha']}: id repetido no {ev['quadro']}: {ev['id']}")
            ids.add(ev["id"])
        elif ev["tipo"] != "regiao" and ev["id"] not in ids:
            problems.append(f"linha {ev['linha']}: {ev['acao']} em item que não nasceu no {ev['quadro']}: {ev['id']}")
        for number in re.findall(r"\d[\d.]*(?:,\d+)?", ev["texto"]):
            if number not in blob:
                problems.append(f"linha {ev['linha']}: número \"{number}\" não está no scenes.json")
        scene_end = start[ev["cena"]] + scene_length(ev["cena"], narr[ev["cena"]])
        board["events"].append({
            **{k: ev[k] for k in ("cena", "ancora", "acao", "id", "tipo", "texto", "obs")},
            "videoSec": round(begin, 2), "durSec": round(dur, 2),
            "atrasoSec": round(max(0.0, begin - wanted), 2) if ev["ancora"] != "+" else 0.0,
            "passaDaCenaSec": round(max(0.0, begin + dur - scene_end), 2),
        })
    out = []
    for board in boards.values():
        first = board["events"][0]["videoSec"]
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
    lines = ["# Linha do tempo dos quadros: cem-reais-dinheiro-pt", "",
             f"Gerada por `linha_do_tempo.py` a partir de `quadros.txt` e do `scenes.json` aprovado. Tempos: {source}.",
             "Atraso é quanto o item começa depois da palavra que o nomeia, porque o anterior ainda estava nascendo.", ""]
    tight = [(b["id"], e) for b in boards for e in b["events"] if e["atrasoSec"] >= LATE or e["passaDaCenaSec"] >= LATE]
    lines += ["## Resumo", "", "| Quadro | Começa | Dura | Eventos | Nascem | Marcas | Apagadas | Apertos |", "|---|---|---|---|---|---|---|---|"]
    for b in boards:
        ev = b["events"]
        count = lambda a: sum(1 for e in ev if e["acao"] == a)  # noqa: E731
        lines.append(f"| {b['id']} | {clock(b['startSec'])} | {b['endSec'] - b['startSec']:.0f} s | {len(ev)} | {count('nasce')} | "
                     f"{count('marca')} | {count('apaga')} | {sum(1 for q, _ in tight if q == b['id'])} |")
    lines += ["", f"## Apertos ({len(tight)})", ""]
    lines += [f"- {q}, {e['cena']}, {clock(e['videoSec'])}: {describe(e)}: atraso de {e['atrasoSec']:.1f} s"
              + (f", passa {e['passaDaCenaSec']:.1f} s do fim da cena" if e["passaDaCenaSec"] >= LATE else "") for q, e in tight] or ["Nenhum."]
    lines += ["", f"## Problemas de dados ({len(problems)})", ""] + ([f"- {p}" for p in problems] or ["Nenhum."])
    for b in boards:
        lines += ["", f"## {b['id']} ({clock(b['startSec'])} a {clock(b['endSec'])})", "", "| No vídeo | No quadro | Cena | Na fala | O que acontece | Atraso |", "|---|---|---|---|---|---|"]
        lines += [f"| {clock(e['videoSec'])} | {e['atSec']:.1f} s | {e['cena']} | {e['ancora']} | {describe(e)} | "
                  f"{e['atrasoSec']:.1f} s |" for e in b["events"]]
    return "\n".join(lines) + "\n"


def main() -> int:
    boards, problems = build()
    measured = len(list((HERE / "palavras").glob("S*.json"))) if (HERE / "palavras").exists() else 0
    source = (f"medidos na voz de {measured} cenas (Whisper local); o resto, estimado" if measured
              else "estimativa de 14 caracteres por segundo, a do `vp check` (ainda sem voz)")
    (HERE / "quadros.json").write_text(json.dumps({"episode_id": EPISODE.name, "timing": source, "boards": boards}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (HERE / "linha-do-tempo.md").write_text(render(boards, problems, source), encoding="utf-8")
    events = [e for b in boards for e in b["events"]]
    tight = [e for e in events if e["atrasoSec"] >= LATE or e["passaDaCenaSec"] >= LATE]
    print(f"quadros: {len(boards)} | eventos: {len(events)} | apertos: {len(tight)} | problemas de dados: {len(problems)}")
    for p in problems:
        print("  problema:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
