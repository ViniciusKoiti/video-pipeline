from __future__ import annotations

from typing import Literal, Self

from pydantic import Field, model_validator

from app.pipeline.constants.short_cut_constants import ShortCutInputConstants as Constants
from app.pipeline.models._schemas_types import EpisodeId, NonEmpty
from app.pipeline.models.model import Model


class ShortCut(Model):
    """`corte.json`: o Short cortado de um longo (ADR 066). Os tempos vêm das cenas do longo; os textos de
    tela usam a sintaxe do ASS (`\\N` quebra a linha) e `{A}…{B}` marcam o destaque."""

    longo: EpisodeId
    cenas: str = Field(pattern=Constants.SCENES_PATTERN)  # "S19–S23" ou uma cena só
    pergunta_tela: NonEmpty
    fecho_tela: NonEmpty
    saida: str = Field(pattern=Constants.OUTPUT_PATTERN)
    cor_destaque: str = Field(default="#d9a441", pattern=Constants.COLOR_PATTERN)
    fonte: Literal["final", "previa"] = "final"
    motivo_da_previa: NonEmpty | None = None
    enquadramento: Literal["ampliado", "inteiro"] = "ampliado"
    corte_de_baixo: float = Field(default=0.0, ge=0.0, le=Constants.MAX_BOTTOM_CROP)
    satisfatorio: str | None = Field(default=None, pattern=Constants.SATISFYING_PATTERN)

    @property
    def first_and_last(self) -> tuple[str, str]:
        ids = self.cenas.replace("–", "-").split("-")
        return ids[0], ids[-1]

    @model_validator(mode="after")
    def _preview_needs_a_reason(self) -> Self:
        if (self.fonte == "previa") != (self.motivo_da_previa is not None):
            raise ValueError("fonte 'previa' pede motivo_da_previa, e só ela")
        return self

    @model_validator(mode="after")
    def _framing_belongs_to_the_full_screen(self) -> Self:
        if self.satisfatorio and (self.enquadramento != "ampliado" or self.corte_de_baixo):
            raise ValueError("enquadramento e corte_de_baixo não valem na tela dividida (com satisfatorio)")
        return self
