from __future__ import annotations

from app.errors import PipelineError


class ShortCutInputError(PipelineError, ValueError):
    """O corte não fecha: cena que não existe, gate que não vale, ativo sem licença, saída já escrita."""
