"""`vp kit montar <id> [--sem-inspect] [--kit PASTA]`: o clipe do kit a partir da direção de arte do
episódio (ADR 070).

Mede os planos pela voz (`kit/planos.json`), carrega `kit/direcao.py` e chama `montar(clip)`: a direção
devolve os quadros e as cenas, e o comando grava `kit/content-clipe.json` e `kit/clipe-tempos.json`. Depois
passa o clipe no `inspect` do kit (sem render) e grava `kit/inspect.json`; clipe recusado sai com 1.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from app.commands.kit_files import kit_folder, read_json, scene_voices, voice_durations, write_json
from app.media.kit_inspect import inspect_content
from app.media.silence_spans import silence_spans_s
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.constants.kit_studio_constants import KitStudioConstants as Studio
from app.pipeline.ports import Context
from app.pipeline.schemas import ScenesManifest
from app.pipeline.visuals.kit_clip.clock import ClipClock
from app.pipeline.visuals.kit_clip.direction import ClipDirection, assemble
from app.pipeline.visuals.kit_clip.loader import load_direction
from app.pipeline.visuals.kit_clip.mouth import Span, silence_spans, word_spans
from app.pipeline.visuals.kit_clip.planes import clip_planes
from app.pipeline.visuals.kit_clip.words import words_path


class Mouth:
    """Os trechos de fala de cada cena: pelas palavras ouvidas (`vp kit palavras`) ou, sem elas, pelos
    silêncios do WAV. Guarda quais cenas ficaram sem palavras."""

    def __init__(self, scenes: ScenesManifest, paths: dict[str, Path], clock: ClipClock, kit: Path) -> None:
        self._narration = {scene.id: scene.narration for scene in scenes.scenes}
        self._paths, self._clock, self._kit = paths, clock, kit
        self._spans: dict[str, list[Span]] = {}
        self.without_words: list[str] = []

    def spans(self, scene_id: str) -> Sequence[Span]:
        if scene_id not in self._spans:
            self._spans[scene_id] = self._listen(scene_id)
        return self._spans[scene_id]

    def _listen(self, scene_id: str) -> list[Span]:
        wav, offset = self._paths[scene_id], self._clock.starts[scene_id]
        heard = words_path(self._kit, wav)
        if heard.is_file():
            return word_spans(self._narration[scene_id], read_json(heard)["words"], offset)
        self.without_words.append(scene_id)
        seconds = self._clock.seconds[scene_id]
        found = silence_spans_s(wav, Studio.SILENCE_NOISE_DB, Studio.SILENCE_MIN_S)
        return silence_spans([(a, seconds if b is None else b) for a, b in found], seconds, offset)


def _report(report: dict[str, Any]) -> int:
    diagnostics = [d for d in report.get("diagnostics", []) if isinstance(d, dict)]
    verdict = "ok" if report["success"] else "RECUSADO"
    print(f"inspect: {verdict} | {len(diagnostics)} diagnósticos")
    counts = Counter((str(d.get("code")), str(d.get("severity", "error"))) for d in diagnostics)
    for (code, severity), count in sorted(counts.items()):
        print(f"  {count:3d} × {code} ({severity})")
    for d in diagnostics:
        where = f"{d.get('path', '')} {d.get('sceneId', '')}".strip()
        print(f"  {d.get('code')} {d.get('severity', 'error')} {where} | {str(d.get('message', ''))[:330]}")
    return 0 if report["success"] else 1


def run(args: argparse.Namespace, context: Context) -> int:
    scenes, paths = scene_voices(context, args.episode_id)
    durations = voice_durations(paths)
    planes = clip_planes(scenes.scenes, durations)
    clock = ClipClock(scenes.scenes, {scene_id: ms / 1000 for scene_id, ms in durations.items()}, planes)
    kit = kit_folder(context, args.episode_id)
    mouth = Mouth(scenes, paths, clock, kit)
    content, times = assemble(load_direction(kit)(ClipDirection(clock, mouth.spans)), planes)
    write_json(kit / Constants.PLANES_FILE, [plane.model_dump() for plane in planes])
    write_json(kit / Constants.CONTENT_FILE, content)
    write_json(kit / Constants.TIMES_FILE, times)
    cast = content["scenes"]
    total = sum(scene["durationSec"] for scene in cast)
    print(f"{len(planes)} planos de mídia, {len(cast)} cenas, {total:.1f} s (voz: {clock.total:.1f} s)")
    on_screen = sum(1 for scene in cast if scene.get("actors"))
    spoken = sum(len(actor.get("speech", [])) for scene in cast for actor in scene.get("actors", []))
    boards = ", ".join(
        f"{board.get('id')} ({len(board.get('items', []))} itens)" for board in content["boards"]
    )
    print(f"personagem em quadro em {on_screen} cenas, {spoken} trechos de fala; quadros: {boards}")
    if mouth.without_words:
        print(f"sem palavras do reconhecedor (boca pelos silêncios): {sorted(set(mouth.without_words))}")
    if args.sem_inspect:
        return 0
    report = inspect_content(kit, Constants.CONTENT_FILE, args.kit)
    write_json(kit / Studio.INSPECT_FILE, report)
    return _report(report)
