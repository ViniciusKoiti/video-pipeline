"""O teto de pico que um vídeo pode declarar (ADR 067); dados fixos sem I/O."""

from __future__ import annotations

from typing import Final


class AudioPlanConstants:
    FILE: Final = "audio.json"
    MIN_CEILING_DB: Final = -6.0
    MAX_CEILING_DB: Final = -1.0  # o teto de sempre; o vídeo só pode pedir mais folga
