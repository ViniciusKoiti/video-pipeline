from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AssLine:
    """Um bloco na tela: quando entra e sai (segundos), o estilo e o texto já com as cores."""

    start_s: float
    end_s: float
    style: str
    text: str
