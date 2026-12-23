"""A cena `cast` de um plano no estúdio do quadro: parede, quadro branco e o personagem ao lado (ADR 070).

A pose do personagem passa de um plano médio para o seguinte: o corte entre os dois não a muda. Sem I/O.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from app.pipeline.constants.kit_studio_constants import KitStudioConstants as Studio
from app.pipeline.models.clip_plane import ClipPlane
from app.pipeline.visuals.kit_clip.clock import ClipClock, Moment
from app.pipeline.visuals.kit_clip.error import KitClipError

Cue = dict[str, Any]


class CastStudio:
    def __init__(self, clock: ClipClock, speech: Callable[[ClipPlane], list[Cue]]) -> None:
        self._clock, self._speech = clock, speech
        self._pose: dict[str, Any] = dict(Studio.POSE)
        self._visible = False

    def scene(
        self,
        plane_id: str,
        board: str,
        shot: str = "M",
        gestures: Sequence[Any] = (),
        expressions: Sequence[Any] = (),
        looks: Sequence[Any] = (),
        writer: bool = False,
        eraser: bool = False,
        cut: tuple[Moment, str] | None = None,
        facing: str | None = None,
    ) -> dict[str, Any]:
        """Uma cena para o plano. `shot`: "M", "C" ou "S". As deixas são (quando, valor) e, nos gestos,
        (quando, gesto, item do quadro para apontar); "quando" é um número de segundos do plano ou
        (cena, frase[, ajuste]). `cut`: (quando, enquadramento) troca com corte seco dentro do plano."""
        if shot not in Studio.FRAMINGS or (cut and cut[1] not in Studio.FRAMINGS):
            raise KitClipError(f"{plane_id}: enquadramento desconhecido (use {', '.join(Studio.FRAMINGS)})")
        plane = self._clock.plane_of(plane_id)
        overlay: dict[str, Any] = {"type": "board", "id": board, "startAtSec": plane.start}
        scene = self._stage(plane, overlay)
        visible = shot != "C" or cut is not None
        if visible:
            carry = self._visible and shot == "M" and not writer and not eraser
            scene["actors"] = [self._actor(plane, shot, facing, carry, (gestures, expressions, looks))]
            if writer:
                overlay["writer"] = Studio.CHARACTER
                self._pose.update(gesture="rest", look="front")
            if eraser:
                overlay["eraser"] = Studio.CHARACTER
        if shot == "S":  # sem o quadro: só a parede
            scene["props"] = scene["props"][:1]
        self._visible = visible and (cut is None or cut[1] != "C")
        if shot != "M" or cut:
            scene["framings"] = [{"atSec": 0, **Studio.FRAMINGS[shot]}]
        if cut:
            moment = self._clock.when(plane, cut[0])
            scene["framings"].append({"atSec": moment, "travelSec": 0, **Studio.FRAMINGS[cut[1]]})
        return scene

    def _stage(self, plane: ClipPlane, overlay: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": plane.id.lower(), "type": "cast", "durationSec": plane.seconds, "floorY": Studio.FLOOR_Y,
            "camera": {"horizon": Studio.HORIZON}, "floor": dict(Studio.FLOOR), "light": dict(Studio.LIGHT),
            "props": [dict(Studio.WALL), {**Studio.BOARD, "overlay": overlay}],
            "actors": [],
        }  # fmt: skip

    def _cues(self, plane: ClipPlane, carry: bool, given: tuple[Sequence[Any], ...]) -> dict[str, list[Cue]]:
        gestures, expressions, looks = given
        cues: dict[str, list[Cue]] = {name: [] for name, _ in Studio.CUE_FIELDS}
        if carry:  # o corte entre dois planos médios não muda a pose
            for name, field in Studio.CUE_FIELDS:
                cues[name].append({"atSec": 0, field: self._pose[field]})
        for moment, gesture, *aim in gestures:
            cue: Cue = {"atSec": self._clock.when(plane, moment), "gesture": gesture}
            if aim:
                cue["aim"] = {"on": Studio.BOARD_PROP, "item": aim[0]}
            cues["gestures"].append(cue)
        cues["expressions"] += [
            {"atSec": self._clock.when(plane, m), "expression": value} for m, value in expressions
        ]
        cues["looks"] += [{"atSec": self._clock.when(plane, m), "look": value} for m, value in looks]
        return cues

    def _actor(
        self, plane: ClipPlane, shot: str, facing: str | None, carry: bool, given: tuple[Sequence[Any], ...]
    ) -> dict[str, Any]:
        x = Studio.SOLO_X if shot == "S" else Studio.ACTOR_X
        actor: dict[str, Any] = {
            "id": Studio.CHARACTER,
            "character": Studio.CHARACTER,
            "x": x,
            "size": Studio.ACTOR_SIZE,
        }
        if facing:
            actor["facing"] = facing
        cues = self._cues(plane, carry, given)
        for name, field in Studio.CUE_FIELDS:
            seen: dict[float, Cue] = {}
            for cue in cues[name]:
                seen[cue["atSec"]] = cue  # a deixa do plano vence a herdada no mesmo instante
            if seen:
                actor[name] = [seen[key] for key in sorted(seen)]
                self._pose[field] = actor[name][-1][field]
        actor["speech"] = self._speech(plane)
        return actor
