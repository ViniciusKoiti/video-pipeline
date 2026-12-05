"""Monta um lote do cem-reais-dinheiro-pt no formato do motion-kit (quadro livre, kit 0.23 / motion-video 0.17).

Junta o roteiro aprovado (`scenes.json`), o tempo de cada palavra na voz (`palavras/`), os eventos dos quadros
(`quadros.txt`, pelo `linha_do_tempo.py`), o lugar de cada item (`arranjo.json`) e a direção da capivara por plano
(`direcao.json`), e grava em `lotes/<lote>/`:

- `content.json`: o conteúdo que o kit lê (`boards` + uma cena `cast` por plano);
- `voz.wav`: a voz das cenas do lote, emendada, para juntar ao vídeo depois do render;
- `planos.json`: cada plano com o começo e a duração, e o que ficou de fora por falta de peça no kit.

Cenas vizinhas no roteiro formam um trecho, com um quadro e um relógio só; o corte entre planos cai em quadro
inteiro (30 fps), para a soma dos planos bater com a voz. Rodar da raiz do repositório:

    python3 -I data/episodes/cem-reais-dinheiro-pt/kit/montar.py <lote> S16 S39 S40 ...
"""

from __future__ import annotations

import copy
import json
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
STAGE = {"type": "cast", "floorY": 0.9259, "camera": {"horizon": 0.4602}, "floor": {"fill": "#c9a37a", "guides": 0},
         "light": {"shadow": 0.2, "direction": -0.3}}
WALL = {"id": "parede", "kind": "studio-wall", "x": 0.5, "z": 1.15, "height": 1.0185}
BOARD = {"id": "quadro", "kind": "white-board", "x": 0.6425, "z": 1.14, "height": 0.9373}
ACTOR = {"id": "capivara", "character": "capivara", "x": 0.1563, "size": 0.6204}
MARKS = {"circulo": "circle", "risco": "strike", "x": "cross", "sublinha": "underline", "destaque": "highlight"}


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


def prefixed(ref: str, board: str) -> str:
    return f"{board.lower()}-{ref}"


def plan_kind(description: str) -> str:
    text = description.lower()
    if "plano médio e depois close" in text:
        return "misto"
    return "close" if "close do quadro" in text and "plano médio" not in text else "medio"


class Run:
    """Um trecho de cenas vizinhas: um quadro do kit, um relógio, os planos em quadros inteiros."""

    def __init__(self, number: int, scene_ids: list[str], scenes: dict[str, dict], starts: dict[str, float], lengths: dict[str, float]):
        self.board_id = f"t{number}"
        self.scene_ids, self.scenes, self.starts, self.lengths = scene_ids, scenes, starts, lengths
        self.t0 = starts[scene_ids[0]]
        self.end = starts[scene_ids[-1]] + lengths[scene_ids[-1]]

    def clock(self, video_sec: float) -> float:
        return round(max(0.0, video_sec - self.t0), 2)

    def frame(self, video_sec: float) -> int:
        return round((video_sec - self.t0) * FPS)

    def plans(self) -> list[dict]:
        out = []
        for sid in self.scene_ids:
            narration = lt.clean(self.scenes[sid]["narration"])
            for k, shot in enumerate(self.scenes[sid]["shots"]):
                offset = 0.0 if k == 0 else lt.anchor_offset(sid, narration, lt.clean(shot["anchor"]))
                if offset is None:
                    raise SystemExit(f"{sid} plano {k}: a âncora do plano não está na fala")
                out.append({"key": f"{sid}.{k}", "scene": sid, "start": self.starts[sid] + offset,
                            "kind": plan_kind(shot.get("search_query", ""))})
        for plan, following in zip(out, [*out[1:], {"start": self.end}], strict=True):
            plan["from"], plan["to"] = self.frame(plan["start"]), self.frame(following["start"])
        return [p for p in out if p["to"] > p["from"]]


def split_text(text: str) -> list[str]:
    return [part.strip() for part in text.split("//")]


def set_field(item: dict, field: str, value: object) -> None:
    """Grava um campo do item; "first.valueText" entra dentro de `first`."""
    if "." in field:
        outer, inner = field.split(".", 1)
        item.setdefault(outer, {})[inner] = value
    else:
        item[field] = value


def board_of(run: Run, events: list[dict], layout: dict) -> tuple[dict, list[str]]:
    """O quadro do kit para o trecho, e o que ficou de fora por falta de peça."""
    items, marks, erases, missing, moves = [], [], [], [], []
    axes: dict[str, dict] = {}
    parts: dict[str, str] = {}  # evento que é um texto de outro item (rótulo da seta, topo da barra) -> o trecho dele
    skipped: set[str] = set()
    by_id: dict[str, dict] = {}
    for ev in events:
        q, pid, at = ev["quadro"], prefixed(ev["id"], ev["quadro"]), run.clock(ev["videoSec"])
        spec = layout.get(q, {})
        for axis in spec.get("eixos", []):
            axes.setdefault(prefixed(axis["id"], q), {**axis, "id": prefixed(axis["id"], q)})
        frag = copy.deepcopy(spec.get("itens", {}).get(ev["id"], {}))
        target = spec.get("alvos", {}).get(ev["id"], ev["id"])
        texts = split_text(ev["texto"]) if ev["texto"] else []
        if ev["acao"] == "nasce":
            if not frag or "falta" in frag:
                missing.append(f"{ev['cena']} {q} {ev['id']}: {frag.get('falta', 'sem lugar no arranjo')} ({ev['tipo']} {ev['texto'] or ev['obs']})")
                skipped.add(pid)
                continue
            if "nota_falta" in frag:  # o item entra, mas uma parte dele ainda não existe no kit
                missing.append(f"{ev['cena']} {q} {ev['id']}: {frag.pop('nota_falta')}")
            if "label_de" in frag:  # forma antiga: o texto ao lado de uma seta
                frag = {"em": frag["label_de"], "campo": "label", "quando": "labelAtSec", "trecho": "label"}
            if "carga" in frag:  # a carga de um prato da balança que já nasceu: o evento só marca quando ela entra
                owner = by_id[prefixed(frag["carga"], q)]
                for load in owner[frag["lado"]]["loads"]:
                    load["atSec"] = at
                continue
            if "rotulo" in frag:  # o texto embaixo de um prato (rótulo e preço): nasce na hora do evento
                for ref, side in frag["rotulo"]:
                    owner = by_id[prefixed(ref, q)]
                    owner[side].update({"label": texts[0], "labelAtSec": at, **({"detail": texts[1]} if len(texts) > 1 else {})})
                parts[pid] = f"{by_id[prefixed(frag['rotulo'][0][0], q)]['id']}#{frag['rotulo'][0][1]}"
                continue
            if "em" in frag:  # este evento é um texto de outro item: o topo da barra, o rótulo do círculo, o texto da seta
                owner = by_id[prefixed(frag["em"], q)]
                set_field(owner, frag["campo"], texts[0])
                if frag.get("quando") == "fim-estica":  # o valor da etiqueta que estica é escrito quando a fala o diz
                    owner["stretch"]["durationSec"] = round(min(2.5, max(0.6, at - owner["stretch"]["atSec"])), 2)
                elif frag.get("quando"):
                    owner[frag["quando"]] = at
                parts[pid] = f"{owner['id']}#{frag['trecho']}"
                continue
            if frag.get("type") == "regua":  # uma linha da régua: o nome e os dois preços, um depois do outro
                for suffix, text, x, anchor, delay in zip(("", "-94", "-26"), texts, frag["x"], ("start", "end", "end"), (0.0, 0.35, 0.7), strict=True):
                    items.append({"type": "text", "id": pid + suffix, "text": text, "size": frag.get("size", "value"), "x": x, "y": frag["y"],
                                  "anchor": anchor, "atSec": round(at + delay, 2)})
                continue
            if frag.get("type") == "coluna":  # uma coluna da lista do alto: o desenho pequeno, o nome e os dois preços
                width = frag.get("wd", 0.05)
                items.append({"type": "drawing", "id": pid + "-d", "name": frag["desenho"], "x": round(frag["x"] - width / 2, 4),
                              "y": frag.get("yd", 0.03), "w": width, "atSec": at, "durationSec": 0.3})
                for suffix, text, y, delay in zip(("", "-94", "-26"), texts, frag["y"], (0.3, 0.42, 0.54), strict=True):
                    items.append({"type": "text", "id": pid + suffix, "text": text, "size": "detail", "x": frag["x"], "y": y,
                                  "anchor": "middle", "atSec": round(at + delay, 2), "durationSec": 0.2})
                continue
            item = {"type": frag.pop("type"), "id": pid, "atSec": at}
            forced = re.search(r"dur=([\d.]+)", ev["obs"])
            if forced:
                item["durationSec"] = float(forced.group(1))
            fields = frag.pop("textos", None)
            extra_tag = frag.pop("etiqueta", None)
            extras = frag.pop("com", [])  # peças fixas que nascem junto (as marcas e os números de uma régua)
            paints = frag.pop("pintar", [])  # [sufixo do item, até onde pinta, atraso]
            if item["type"] == "tag":
                if texts and texts[0]:
                    item["text"] = texts[0]
            elif item["type"] == "scale":
                for side in ("left", "right"):
                    for load in frag[side]["loads"]:
                        load.setdefault("atSec", round(at + 0.5, 2) if side == "left" else None)
            elif item["type"] == "text":
                item["text"] = texts[0]
            elif item["type"] == "value":
                item["value"] = texts[0]
                if len(texts) > 1:  # o detail é opcional no value (kit 72d8c96)
                    item["detail"] = texts[1]
            elif item["type"] == "sign":
                item["sign"] = texts[0]
            elif item["type"] == "calc":
                frag.setdefault("parts", [{"text": texts[0]}])
            elif item["type"] in ("bar", "pie"):
                for field, text in zip(fields or ("valueText", "detail"), texts, strict=False):
                    set_field(item, field, text)
            for key in ("from", "to"):
                if isinstance(frag.get(key), str):
                    frag[key] = prefixed(frag[key], q)
            if "axis" in frag:
                frag["axis"] = prefixed(frag["axis"], q)
            if "over" in frag:
                frag["over"] = [prefixed(o, q) for o in frag["over"]]
            if "attach" in frag:
                frag["attach"] = prefixed(frag["attach"], q)
            if "stretch" in frag:
                frag["stretch"]["axis"] = prefixed(frag["stretch"]["axis"], q)
            for key, value in frag.items():  # o que o arranjo traz por cima: lugar, valor, cor; `first` se junta ao que o texto pôs
                item[key] = {**value, **item.get(key, {})} if isinstance(value, dict) and isinstance(item.get(key), dict) else value
            items.append(item)
            by_id[pid] = item
            for extra in extras:
                extra = dict(extra)
                suffix, delay = extra.pop("sufixo"), extra.pop("depoisSec", 0.3)
                piece = {**extra, "id": pid + suffix, "atSec": round(at + delay, 2)}
                if "axis" in piece:
                    piece["axis"] = prefixed(piece["axis"], q)
                items.append(piece)
                by_id[piece["id"]] = piece
            for suffix, upto, delay in paints:
                marks.append({"type": "paint", "atSec": round(at + delay, 2), "target": pid + suffix, "to": upto})
            if extra_tag is not None:  # o desenho nasce com uma etiqueta presa (o pão com a etiqueta que sobe e desce)
                tag = {"type": "tag", "id": pid + "-etq", "atSec": round(at + extra_tag.pop("depoisSec", 0.7), 2), "attach": pid, **extra_tag}
                items.append(tag)
                by_id[pid + "-etq"] = tag
        elif ev["acao"] == "marca":
            refs = [prefixed(one, q) for one in (target if isinstance(target, list) else [target])]
            if any(ref.split("#")[0] in skipped for ref in refs):
                missing.append(f"{ev['cena']} {q} {ev['id']}: marca {ev['tipo']} sem alvo no quadro")
                continue
            if ev["tipo"] == "pinta":
                paint = spec.get("pinturas", {}).get(ev["id"])
                if not paint:
                    missing.append(f"{ev['cena']} {q} {ev['id']}: pintar fatia sem medida no arranjo")
                    continue
                marks.append({"type": "paint", "atSec": at, "target": refs[0], **paint})
                continue
            if ev["tipo"] not in MARKS:
                missing.append(f"{ev['cena']} {q} {ev['id']}: marca {ev['tipo']} ainda sem peça no kit")
                continue
            refs = [parts.get(ref, ref) for ref in refs]
            marks.append({"type": MARKS[ev["tipo"]], "atSec": at, "target": refs if len(refs) > 1 else refs[0]})
        elif ev["acao"] == "apaga":
            if ev["tipo"] == "item":
                if pid not in skipped:  # vai junto o que o arranjo prende ao item (a seta dele, a etiqueta presa)
                    together = [prefixed(one, q) for one in spec.get("junto", {}).get(ev["id"], [])]
                    together += [pid + "-etq"] if pid + "-etq" in by_id else []
                    erases.append({"atSec": at, "target": [pid, *together]})
            elif ev["tipo"] == "regiao":
                erases.append({"atSec": at, "target": {"region": spec["regioes"][ev["id"]]}})
            elif items:  # apagar um quadro que ainda está limpo neste trecho não mostra nada
                # no plano médio ela anda ao longo do quadro com o apagador (sweep); no close, só o apagador passa
                erases.append({"atSec": at, "target": "all", **({"sweep": True} if ev["tipo"] == "quadro-gesto" else {})})
        elif ev["tipo"] in ("preenche", "cresce") and pid in by_id:  # a barra vazia que enche, a coluna que sobe ao segundo nível
            owner = by_id[pid]
            owner["fillAtSec" if ev["tipo"] == "preenche" else "growAtSec"] = at
            for field, text in zip(("valueText", "detail"), texts, strict=False):
                owner[field] = text
        elif ev["tipo"] == "estica" and pid in by_id:  # a etiqueta que estica pelo eixo (o valor vem no evento do fim)
            by_id[pid]["stretch"]["atSec"] = at
        elif ev["tipo"] in ("sobe", "desce") and pid in by_id:  # a etiqueta presa ao pão sobe ou desce, com a seta
            owner = by_id.get(pid + "-etq", by_id[pid])
            step = spec.get("passos", {}).get(ev["id"], 0.04)
            slow = "devagar" in ev["obs"]
            owner.setdefault("moves", []).append({"atSec": at, "dy": -step if ev["tipo"] == "sobe" else step,
                                                  "durationSec": 1.5 if slow else 0.8, "arrow": True})
        elif ev["tipo"] == "encolhe" and pid in by_id:  # a nota que encolhe (e, se o arranjo diz, desliza até um ponto)
            change = spec["mudancas"][ev["id"]]
            length = change.get("durationSec", 0.9)
            by_id[pid].setdefault("resize", []).append({"atSec": at, "to": change["to"], "durationSec": length})
            if "ate" in change:
                by_id[pid].setdefault("moves", []).append({"atSec": at, **change["ate"], "durationSec": length})
        elif ev["tipo"] == "grupo":  # itens que deslizam e diminuem juntos, sem redesenhar
            group = spec["grupos"][ev["id"]]
            moves.append({"atSec": at, "durationSec": group.get("durationSec", 1.0),
                          "targets": [prefixed(t, q) for t in group["targets"]], "to": group["to"]})
        else:
            missing.append(f"{ev['cena']} {q} {ev['id']}: muda ({ev['tipo']}) ainda sem peça no kit")
    board = {"id": run.board_id, "items": items}
    if moves:
        board["moves"] = moves
    if axes:
        board["axes"] = list(axes.values())
    if marks:
        board["marks"] = marks
    if erases:
        board["erase"] = erases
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


def scene_of(run: Run, plan: dict, board: dict, words: dict[str, list], direction: dict) -> dict:
    start, length = plan["from"] / FPS, (plan["to"] - plan["from"]) / FPS
    born = [i for i in board["items"] if start <= i["atSec"] < start + length]
    wiped = any(e["target"] == "all" and start <= e["atSec"] < start + length for e in board.get("erase", []))
    overlay: dict = {"type": "board", "id": board["id"], "startAtSec": round(start, 4)}
    actor = dict(ACTOR)
    scene = {"id": plan["key"].lower().replace(".", "-p"), **STAGE, "durationSec": round(length, 4)}
    if plan["kind"] == "close":
        scene["framings"] = [{"atSec": 0, "on": "quadro", "fit": "surface"}]
    else:
        scene_start = run.starts[plan["scene"]]
        spans = speech(words.get(plan["scene"], []), run.t0 + start - scene_start, run.t0 + start + length - scene_start)
        if spans:
            actor["speech"] = spans
        if born:
            overlay["writer"] = "capivara"
        if wiped:
            overlay["eraser"] = "capivara"
        if not born and not wiped:
            overlay["pen"] = False
        if plan["kind"] == "misto":
            first = min((i["atSec"] for i in born), default=start + length / 2)
            scene["framings"] = [{"atSec": round(max(0.4, first - start - 0.3), 2), "travelSec": 0.5, "on": "quadro", "fit": "surface"}]
    for field, cues in direction.get(plan["key"], {}).items():
        actor[field] = [{**cue, **({"aim": {"on": "quadro", "item": cue["aim"]}} if "aim" in cue else {})} for cue in cues]
    scene["props"] = [dict(WALL), {**BOARD, "overlay": overlay}]
    scene["actors"] = [actor]
    return scene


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
    boards, problems = lt.build()
    if problems:
        raise SystemExit("quadros.txt com problema: " + "; ".join(problems))
    events = sorted(({**e, "quadro": b["id"]} for b in boards for e in b["events"]), key=lambda e: e["videoSec"])
    words = {s["id"]: (lt.heard(s["id"]) or {}).get("words", []) for s in scenes}
    layout, direction = load("arranjo.json"), load("direcao.json")
    out = HERE / "lotes" / lote
    out.mkdir(parents=True, exist_ok=True)
    content = {"version": 2, "format": "landscape-hd", "fps": FPS, "style": "pencil-sketch", "assets": {}, "boards": [], "scenes": []}
    report = {"lote": lote, "trechos": []}
    offset = 0.0
    for n, scene_ids in enumerate(runs_of([s["id"] for s in scenes], wanted), 1):
        run = Run(n, scene_ids, by_id, starts, lengths)
        board, missing = board_of(run, [e for e in events if e["cena"] in scene_ids], layout)
        plans = run.plans()
        content["boards"].append(board)
        content["scenes"] += [scene_of(run, plan, board, words, direction) for plan in plans]
        seconds = voice(scene_ids, out / f"voz-{run.board_id}.wav")
        report["trechos"].append({
            "quadro": run.board_id, "cenas": scene_ids, "comecaNoLoteSec": round(offset, 3), "vozSec": round(seconds, 3),
            "videoSec": round(plans[-1]["to"] / FPS, 3), "itens": len(board["items"]), "faltam": missing,
            "planos": [{"plano": p["key"], "tipo": p["kind"], "comecaSec": round(p["from"] / FPS, 3), "duraSec": round((p["to"] - p["from"]) / FPS, 3)} for p in plans],
        })
        offset += plans[-1]["to"] / FPS
    (out / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "planos.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for trecho in report["trechos"]:
        print(f"{trecho['quadro']}: {' '.join(trecho['cenas'])} | {len(trecho['planos'])} planos | vídeo {trecho['videoSec']} s, voz {trecho['vozSec']} s | "
              f"{trecho['itens']} itens | {len(trecho['faltam'])} de fora")
        for line in trecho["faltam"]:
            print("   falta:", line)
    print(f"lote {lote}: {len(content['scenes'])} cenas do kit, {offset:.1f} s -> {out / 'content.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
