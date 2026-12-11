"""O relógio do clipe: o segundo do vídeo em que uma frase é dita ou um plano começa (ADR 070). Sem I/O.

Todos os tempos do quadro livre são segundos do vídeo: cada item nasce quando a fala diz a palavra, e por
isso o que foi escrito antes já está no quadro quando ele volta.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from app.media.narration import strip_pauses, timeline_length, timeline_position
from app.pipeline.constants.kit_studio_constants import KitStudioConstants as Studio
from app.pipeline.models.clip_plane import ClipPlane
from app.pipeline.schemas import Scene
from app.pipeline.visuals.kit_clip.error import KitClipError

Moment = float | tuple[str, str] | tuple[str, str, float]


class ClipClock:
    def __init__(
        self, scenes: Sequence[Scene], seconds: Mapping[str, float], planes: Sequence[ClipPlane]
    ) -> None:
        self.scenes = {scene.id: scene for scene in scenes}
        self.seconds = dict(seconds)
        self.planes = list(planes)
        self._by_id = {plane.id: plane for plane in planes}
        self.starts: dict[str, float] = {}
        cursor = 0.0
        for scene in scenes:
            self.starts[scene.id] = cursor
            cursor += self.seconds[scene.id]
        self.total = cursor

    def plane_of(self, plane_id: str) -> ClipPlane:
        if plane_id not in self._by_id:
            raise KitClipError(f"{plane_id}: não é um plano de mídia do roteiro")
        return self._by_id[plane_id]

    def at(self, scene_id: str, phrase: str, shift: float = 0.0) -> float:
        """Segundo do vídeo em que a frase começa, na proporção que o render usa para as âncoras."""
        if scene_id not in self.scenes:
            raise KitClipError(f"{scene_id}: não é uma cena do roteiro")
        narration = self.scenes[scene_id].narration
        position = strip_pauses(narration).find(phrase)
        if position < 0:
            raise KitClipError(f"{scene_id}: {phrase!r} não está na fala")
        spoken = timeline_position(narration, position) / timeline_length(narration) * self.seconds[scene_id]
        return round(self.starts[scene_id] + spoken + shift, 2)

    def plane(self, plane_id: str, shift: float = 0.0) -> float:
        """Segundo do vídeo em que o plano começa."""
        return round(self.plane_of(plane_id).start + shift, 2)

    def when(self, plane: ClipPlane, moment: Moment) -> float:
        """Segundos dentro do plano: um número, ou (cena, frase[, ajuste]) da fala."""
        if isinstance(moment, tuple):
            at = self.at(moment[0], moment[1], moment[2] if len(moment) > 2 else 0.0) - plane.start
        else:
            at = float(moment)
        return round(min(max(at, 0.0), plane.seconds - Studio.END_MARGIN_S), 2)
