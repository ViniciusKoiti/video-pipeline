from __future__ import annotations

from pydantic import Field

from app.pipeline.models.model import Model


class PauseFix(Model):
    fala: int = Field(ge=1)  # posição da fala na narração, a contar de 1
    ordem: int = Field(ge=0)  # qual silêncio da fala, a contar de 0
    ms: int = Field(ge=0, le=5000)  # quanto o silêncio fica, antes de acelerar
