"""O estúdio do clipe do kit (parede, quadro branco e o personagem ao lado) e a boca (ADR 070); sem I/O.

As medidas são as do exemplo `cast-quadro.json` do kit, usadas no Trabuco e no episódio seguinte.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Final


class KitStudioConstants:
    DIRECTION_FILE: Final = "direcao.py"  # em kit/: a direção de arte do episódio
    ENTRY: Final = "montar"
    INSPECT_FILE: Final = "inspect.json"
    VERSION: Final = 2
    FPS: Final = 30
    FORMAT: Final = "landscape-hd"
    STYLE: Final = "pencil-sketch"
    CHARACTER: Final = "capivara"
    BOARD_PROP: Final = "quadro"
    ACTOR_X: Final = 0.1563
    ACTOR_SIZE: Final = 0.6204
    SOLO_X: Final = 0.5
    FLOOR_Y: Final = 0.9259
    HORIZON: Final = 0.4602
    FLOOR: Final = MappingProxyType({"fill": "#c9a37a", "guides": 0})
    LIGHT: Final = MappingProxyType({"shadow": 0.2, "direction": -0.3})
    WALL: Final = MappingProxyType(
        {"id": "parede", "kind": "studio-wall", "x": 0.5, "z": 1.15, "height": 1.0185}
    )
    BOARD: Final = MappingProxyType(
        {"id": "quadro", "kind": "white-board", "x": 0.6425, "z": 1.14, "height": 0.9373}
    )
    # M: plano médio (ela e o quadro). C: close do quadro (ela fora). S: só ela, da cabeça à cintura, sem o
    # quadro.
    FRAMINGS: Final = MappingProxyType(
        {
            "M": MappingProxyType({"x": 0.5, "y": 0.5, "width": 1}),
            "C": MappingProxyType({"on": "quadro", "fit": "surface"}),
            "S": MappingProxyType({"on": "capivara", "part": 0.42, "width": 0.62}),
        }
    )
    POSE: Final = MappingProxyType({"gesture": "rest", "expression": "neutral", "look": "front"})
    CUE_FIELDS: Final = (("gestures", "gesture"), ("expressions", "expression"), ("looks", "look"))
    END_MARGIN_S: Final = 0.15  # uma deixa nunca cai no fim do plano
    GLUE_S: Final = 0.15  # intervalo entre palavras menor que isso não fecha a boca
    MIN_WORD_S: Final = 0.02
    MIN_SPEECH_S: Final = 0.05
    SILENCE_NOISE_DB: Final = -35
    SILENCE_MIN_S: Final = 0.12
