from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AssStyle:
    """Um estilo da legenda queimada. `margin_v` conta do alto; com `from_bottom`, conta da base e o bloco
    cresce para cima (o que mantém a legenda acima da área do nome do canal com qualquer número de linhas)."""

    name: str
    font: str
    size: int
    outline: int
    margin_left: int
    margin_right: int
    margin_v: int
    from_bottom: bool = False
