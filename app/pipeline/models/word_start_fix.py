from __future__ import annotations

from pydantic import Field

from app.pipeline.models._schemas_types import NonEmpty
from app.pipeline.models.model import Model


class WordStartFix(Model):
    fala: int = Field(ge=1)
    palavra: NonEmpty  # como está na narração
    ms: int = Field(ge=0)  # começo real dela na fala aparada, antes das pausas e da velocidade
