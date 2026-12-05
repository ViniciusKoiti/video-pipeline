"""Arquivos e limites do ritmo do Short (ADR 069; regra de forma do dono de 2026-12-03); sem I/O."""

from __future__ import annotations

from typing import Final


class ShortPaceRulesConstants:
    PLAN_FILE: Final = "pausas.json"
    WORDS_FILE: Final = "palavras-{stem}.json"  # dentro de voice/
    AUDIO_FILE: Final = "narracao-final.wav"
    TIMES_FILE: Final = "tempos-final.json"
    MIN_WORDS_PER_S: Final = 2.6
    MAX_WORDS_PER_S: Final = 3.3
    MAX_TAIL_MS: Final = 500
