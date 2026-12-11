"""O que os verbos do `vp kit` têm em comum: a pasta `kit/` do episódio e os JSON dela (ADR 070)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.media.probe import duration_ms
from app.pipeline.atomic_files import write_atomic
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.ports import Context
from app.pipeline.schemas import ScenesManifest
from app.pipeline.visuals.kit_clip.error import KitClipError
from app.pipeline.voice.timeline import voiced_paths


def kit_folder(context: Context, episode_id: str) -> Path:
    return context.store.path(episode_id, Constants.FOLDER)


def read_json(path: Path) -> Any:
    if not path.is_file():
        raise KitClipError(f"falta {path.name} em {path.parent}")
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    write_atomic(path, (json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode())


def scene_voices(context: Context, episode_id: str) -> tuple[ScenesManifest, dict[str, Path]]:
    """O roteiro e o WAV que vai ao vídeo de cada cena (o registrado pelo `vp voice`, não o mais recente)."""
    scenes = context.store.read(episode_id, "scenes.json", ScenesManifest)
    paths = voiced_paths(context.store, episode_id, [scene.id for scene in scenes.scenes])
    if paths is None:
        raise KitClipError("falta a voz de alguma cena: rode o `vp voice` antes")
    return scenes, paths


def voice_durations(paths: dict[str, Path]) -> dict[str, int]:
    return {scene_id: duration_ms(path) for scene_id, path in paths.items()}
