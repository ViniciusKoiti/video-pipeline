"""Efeitos sonoros do quadro branco do cem-reais-dinheiro-pt (ADR 035; pedido do dono em 2026-11-21).

Lê o que cada lote de fato desenhou (`lotes/<lote>/content.json`, na ordem da emenda), escolhe um som do SFX Kit
(CC0) para cada coisa que acontece no quadro e grava `sfx.json` no formato do pipeline (cena + deslocamento em
segundos), conferido pelo `plan_problems` (som no kit, hash, momento dentro da cena, densidade). Depois soma os
efeitos numa trilha só, com o ganho do `resolve_sfx` (relação voz/efeito do kit, menos sob a fala), e mistura com a
voz no alvo de loudness do vídeo longo (−14 LUFS), sem recodificar a imagem. Rodar da raiz do repositório:

    uv run --no-sync python data/episodes/cem-reais-dinheiro-pt/kit/sfx_quadro.py

Saídas: `kit/sfx.json`, `lotes/episodio/sfx.wav` e `lotes/episodio/cem-reais-quadro-com-voz-sfx.mp4`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import linha_do_tempo as lt  # noqa: E402
from app.pipeline.models.speech import Speech  # noqa: E402
from app.pipeline.sound.sfx import load_kit, load_plan, plan_problems, resolve_sfx  # noqa: E402

EPISODE = HERE.parent
OUT = HERE / "lotes" / "episodio"
LOTES = ("abertura", "regua", "meio", "antes-moedas", "colunas", "inflacao", "fecho")
RATE = 48000
FPS = 30
WRITE = {"text", "value", "calc", "sign", "tag"}
TARGET_LUFS = -14.0  # alvo do vídeo longo (CLAUDE.md §4)
WRITING_GAP = 0.15  # um som de escrita só começa quando o anterior está acabando


def events_of(board: dict, offset: float) -> list[tuple[float, str, str, bool]]:
    """(momento no vídeo, som, nota, é escrita) para cada coisa que acontece no quadro do lote."""
    out: list[tuple[float, str, str, bool]] = []

    def add(at: float, sound: str, note: str, writing: bool = False) -> None:
        out.append((round(offset + at, 3), sound, note, writing))

    for item in board["items"]:
        kind, at, ident = item["type"], item["atSec"], item["id"]
        if kind == "drawing" and item.get("name") == "coin":
            add(at + 0.3, "money-coin-drop", f"{ident}: a moeda do troco")
        elif kind == "drawing" or kind in ("bar", "pie"):
            add(at, "writing-marker-draw", f"{ident}: desenho", True)
        elif kind == "scale":
            add(at, "writing-marker-draw", f"{ident}: a balança", True)
            for side in ("left", "right"):
                for load in item[side]["loads"]:
                    add(load["atSec"] + load.get("durationSec", 0.6), "impact-medium-soft", f"{ident}: a carga assenta ({side})")
        elif kind in ("arrow", "rule"):
            add(at, "writing-marker-tick", f"{ident}: traço", True)
        elif kind in WRITE:
            text = str(item.get("text") or item.get("value") or "".join(p.get("text", "") for p in item.get("parts", []) if isinstance(p, dict)))
            long_text = len(re.sub(r"\s", "", text)) >= 6
            add(at, "writing-marker-write" if long_text else "writing-marker-tick", f"{ident}: {text[:30]}", True)
        if "stretch" in item:
            add(item["stretch"]["atSec"], "transform-stretch", f"{ident}: a etiqueta estica")
        for move in item.get("moves", []):
            length = move.get("durationSec", 0.6)
            add(move["atSec"] + length / 2, "swish-soft", f"{ident}: desliza")
        for change in item.get("resize", []):
            if change["to"] < 1:
                add(change["atSec"], "transform-shrink", f"{ident}: encolhe")
        if kind == "bar" and ("fillAtSec" in item or "growAtSec" in item):
            add(item.get("fillAtSec", item.get("growAtSec")), "writing-highlighter", f"{ident}: a barra enche")
    for mark in board.get("marks", []):
        sound = "writing-highlighter" if mark["type"] == "paint" else "writing-marker-tick"
        add(mark["atSec"], sound, f"marca {mark['type']} em {mark['target']}", True)
    for erase in board.get("erase", []):
        add(erase["atSec"], "writing-wipe", "apaga " + ("o quadro" if erase["target"] == "all" else "uma parte"))
    for move in board.get("moves", []):
        add(move["atSec"] + move.get("durationSec", 1.0) / 2, "whoosh-slow-soft", "o grupo desliza e diminui")
    return out


def read_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as audio:
        width, channels, rate = audio.getsampwidth(), audio.getnchannels(), audio.getframerate()
        raw = audio.readframes(audio.getnframes())
    if width == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        data = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        data = np.where(data >= 1 << 23, data - (1 << 24), data) / float(1 << 23)
    else:
        data = np.frombuffer(raw, dtype={2: np.int16, 4: np.int32}[width]).astype(np.float64) / float(1 << (8 * width - 1))
    data = data.reshape(-1, channels).mean(axis=1)
    if rate != RATE:
        raise SystemExit(f"{path.name}: {rate} Hz, esperava {RATE}")
    return data


def lufs(path: Path) -> float:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def main() -> int:
    kit = load_kit(ROOT / "data")
    if kit is None:
        raise SystemExit("falta o SFX Kit em data/sfx/kit/")
    scenes = json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    starts, lengths, t = {}, {}, 0.0
    for s in scenes:
        starts[s["id"]], lengths[s["id"]] = t, lt.scene_length(s["id"], lt.clean(s["narration"]))
        t += lengths[s["id"]]
    raw, offset = [], 0.0
    for lote in LOTES:
        plan = json.loads((HERE / "lotes" / lote / "planos.json").read_text(encoding="utf-8"))
        content = json.loads((HERE / "lotes" / lote / "content.json").read_text(encoding="utf-8"))
        for trecho, board in zip(plan["trechos"], content["boards"], strict=True):
            raw += events_of(board, offset + trecho["comecaNoLoteSec"])
        offset += sum(tr["videoSec"] for tr in plan["trechos"])
    raw.sort()
    kept, writing_until = [], -1.0
    for moment, sound, note, writing in raw:
        if writing:
            if moment < writing_until - WRITING_GAP:
                continue
            writing_until = moment + kit.sounds[sound].body_end
        kept.append((moment, sound, note))
    order = [s["id"] for s in scenes]
    cues = []
    for moment, sound, note in kept:
        sid = next(x for x in reversed(order) if starts[x] <= moment + 1e-6)
        within = min(max(0.0, moment - starts[sid]), lengths[sid] - 0.01)
        cues.append({"sound": sound, "scene": sid, "offset_s": round(within, 3), "note": note})
    (HERE / "sfx.json").write_text(json.dumps({"cues": cues}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    plan = load_plan(HERE / "sfx.json")
    speeches = {sid: Speech(seconds=lengths[sid]) for sid in order}
    narrations = {s["id"]: s["narration"] for s in scenes}
    errors, warnings = plan_problems(plan, kit, starts, lengths, narrations, speeches)
    for line in errors:
        print("erro:", line)
    for line in warnings:
        print("alerta:", line)
    if errors:
        return 1
    voice = OUT / "voz.wav"
    placed = resolve_sfx(plan, kit, starts, narrations, speeches, voice_lufs=lufs(voice))
    track = np.zeros(int((offset + 1) * RATE))
    for p in placed:
        data = read_mono(Path(p.file))[int(p.trim_s * RATE):] * 10 ** (p.gain_db / 20)
        begin = int(p.start_s * RATE)
        track[begin:begin + len(data)] += data[: len(track) - begin]
    with wave.open(str(OUT / "sfx.wav"), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
    target = OUT / "cem-reais-quadro-com-voz-sfx.mp4"
    graph = ("[1:a]aformat=sample_rates=48000:channel_layouts=mono[v];[2:a]aformat=sample_rates=48000:channel_layouts=mono[e];"
             f"[v][e]amix=inputs=2:normalize=0:dropout_transition=0,aformat=channel_layouts=stereo,"
             f"loudnorm=I={TARGET_LUFS:.0f}:TP=-1.5:LRA=11,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(OUT / "cem-reais-quadro-com-voz.mp4"), "-i", str(voice),
                    "-i", str(OUT / "sfx.wav"), "-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", str(target)], check=True)
    counts: dict[str, int] = {}
    for p in placed:
        counts[p.sound] = counts.get(p.sound, 0) + 1
    print(f"{len(raw)} eventos no quadro, {len(placed)} efeitos ({sum(p.under_speech for p in placed)} sob a fala) -> {target}")
    print("  " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
