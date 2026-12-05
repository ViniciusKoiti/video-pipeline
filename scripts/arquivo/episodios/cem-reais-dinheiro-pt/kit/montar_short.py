"""Monta um Short vertical cortado do cem-reais-dinheiro-pt (quadro alto do kit, `surface: "tall"`, 9:16).

Estrutura (regra do dono de 2026-11-09, CLAUDE.md §4): a capivara pergunta em plano médio (fala nova, `falas_shorts.py`),
o corpo é o quadro alto em close com as cenas do longo (as mesmas tomadas de voz e os mesmos eventos de `quadros.txt`,
no arranjo vertical de `arranjo-vertical.json`), e a capivara fecha chamando para o canal. Grava em `lotes/<short>/`:
`content.json` (o que o kit lê), `voz.wav`, `sfx.wav` e `planos.json`; depois do render, `misturar(<short>)` junta
voz, efeitos e uma faixa da trilha (a mesma conta do render: ducking, −14 LUFS). Rodar da raiz do repositório:

    uv run --no-sync python data/episodes/cem-reais-dinheiro-pt/kit/montar_short.py montar <short>
    uv run --no-sync python data/episodes/cem-reais-dinheiro-pt/kit/montar_short.py misturar <short> <video.mp4>
"""

from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import linha_do_tempo as lt  # noqa: E402
import montar  # noqa: E402
import sfx_quadro  # noqa: E402
from app.media.constants.loudness_constants import LoudnessConstants  # noqa: E402
from app.pipeline.models.episode_music import EpisodeMusic  # noqa: E402
from app.pipeline.sound.sfx import load_kit  # noqa: E402
from app.render.ffmpeg import music_mix  # noqa: E402

EPISODE = HERE.parent
FPS, GAP = 30, 0.25  # respiro depois da pergunta e antes do fecho
STAGE = {"type": "cast", "floorY": 0.9, "camera": {"horizon": 0.45}, "floor": {"fill": "#c9a37a", "guides": 0},
         "light": {"shadow": 0.2, "direction": -0.3}}
WALL = {"id": "parede", "kind": "studio-wall", "x": 0.5, "z": 1.15, "height": 1.8}
BOARD = {"id": "quadro", "kind": "white-board-tall", "x": 0.5, "z": 1.14, "height": 1.3}
SHORTS = {
    "cem-reais-short-cesta-pt": {"cenas": ["S01", "S02", "S03", "S04", "S05"], "corta": {}, "chamada": "58 QUILOS DE PÃO\\NCOM R$ 100?", "trilha": ("ytal-happy-tails", 0),
                                 "abertura": {"gestures": [{"atSec": 0.2, "gesture": "open"}], "expressions": [{"atSec": 0.1, "expression": "raised"}]},
                                 "fecho": {"gestures": [{"atSec": 0.3, "gesture": "point", "aim": {"on": "quadro", "item": "q1-cesta-1994"}}],
                                           "expressions": [{"atSec": 0.1, "expression": "smile"}]}},
    "cem-reais-short-moedas-pt": {"cenas": ["S39", "S40", "S41", "S42", "S43"], "corta": {"S39": 3}, "chamada": "UM TRILHÃO VIROU\\NMENOS DE 1 CENTAVO", "trilha": ("ytal-alias", 0),
                                  "abertura": {"gestures": [{"atSec": 0.2, "gesture": "think"}], "expressions": [{"atSec": 0.1, "expression": "suspicious"}]},
                                  "fecho": {"gestures": [{"atSec": 0.3, "gesture": "open"}], "expressions": [{"atSec": 0.1, "expression": "smile"}]}},
    "cem-reais-short-nota-pt": {"cenas": ["S16", "S62", "S63"], "corta": {}, "chamada": "R$ 100 GUARDADOS\\NDESDE 1994", "trilha": ("ytal-spirit-of-fire", 0), "fecho_x": 0.73,
                                "abertura": {"gestures": [{"atSec": 0.2, "gesture": "raise"}], "expressions": [{"atSec": 0.1, "expression": "raised"}]},
                                "fecho": {"gestures": [{"atSec": 0.3, "gesture": "point", "aim": {"on": "quadro", "item": "q13-nota-guardada"}}],
                                          "expressions": [{"atSec": 0.1, "expression": "smile"}]}},
}


def frames(path: Path, start: float = 0.0) -> tuple[bytes, wave._wave_params]:
    with wave.open(str(path), "rb") as audio:
        params = audio.getparams()
        audio.setpos(int(start * params.framerate))
        return audio.readframes(params.nframes - int(start * params.framerate)), params


def scene_wav(sid: str) -> Path:
    return sorted((EPISODE / "voice").glob(f"{sid}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)[-1]


def montar_short(name: str) -> int:
    spec, short_dir = SHORTS[name], ROOT / "data" / "episodes" / name
    falas = json.loads((short_dir / "falas.json").read_text(encoding="utf-8"))
    scenes = {s["id"]: s for s in json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]}
    long_start, t = {}, 0.0
    for s in scenes.values():
        long_start[s["id"]] = t
        t += lt.scene_length(s["id"], lt.clean(s["narration"]))
    out = HERE / "lotes" / name
    out.mkdir(parents=True, exist_ok=True)
    # a voz: pergunta, respiro, as cenas (cortadas no começo se for o caso), respiro, fecho
    chunks, params, cursor, short_start, trim = [], None, 0.0, {}, {}
    def add(data: bytes, p: wave._wave_params) -> float:
        nonlocal params
        params = params or p
        if (p.framerate, p.nchannels, p.sampwidth) != (params.framerate, params.nchannels, params.sampwidth):
            raise SystemExit("WAVs com formatos diferentes")
        chunks.append(data)
        return len(data) / (p.sampwidth * p.nchannels * p.framerate)
    def silence(seconds: float) -> float:
        return add(b"\x00" * (int(seconds * params.framerate) * params.sampwidth * params.nchannels), params)
    cursor += add(*frames(short_dir / falas["abertura"]["arquivo"]))
    cursor += silence(GAP)
    body_start = cursor
    for sid in spec["cenas"]:
        words = (lt.heard(sid) or {}).get("words", [])
        trim[sid] = words[spec["corta"][sid]][1] if sid in spec["corta"] else 0.0
        short_start[sid] = cursor
        cursor += add(*frames(scene_wav(sid), trim[sid]))
    body_end = cursor
    cursor += silence(GAP)
    fecho_start = cursor
    cursor += add(*frames(short_dir / falas["fecho"]["arquivo"]))
    with wave.open(str(out / "voz.wav"), "wb") as voz:
        voz.setparams(params)
        for chunk in chunks:
            voz.writeframes(chunk)
    # o quadro: os eventos das cenas do corte, no relógio do Short
    boards, problems = lt.build()
    if problems:
        raise SystemExit("quadros.txt com problema: " + "; ".join(problems))
    events = []
    for b in boards:
        for e in b["events"]:
            if e["cena"] in short_start:
                offset = max(0.0, e["videoSec"] - long_start[e["cena"]] - trim[e["cena"]])
                events.append({**e, "quadro": b["id"], "videoSec": round(short_start[e["cena"]] + offset, 3)})
    events.sort(key=lambda e: e["videoSec"])
    layout = json.loads((HERE / "arranjo-vertical.json").read_text(encoding="utf-8"))
    board, missing = montar.board_of(SimpleNamespace(board_id="quadro-alto", clock=lambda v: round(v, 2)), events, layout)
    board["surface"] = "tall"
    for line in missing:
        print("  falta:", line)
    f = lambda sec: round(sec * FPS) / FPS  # noqa: E731
    cuts = [0.0, f(body_start), f(fecho_start), f(cursor)]
    def cast(scene_id: str, begin: float, end: float, line: dict, direction: dict, x: float, size: float) -> dict:
        actor = {"id": "capivara", "character": "capivara", "x": x, "size": size,
                 "speech": [{"atSec": 0.0, "durationSec": round(line["segundos"], 3), "text": line["texto"]}], **direction}
        return {"id": scene_id, **STAGE, "durationSec": round(end - begin, 4),
                "props": [dict(WALL), {**BOARD, "overlay": {"type": "board", "id": board["id"], "startAtSec": round(begin, 4), "pen": False}}],
                "actors": [actor]}
    body = {"id": "corpo", **STAGE, "durationSec": round(cuts[2] - cuts[1], 4), "framings": [{"atSec": 0, "on": "quadro", "fit": "surface"}],
            "props": [dict(WALL), {**BOARD, "overlay": {"type": "board", "id": board["id"], "startAtSec": round(cuts[1], 4)}}], "actors": []}
    content = {"version": 2, "format": "vertical", "fps": FPS, "style": "pencil-sketch", "assets": {}, "boards": [board],
               "scenes": [cast("abertura", cuts[0], cuts[1], falas["abertura"], spec["abertura"], 0.5, 0.72), body,
                          cast("fecho", cuts[2], cuts[3], falas["fecho"], spec["fecho"], spec.get("fecho_x", 0.27), 0.5)]}
    (out / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    plan = {"short": name, "cenas": spec["cenas"], "corta": trim, "inicioDasCenas": short_start, "cortes": cuts,
            "corpo": [body_start, body_end], "duraSec": cursor, "itens": len(board["items"]), "faltam": missing}
    (out / "planos.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{name}: {cursor:.1f} s (pergunta {body_start:.1f} s, corpo {body_end - body_start:.1f} s, fecho {cursor - fecho_start:.1f} s), "
          f"{len(board['items'])} itens, {len(missing)} de fora -> {out / 'content.json'}")
    return 0


def sfx_track(board: dict, seconds: float, voice_lufs: float) -> np.ndarray:
    """Os efeitos do quadro (os mesmos do longo), com a relação voz/efeito do kit e o desconto sob a fala."""
    kit = load_kit(ROOT / "data")
    raw, kept, until = sorted(sfx_quadro.events_of(board, 0.0)), [], -1.0
    for moment, sound, _note, writing in raw:
        if writing:
            if moment < until - sfx_quadro.WRITING_GAP:
                continue
            until = moment + kit.sounds[sound].body_end
        kept.append((moment, sound))
    track = np.zeros(int((seconds + 1) * sfx_quadro.RATE))
    for moment, name in kept:
        sound = kit.sounds[name]
        start = moment - sound.sync_at
        trim = max(0.0, -start)
        gain = voice_lufs + 16.0 + sound.under_voiceover_db
        data = sfx_quadro.read_mono(kit.path(sound))[int(trim * sfx_quadro.RATE):] * 10 ** (gain / 20)
        begin = int(max(0.0, start) * sfx_quadro.RATE)
        track[begin:begin + len(data)] += data[: len(track) - begin]
    return track


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,Inter Display Black,78,&H00FFFFFF,&H00FFFFFF,&H003E3418,&H96000000,0,0,0,0,100,100,0,0,1,8,2,2,60,60,150,1
Style: Topo,Inter Display Black,76,&H003AB2E8,&H003AB2E8,&H003E3418,&H96000000,0,0,0,0,100,100,0,0,1,8,2,8,60,60,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def legenda(name: str) -> Path:
    """A legenda queimada do Short (faixa de baixo, que o quadro alto deixa livre): a pergunta, as frases do roteiro no
    tempo da primeira palavra de cada uma na voz (o divisor de frases do pipeline) e o fecho. Texto do roteiro."""
    from app.media.captions import phrases
    out, spec = HERE / "lotes" / name, SHORTS[name]
    plan = json.loads((out / "planos.json").read_text(encoding="utf-8"))
    falas = json.loads((ROOT / "data" / "episodes" / name / "falas.json").read_text(encoding="utf-8"))
    scenes = {s["id"]: s for s in json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]}
    cuts, starts, trims = plan["cortes"], plan["inicioDasCenas"], plan["corta"]
    cues = [(cuts[0], cuts[1], falas["abertura"]["texto"])]
    order = spec["cenas"]
    for n, sid in enumerate(order):
        words, skip = lt.heard(sid)["words"], spec["corta"].get(sid, 0)
        text = " ".join(lt.clean(scenes[sid]["narration"]).split()[skip:])
        scene_end = starts[order[n + 1]] if n + 1 < len(order) else plan["corpo"][1]
        found, index, begins = phrases(text, max_chars=40), skip, []
        for phrase in found:
            begins.append(max(starts[sid], starts[sid] + words[index][1] - trims[sid]))
            index += len(phrase.text.split())
        for k, phrase in enumerate(found):
            cues.append((begins[k], begins[k + 1] if k + 1 < len(found) else scene_end, phrase.text))
    cues.append((cuts[2], cuts[3], falas["fecho"]["texto"]))
    stamp = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02}:{s % 60:05.2f}"  # noqa: E731
    lines = [f"Dialogue: 0,{stamp(a)},{stamp(b)},Base,,0,0,0,,{text}" for a, b, text in cues if b > a]
    lines.insert(0, f"Dialogue: 1,{stamp(0)},{stamp(cuts[3])},Topo,,0,0,0,,{spec['chamada']}")
    path = out / "legenda.ass"
    path.write_text(ASS_HEAD + "\n".join(lines) + "\n", encoding="utf-8")
    return path


def misturar(name: str, video: Path) -> int:
    out, spec = HERE / "lotes" / name, SHORTS[name]
    content = json.loads((out / "content.json").read_text(encoding="utf-8"))
    plan = json.loads((out / "planos.json").read_text(encoding="utf-8"))
    voice_lufs = sfx_quadro.lufs(out / "voz.wav")
    track = sfx_track(content["boards"][0], plan["duraSec"], voice_lufs)
    with wave.open(str(out / "sfx.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sfx_quadro.RATE)
        w.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
    mixed = out / "voz-sfx.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / "voz.wav"), "-i", str(out / "sfx.wav"), "-filter_complex",
                    "[0:a]aformat=sample_rates=48000:channel_layouts=mono[v];[1:a]aformat=sample_rates=48000:channel_layouts=mono[e];"
                    "[v][e]amix=inputs=2:normalize=0,apad[a]", "-map", "[a]", "-t", f"{plan['duraSec']:.3f}", str(mixed)], check=True)
    track_id, offset = spec["trilha"]
    total = round(plan["duraSec"] * 1000)
    music = [EpisodeMusic(asset_id=track_id, media=f"assets/{track_id}.mp3", role="bed", start_ms=0, end_ms=total,
                          track_offset_ms=offset, gain_db=-24.0, fade_in_ms=600, fade_out_ms=1500)]
    inputs, graph = music_mix(music, EPISODE, 48000, LoudnessConstants.TARGET_LUFS - voice_lufs, voice_input=1)
    graph = graph.replace("alimiter=limit=0.89:level=false[a]", "alimiter=limit=0.84:level=false[a]")
    plain = out / f"{name}-sem-legenda.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video), "-i", str(mixed), *inputs, "-filter_complex", graph,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest", str(plain)], check=True)
    target = ROOT / "data" / "episodes" / name / f"{name}.mp4"
    subtitles = legenda(name)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(plain), "-vf",
                    f"ass={subtitles}:fontsdir=/usr/share/fonts/opentype/inter", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", str(target)], check=True)
    print(f"{name}: vídeo com voz, efeitos, trilha e legenda -> {target}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "montar":
        sys.exit(montar_short(sys.argv[2]))
    if len(sys.argv) >= 4 and sys.argv[1] == "misturar":
        sys.exit(misturar(sys.argv[2], Path(sys.argv[3])))
    raise SystemExit(__doc__)
