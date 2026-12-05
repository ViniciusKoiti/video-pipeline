"""Constantes do contrato e das entradas do Short cortado de um longo (ADR 066); dados fixos sem I/O."""

from __future__ import annotations

from typing import Final


class ShortCutInputConstants:
    FILE: Final = "corte.json"
    CONTENT_FILE: Final = "content.voz.json"
    CHARACTER_FILE: Final = "personagem.mp4"
    OPENING_SCENE: Final = "abertura"
    CLOSING_SCENE: Final = "fecho"
    SCENES_PATTERN: Final = r"^S\d{2,}([–-]S\d{2,})?$"
    OUTPUT_PATTERN: Final = r"^[a-z0-9][a-z0-9-]*\.mp4$"  # o nome entra no filtro de legenda do ffmpeg
    SATISFYING_PATTERN: Final = r"^assets/[a-z0-9][a-z0-9_.-]*\.mp4$"
    COLOR_PATTERN: Final = r"^#[0-9a-fA-F]{6}$"
    MAX_BOTTOM_CROP: Final = 0.3
    EDGE_S: Final = 0.05  # bloco que só encosta na borda do trecho fica fora
    MIN_CAPTION_S: Final = 0.5  # menos que isso não dá para ler: junta com o vizinho
    QUESTION_GAP_S: Final = 0.1
    TOLERANCE_S: Final = 0.1  # folga de quadro ao conferir durações
