"""Um plano de mídia do roteiro medido pela voz, como o clipe do kit o cobre (ADR 070)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ClipPlane(BaseModel):
    """`id` é `<cena>-p<índice do plano>`; `start` é o segundo do vídeo em que o plano entra e `seconds` o
    tempo em que a mídia fica na tela (até a próxima mídia da cena, como o render conta)."""

    model_config = ConfigDict(frozen=True)

    id: str
    scene: str
    start: float
    seconds: float
    anchor: str
    query: str | None = None
