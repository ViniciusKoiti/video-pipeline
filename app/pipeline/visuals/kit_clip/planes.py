"""Os planos de mídia do roteiro, medidos pela voz real (ADR 070).

O clipe do kit tem uma cena por plano de mídia do `scenes.json`, na ordem do vídeo. O começo de cada plano
vem da âncora na fala (`shot_bounds`, a mesma conta do render) e o tempo na tela vai até a próxima mídia da
cena: painel de número, palavra ou gráfico não tira a mídia de baixo (ADR 011). Sem I/O: quem mede os WAVs
é o comando.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.models.clip_plane import ClipPlane
from app.pipeline.schemas import Scene, effective_shots
from app.pipeline.shots import shot_bounds
from app.pipeline.visuals.kit_clip.error import KitClipError


def scene_starts(scenes: Sequence[Scene], durations_ms: Mapping[str, int]) -> dict[str, int]:
    """Milissegundo do vídeo em que cada cena começa, pela duração da voz de cada uma."""
    starts: dict[str, int] = {}
    cursor = 0
    for scene in scenes:
        if scene.id not in durations_ms:
            raise KitClipError(f"{scene.id}: sem a duração da voz")
        starts[scene.id] = cursor
        cursor += durations_ms[scene.id]
    return starts


def clip_planes(scenes: Sequence[Scene], durations_ms: Mapping[str, int]) -> list[ClipPlane]:
    """Todos os planos de foto e B-roll, na ordem do vídeo, com início e tempo na tela."""
    starts = scene_starts(scenes, durations_ms)
    planes: list[ClipPlane] = []
    for scene in scenes:
        total = durations_ms[scene.id]
        shots = effective_shots(scene)
        bounds = shot_bounds(scene.narration, shots, total)
        media = [i for i, shot in enumerate(shots) if shot.kind in Constants.MEDIA_KINDS]
        for k, i in enumerate(media):
            begin = bounds[i][0]
            end = bounds[media[k + 1]][0] if k + 1 < len(media) else total
            planes.append(
                ClipPlane(
                    id=f"{scene.id}-p{i}",
                    scene=scene.id,
                    start=round((starts[scene.id] + begin) / 1000, 3),
                    seconds=round((end - begin) / 1000, 3),
                    anchor=shots[i].anchor,
                    query=getattr(shots[i], "search_query", None),
                )
            )
    return planes
