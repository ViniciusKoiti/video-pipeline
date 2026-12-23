"""O JSON do clipe (`content-clipe.json`): a amostra para o `review` do kit e as durações do render (ADR 070).

Sem I/O. As cenas do clipe estão na ordem do vídeo, uma por plano que o clipe cobre.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.visuals.kit_clip.error import KitClipError

Content = dict[str, Any]


def _scenes(content: Content) -> list[dict[str, Any]]:
    scenes = content.get("scenes")
    if not isinstance(scenes, list) or not all(isinstance(scene, dict) for scene in scenes):
        raise KitClipError("o JSON do clipe não tem a lista `scenes`")
    return scenes


def scene_ids(content: Content) -> list[str]:
    return [str(scene.get("id")) for scene in _scenes(content)]


def sample(content: Content, wanted: Sequence[str]) -> Content:
    """O mesmo clipe só com as cenas pedidas, na ordem do vídeo; sem pedido, o clipe inteiro."""
    if not wanted:
        return dict(content)
    ids = [scene_id.lower() for scene_id in wanted]
    missing = sorted(set(ids) - set(scene_ids(content)))
    if missing:
        raise KitClipError(f"cenas que não existem no clipe: {', '.join(missing)}")
    return {**content, "scenes": [scene for scene in _scenes(content) if scene.get("id") in ids]}


def snap_durations(content: Content, frames: Sequence[int], fps: int) -> tuple[Content, float]:
    """O clipe com o `durationSec` de cada cena igual aos quadros que o render conta para o plano dela, e
    o maior ajuste em segundos. Os tempos dentro de cada cena não mudam: a diferença é de arredondamento."""
    scenes = _scenes(content)
    if len(frames) != len(scenes):
        raise KitClipError(f"{len(frames)} planos do clipe no episódio, {len(scenes)} cenas no JSON do clipe")
    if content.get("fps") != fps:
        raise KitClipError(f"fps do render ({fps}) diferente do JSON do clipe ({content.get('fps')})")
    largest = 0.0
    snapped = []
    for scene, count in zip(scenes, frames, strict=True):
        seconds = round(count / fps, 6)
        largest = max(largest, abs(float(scene.get("durationSec", 0.0)) - count / fps))
        snapped.append({**scene, "durationSec": seconds})
    return {**content, "scenes": snapped}, largest


def asset_frames(props: Sequence[dict[str, Any]], asset_prefix: str) -> list[int]:
    """Quadros na tela de cada plano `broll` cujo `asset_id` começa por `asset_prefix`, na ordem do vídeo,
    lidos das props das cenas do render: a mídia fica até a próxima mídia da cena (ADR 011), a mesma conta
    de `_media_frames` do motor (um teste prende as duas)."""
    frames: list[int] = []
    for scene in props:
        shots = scene["shots"]
        for index, shot in enumerate(shots):
            spec = shot["spec"]
            if spec["kind"] != "broll" or not str(spec.get("asset_id", "")).startswith(asset_prefix):
                continue
            later = (s["from"] for s in shots[index + 1 :] if s["spec"]["kind"] in Constants.MEDIA_KINDS)
            frames.append(int(next(later, scene["frames"])) - int(shot["from"]))
    return frames
