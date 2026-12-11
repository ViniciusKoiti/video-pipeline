"""O que a direção de arte do episódio recebe e o que ela devolve (ADR 070). Sem I/O.

`kit/direcao.py` tem uma função `montar(clip)`, que devolve `{"boards": [...], "scenes": [...]}` (e, se
quiser, `format`, `style` e `assets`). As cenas vêm na ordem do vídeo, uma por plano de mídia do roteiro.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any

from app.pipeline.constants.kit_studio_constants import KitStudioConstants as Studio
from app.pipeline.models.clip_plane import ClipPlane
from app.pipeline.visuals.kit_clip.cast import CastStudio
from app.pipeline.visuals.kit_clip.clock import ClipClock
from app.pipeline.visuals.kit_clip.error import KitClipError
from app.pipeline.visuals.kit_clip.mouth import Span, speech_for


class ClipDirection:
    """`at(cena, frase[, ajuste])` e `plane(plano[, ajuste])` dão segundos do vídeo; `cena(...)` monta a
    cena `cast` de um plano no estúdio do quadro (`CastStudio.scene`)."""

    def __init__(self, clock: ClipClock, spans: Callable[[str], Sequence[Span]]) -> None:
        self.clock = clock
        self.planes = clock.planes
        self.total = clock.total
        self.at = clock.at
        self.plane = clock.plane
        self.when = clock.when
        self.cena = CastStudio(clock, lambda plane: speech_for(plane, spans(plane.scene))).scene


def _list(made: Mapping[str, Any], key: str) -> list[Any]:
    value = made.get(key)
    if not isinstance(value, list):
        raise KitClipError(f"`{Studio.ENTRY}` deve devolver um dicionário com a lista `{key}`")
    return value


def assemble(made: Any, planes: Sequence[ClipPlane]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """O JSON do clipe e os tempos de cada cena, do que a direção devolveu; recusa se as cenas não cobrem
    os planos na ordem do vídeo."""
    if not isinstance(made, Mapping):
        raise KitClipError(f"`{Studio.ENTRY}` deve devolver um dicionário com `boards` e `scenes`")
    boards, scenes = _list(made, "boards"), _list(made, "scenes")
    ids = [str(scene.get("id", "")).upper().replace("-P", "-p") for scene in scenes]
    expected = [plane.id for plane in planes]
    if ids != expected:
        missing = [plane_id for plane_id in expected if plane_id not in ids]
        extra = [scene_id for scene_id in ids if scene_id not in expected]
        raise KitClipError(
            f"as cenas não cobrem os planos na ordem do vídeo; faltam {missing}, sobram {extra}"
            if missing or extra
            else "as cenas não estão na ordem do vídeo"
        )
    content = {
        "version": Studio.VERSION,
        "format": made.get("format", Studio.FORMAT),
        "fps": Studio.FPS,
        "style": made.get("style", Studio.STYLE),
        "assets": made.get("assets", {}),
        "boards": boards,
        "scenes": scenes,
    }
    times = [
        {"id": scene["id"], "plano": plane.id, "start": plane.start, "durationSec": scene["durationSec"]}
        for scene, plane in zip(scenes, planes, strict=True)
    ]
    return content, times
