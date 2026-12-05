from __future__ import annotations

from typing import Annotated, Self

from pydantic import Field, model_validator

from app.pipeline.models._schemas_types import _unique
from app.pipeline.models.model import Model
from app.pipeline.models.pause_fix import PauseFix
from app.pipeline.models.word_start_fix import WordStartFix

Millis = Annotated[int, Field(ge=0, le=5000)]
LineNumber = Annotated[int, Field(ge=1)]


class ShortPace(Model):
    """`pausas.json` do Short: o ritmo que muda de um vídeo para outro (ADR 069)."""

    velocidade: float = Field(default=1.0, ge=0.8, le=1.5)
    pausa_ms: Millis = 170  # o que fica de um silêncio sem valor próprio
    abertura_ms: Millis = 0  # silêncio antes da primeira fala
    depois_ms: dict[LineNumber, Millis] = Field(default_factory=dict)  # sem a fala aqui, vale `pausa_ms`
    pausas: list[PauseFix] = Field(default_factory=list)
    comecos: list[WordStartFix] = Field(default_factory=list)

    @model_validator(mode="after")
    def _one_value_each(self) -> Self:
        _unique([f"fala {p.fala}, ordem {p.ordem}" for p in self.pausas], "pausas")
        _unique([f"fala {c.fala}, {c.palavra!r}" for c in self.comecos], "começos de palavra")
        return self
