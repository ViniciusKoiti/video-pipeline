from __future__ import annotations

from app.errors import PipelineError


class KitClipError(PipelineError, ValueError):
    """O clipe do kit não fecha com o episódio: falta arquivo, cena, voz ou quadro."""
