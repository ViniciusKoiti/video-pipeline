"""Monta um lote do e-se-bomba-atomica-pt no formato do motion-kit (colagem sobre quadro-negro, kit 0.30 / motion-video 0.24).

Adaptado do `cem-reais-dinheiro-pt/kit/montar.py` (quadro branco). Junta o roteiro aprovado (`scenes.json`), o tempo
de cada palavra na voz (`palavras/`), os eventos da colagem (`quadros.txt`, pelo `linha_do_tempo.py`), o lugar de
cada item (`arranjo.json`) e a direção da capivara (`direcao.json`), e grava em `lotes/<lote>/`:

- `content.json`: o conteúdo que o kit lê (`boards` com `look: "chalk"` + uma cena `cast` por cena do roteiro, na
  peça `chalkboard`, com a capivara ao lado);
- `voz.wav`: a voz das cenas do lote, emendada, para juntar ao vídeo depois do render;
- `planos.json`: cada cena do kit com o começo e a duração.

Cenas vizinhas no roteiro formam um trecho, com uma lousa e um relógio só; o corte entre cenas do kit cai em quadro
inteiro (30 fps), para a soma bater com a voz. Uma cena do kit por cena do roteiro (não por plano, como no
cem-reais): o enquadramento é o mesmo, e cortar no meio da cena faria a capivara voltar à pose de repouso.

A boca da capivara fala com a voz do Caio (`FALA = True`, dono, 2026-11-26): cada palavra vira um trecho de
`speech`, como no cem-reais.

Rodar da raiz do repositório:

    python3 -I data/episodes/e-se-bomba-atomica-pt/kit/montar.py <lote> S01 S02 S03 S04
"""

from __future__ import annotations

import ast
import copy
import json
import os
import re
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import linha_do_tempo as lt  # noqa: E402

EPISODE = HERE.parent
FPS = 30
GLUE = 0.15  # intervalo entre palavras menor que isso não fecha a boca
FALA = True  # dono, 2026-11-26: a capivara mexe a boca com a voz do Caio
ASSETS = {"america": {"kind": "regions", "path": "geo/america-do-sul.json"},
          # Foto de arquivo com licença, só na parte real (exceção do dono, 2026-11-26); cópia reduzida do ativo.
          "aramar": {"kind": "image", "path": "fotos/aramar-2021.jpg"},
          # Busto de Collor da foto da posse (Senado, CC BY 2.0), sem a mão do V nem os seguranças (conferência de 26/11).
          "collor": {"kind": "image", "path": "fotos/collor-1990-rosto.jpg"}}
STAGE = {"type": "cast", "floorY": 0.9}
BOARD = {"id": "lousa", "kind": "chalkboard", "x": 0.5, "z": 1.1, "height": 1.3}
# A capivara à ESQUERDA da lousa, logo à frente dela (z 1,09: cabeça e tronco no close da superfície, como na
# maquete). No kit 0.30 o point só sai pelo braço da direita: à direita da lousa ela não consegue apontar para o
# que está à esquerda dela (medido em 2026-11-26, lotes/_calibra).
ACTOR = {"id": "capivara", "character": "capivara", "x": 0.15, "z": 1.09, "size": 0.62}
MARKS = {"circulo": "circle", "risco": "strike", "x": "cross", "sublinha": "underline", "destaque": "highlight"}
SEED = 3
# O corpo do texto de giz em unidades da lousa (1600 de largura), conferido com as caixas do inspect.
TEXT_PX = {"title": 52.0 * 77 / 59, "value": 52.0, "detail": 52.0 * 36 / 59}
KIT = Path(os.environ.get("MOTION_KIT", Path.home() / "projetos" / "motion-kit"))


def hand_advances() -> dict[str, float]:
    """Os avanços da Patrick Hand que o kit usa para medir (sem kerning), lidos do próprio kit."""
    source = (KIT / "packages/motion-kit/src/board/patrickHand.ts").read_text(encoding="utf-8")
    chars = ast.literal_eval(re.search(r'const CHARS = (".*?");\n', source).group(1))
    advances = ast.literal_eval(re.search(r"const ADVANCES = (\[.*?\]);", source, re.S).group(1))
    return {c: a / 1000 for c, a in zip(chars, advances, strict=True)}


ADVANCES = hand_advances()


def text_width(text: str, size: str) -> float:
    """A largura do texto de giz em fração da lousa."""
    return sum(ADVANCES[c] for c in text) * TEXT_PX[size] / 1600


def load(name: str) -> dict:
    path = HERE / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def runs_of(order: list[str], wanted: list[str]) -> list[list[str]]:
    """As cenas pedidas, na ordem do roteiro, agrupadas em trechos de cenas vizinhas."""
    index = {sid: i for i, sid in enumerate(order)}
    picked = sorted(set(wanted), key=index.__getitem__)
    runs: list[list[str]] = []
    for sid in picked:
        if runs and index[sid] == index[runs[-1][-1]] + 1:
            runs[-1].append(sid)
        else:
            runs.append([sid])
    return runs


def set_path(item: dict, dotted: str, value: object) -> None:
    """Grava um campo por caminho com pontos ("branches.1.atSec")."""
    *head, last = dotted.split(".")
    node: object = item
    for key in head:
        node = node[int(key)] if isinstance(node, list) else node[key]  # type: ignore[index]
    if isinstance(node, list):
        node[int(last)] = value
    else:
        node[last] = value  # type: ignore[index]


class Run:
    """Um trecho de cenas vizinhas: uma lousa do kit, um relógio, as cenas do kit em quadros inteiros."""

    def __init__(self, number: int, scene_ids: list[str], scenes: dict[str, dict], starts: dict[str, float], lengths: dict[str, float]):
        self.board_id = f"t{number}"
        self.scene_ids, self.scenes, self.starts, self.lengths = scene_ids, scenes, starts, lengths
        self.t0 = starts[scene_ids[0]]
        self.end = starts[scene_ids[-1]] + lengths[scene_ids[-1]]

    def clock(self, video_sec: float) -> float:
        return round(max(0.0, video_sec - self.t0), 2)

    def frame(self, video_sec: float) -> int:
        return round((video_sec - self.t0) * FPS)

    def anchor_sec(self, scene_id: str, anchor: str) -> float:
        narration = lt.clean(self.scenes[scene_id]["narration"])
        offset = lt.anchor_offset(scene_id, narration, anchor)
        if offset is None:
            raise SystemExit(f"{scene_id}: a âncora \"{anchor}\" não está na fala")
        return self.starts[scene_id] + offset

    def plans(self) -> list[dict]:
        out = [{"key": sid, "scene": sid, "start": self.starts[sid]} for sid in self.scene_ids]
        for plan, following in zip(out, [*out[1:], {"start": self.end}], strict=True):
            plan["from"], plan["to"] = self.frame(plan["start"]), self.frame(following["start"])
        return out


def fill(item: dict, ev: dict, texts: list[str]) -> list[str]:
    """Põe o texto do quadros.txt no item, conforme o tipo do kit; devolve o que não coube no tipo."""
    kind = item["type"]
    problems: list[str] = []
    if kind == "text":
        item["text"] = texts[0]
        hl = item.pop("hl", None)
        if hl:
            if hl not in texts[0]:
                problems.append(f"{ev['id']}: o trecho \"{hl}\" não está no texto")
            item["parts"] = {"hl": hl}
    elif kind == "cutout":
        content = item["content"]
        if content["kind"] == "text":
            content["text"] = "\n".join(texts)
        elif content["kind"] == "document":
            content["title"], content["lines"] = texts[0], texts[1:]
    elif kind == "stamp":
        item["text"] = texts[0]
    elif kind == "rule" and "ticks" in item:
        for tick, label in zip(item["ticks"], texts, strict=True):
            tick["label"] = label
    elif kind == "fork":
        for branch, label in zip(item["branches"], texts, strict=True):
            branch["label"] = label
    elif kind == "arrow" and texts:
        item["label"] = texts[0]
    elif kind == "tag":
        item["text"] = texts[0]
    elif kind == "value":
        item["value"] = texts[0]
        if len(texts) > 1:
            item["detail"] = texts[1]
    elif texts:
        problems.append(f"{ev['id']}: o tipo {kind} não leva texto ({' // '.join(texts)})")
    return problems


def keyword(kid: str, text: str, frag: dict, at: float) -> list[dict]:
    """A keyword do roteiro em giz, em até três pedaços na mesma linha: antes, a palavra destacada (amarela, escrita
    quando a fala a diz, pelo evento `destaca`) e depois. Sem `marks`: no kit 0.30 a marca não sai com o item."""
    hl, size = frag.get("hl"), frag.get("size", "value")
    if not hl or hl not in text:
        return []
    head, tail = text.split(hl, 1)
    x, y = frag["x"], frag["y"]
    pieces = []
    for suffix, part, tone, mode in (("", head, None, "show"), ("-hl", hl, "accent", "write"), ("-fim", tail, None, "show")):
        if part.strip():
            piece = {"type": "text", "id": kid + suffix, "atSec": at, "text": part.strip(), "size": size, "x": round(x + text_width(part[:len(part) - len(part.lstrip())], size), 4), "y": y, "mode": mode}
            if tone:
                piece["tone"] = tone
            pieces.append(piece)
        x += text_width(part, size)
    return pieces


def leaving(items: list[dict], window: float = 0.6) -> None:
    """Quem entra ou se muda enquanto outro papel ainda está saindo pode cobri-lo (`over`): a saída leva 0,47 s, e
    a fala não espera."""
    for item in items:
        times = [item["atSec"], *(m["atSec"] for m in item.get("moves", []))]
        cover = [o["id"] for o in items if o is not item and "out" in o and o["atSec"] < item["atSec"] + 0.01
                 and any(o["out"]["atSec"] <= t + window for t in times) and o["out"]["atSec"] >= min(times) - window]
        if cover:
            item["over"] = sorted(set(item.get("over", [])) | set(cover))[:8]


def board_of(run: Run, events: list[dict], layout: dict) -> tuple[dict, list[str]]:
    """A lousa do kit para o trecho, e o que ficou de fora."""
    items: list[dict] = []
    marks: list[dict] = []
    missing: list[str] = []
    by_id: dict[str, dict] = {}
    groups: dict[str, list[dict]] = {}  # a keyword em pedaços: sai tudo junto
    changes: dict[str, dict] = {}
    for ev in events:
        spec = layout.get(ev["quadro"], {})
        at = run.clock(ev["videoSec"])
        base = ev["id"].split("#")[0]
        texts = [part.strip() for part in ev["texto"].split("//")] if ev["texto"] else []
        if ev["acao"] == "nasce":
            frag = copy.deepcopy(spec.get(ev["id"]))
            if not frag:
                missing.append(f"{ev['cena']} {ev['id']}: sem lugar no arranjo")
                continue
            anchors = frag.pop("ancoras", {})
            change = frag.pop("muda", None)
            if ev["tipo"] == "palavra":
                pieces = keyword(ev["id"], texts[0], frag, at)
                if not pieces:
                    missing.append(f"{ev['cena']} {ev['id']}: o trecho \"{frag.get('hl')}\" não está no texto")
                    continue
                items += pieces
                by_id[ev["id"]] = pieces[0]
                groups[ev["id"]] = pieces
                continue
            item = {"type": frag.pop("type"), "id": ev["id"], "atSec": at, **frag}
            if change:
                changes[ev["id"]] = change
            missing += fill(item, ev, texts)
            for dotted, phrase in anchors.items():
                set_path(item, dotted, run.clock(run.anchor_sec(ev["cena"], phrase)))
            items.append(item)
            by_id[ev["id"]] = item
        elif base not in by_id:
            missing.append(f"{ev['cena']} {ev['id']}: {ev['acao']} sem o item na lousa")
        elif ev["acao"] == "sai":
            for piece in groups.get(base, [by_id[base]]):
                piece["out"] = {"atSec": at}
        elif ev["acao"] == "destaca":
            word = next((p for p in groups.get(base, []) if p["id"] == f"{base}-hl"), None)
            if word is None:
                missing.append(f"{ev['cena']} {ev['id']}: destaca fora de uma keyword")
                continue
            word["atSec"] = max(at, word["atSec"])
        elif ev["acao"] == "muda":
            change = changes.get(base)
            if not change:
                missing.append(f"{ev['cena']} {ev['id']}: muda sem medida no arranjo")
                continue
            if "to" in change:
                by_id[base].setdefault("resize", []).append({"atSec": at, "to": change["to"]})
            by_id[base].setdefault("moves", []).append({"atSec": at, **{k: change[k] for k in ("x", "y", "dx", "dy") if k in change}})
        elif ev["acao"] == "marca":
            if ev["tipo"] not in MARKS:
                missing.append(f"{ev['cena']} {ev['id']}: marca {ev['tipo']} sem peça no kit")
                continue
            marks.append({"type": MARKS[ev["tipo"]], "atSec": at, "target": ev["id"]})
        elif ev["acao"] == "acende":
            content = by_id[base]["content"]
            content.setdefault("light", []).append({"regions": texts, "atSec": at, **({"tone": "alert"} if "alert" in ev["obs"] else {})})
        else:
            missing.append(f"{ev['cena']} {ev['id']}: ação {ev['acao']} sem peça no kit")
    leaving(items)
    board = {"id": run.board_id, "look": "chalk", "seed": SEED, "items": items}
    if marks:
        board["marks"] = marks
    return board, missing


def speech(words: list[list], start: float, end: float) -> list[dict]:
    """Uma palavra por trecho, no tempo da voz; palavras coladas não fecham a boca."""
    inside = [w for w in words if start <= w[1] < end]
    spans = []
    for word, following in zip(inside, [*inside[1:], None], strict=True):
        text = re.sub(r"[^\w\-]", "", word[0], flags=re.UNICODE)
        stop = following[1] if following and following[1] - word[2] < GLUE else word[2]
        length = round(min(stop, end) - word[1], 3)
        if text and length > 0.02:
            spans.append({"atSec": round(word[1] - start, 3), "durationSec": length, "text": text})
    return spans


def cues_of(run: Run, plan: dict, direction: dict) -> dict[str, list[dict]]:
    """Os gestos, expressões e olhares da capivara nesta cena do kit, no segundo da cena."""
    out: dict[str, list[dict]] = {}
    begin, length = plan["from"] / FPS, (plan["to"] - plan["from"]) / FPS
    for cue in direction.get(plan["scene"], []):
        at = round(run.clock(run.anchor_sec(plan["scene"], cue["ancora"])) - begin, 2)
        at = 0.0 if -1 / FPS <= at < 0 else at  # o corte cai no quadro inteiro, às vezes um pouco depois da palavra
        if not 0 <= at < length:
            raise SystemExit(f"{plan['scene']}: o gesto em \"{cue['ancora']}\" cai fora da cena")
        for field, key in (("gestures", "gesture"), ("expressions", "expression"), ("looks", "look")):
            if key in cue:
                entry = {"atSec": at, key: cue[key]}
                if "aim" in cue and key == "gesture":
                    entry["aim"] = {"on": BOARD["id"], "item": cue["aim"]}
                out.setdefault(field, []).append(entry)
    return {field: sorted(entries, key=lambda e: e["atSec"]) for field, entries in out.items()}


def scene_of(run: Run, plan: dict, board: dict, words: dict[str, list], direction: dict) -> dict:
    start, length = plan["from"] / FPS, (plan["to"] - plan["from"]) / FPS
    actor = {**ACTOR, **cues_of(run, plan, direction)}
    if FALA:
        scene_start = run.starts[plan["scene"]]
        spans = speech(words.get(plan["scene"], []), run.t0 + start - scene_start, run.t0 + start + length - scene_start)
        if spans:
            actor["speech"] = spans
    overlay = {"type": "board", "id": board["id"], "startAtSec": round(start, 4)}
    return {"id": plan["key"].lower(), **STAGE, "durationSec": round(length, 4),
            "props": [{**BOARD, "overlay": overlay}],
            "framings": [{"atSec": 0, "on": BOARD["id"], "fit": "surface"}],
            "actors": [actor]}


def voice(run_scenes: list[str], target: Path) -> float:
    frames, params = [], None
    for sid in run_scenes:
        wav = sorted((EPISODE / "voice").glob(f"{sid}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)[-1]
        with wave.open(str(wav), "rb") as audio:
            params = params or audio.getparams()
            frames.append(audio.readframes(audio.getnframes()))
    with wave.open(str(target), "wb") as out:
        out.setparams(params)
        for chunk in frames:
            out.writeframes(chunk)
    return sum(len(chunk) for chunk in frames) / (params.sampwidth * params.nchannels * params.framerate)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        raise SystemExit(__doc__)
    lote, wanted = argv[0], argv[1:]
    scenes = json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    by_id = {s["id"]: s for s in scenes}
    lengths = {s["id"]: lt.scene_length(s["id"], lt.clean(s["narration"])) for s in scenes}
    starts, t = {}, 0.0
    for s in scenes:
        starts[s["id"]] = t
        t += lengths[s["id"]]
    unheard = [sid for sid in wanted if lt.heard(sid) is None]
    if unheard:
        raise SystemExit(f"sem o tempo das palavras (rode o palavras.py): {' '.join(unheard)}")
    boards, problems = lt.build()
    if problems:
        raise SystemExit("quadros.txt com problema: " + "; ".join(problems))
    events = sorted(({**e, "quadro": b["id"]} for b in boards for e in b["events"]), key=lambda e: e["videoSec"])
    words = {s["id"]: (lt.heard(s["id"]) or {}).get("words", []) for s in scenes}
    layout, direction = load("arranjo.json"), load("direcao.json")
    out = HERE / "lotes" / lote
    out.mkdir(parents=True, exist_ok=True)
    content = {"version": 2, "format": "landscape-hd", "fps": FPS, "style": "pencil-sketch", "assets": ASSETS, "boards": [], "scenes": []}
    report = {"lote": lote, "trechos": []}
    offset = 0.0
    chunks = []
    for n, scene_ids in enumerate(runs_of([s["id"] for s in scenes], wanted), 1):
        run = Run(n, scene_ids, by_id, starts, lengths)
        board, missing = board_of(run, [e for e in events if e["cena"] in scene_ids], layout)
        plans = run.plans()
        content["boards"].append(board)
        content["scenes"] += [scene_of(run, plan, board, words, direction) for plan in plans]
        chunk = out / f"voz-{run.board_id}.wav"
        seconds = voice(scene_ids, chunk)
        chunks.append(chunk)
        report["trechos"].append({
            "quadro": run.board_id, "cenas": scene_ids, "comecaNoLoteSec": round(offset, 3), "vozSec": round(seconds, 3),
            "videoSec": round(plans[-1]["to"] / FPS, 3), "itens": len(board["items"]), "faltam": missing,
            "planos": [{"plano": p["key"], "comecaSec": round(p["from"] / FPS, 3), "duraSec": round((p["to"] - p["from"]) / FPS, 3)} for p in plans],
        })
        offset += plans[-1]["to"] / FPS
    if len(chunks) == 1:
        chunks[0].replace(out / "voz.wav")
    (out / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "planos.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for trecho in report["trechos"]:
        print(f"{trecho['quadro']}: {' '.join(trecho['cenas'])} | {len(trecho['planos'])} cenas do kit | vídeo {trecho['videoSec']} s, "
              f"voz {trecho['vozSec']} s | {trecho['itens']} itens | {len(trecho['faltam'])} de fora")
        for line in trecho["faltam"]:
            print("   falta:", line)
    print(f"lote {lote}: {len(content['scenes'])} cenas do kit, {offset:.1f} s -> {out / 'content.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
