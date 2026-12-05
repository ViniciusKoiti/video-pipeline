"""Acabamento da voz do Short: pontas, ganho de fala curta e pausas (ADR 069); dados fixos sem I/O."""

from __future__ import annotations

from typing import Final


class ShortPaceConstants:
    TRIMMED_DIRECTORY: Final = "aparadas"
    GAIN_DIRECTORY: Final = "gain"
    EDGE_THRESHOLD: Final = 330  # amostra de 16 bits, cerca de -40 dBFS
    EDGE_BEFORE_MS: Final = 40
    EDGE_AFTER_MS: Final = 80
    GAIN_LIMIT: Final = 0.84  # cerca de -1,5 dB
    UNMEASURABLE_LUFS: Final = -69.0  # o ebur128 devolve -70 quando não há o que medir
    SILENCE_FILTER: Final = "silencedetect=noise=-38dB:d=0.18"
    WORD_IN_SILENCE_MS: Final = 60  # palavra marcada tão dentro de um silêncio começa no fim dele
