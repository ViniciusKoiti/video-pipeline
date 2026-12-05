"""O `audio.json` da pasta de um vídeo (ADR 067): sem o arquivo, vale o som de sempre."""

from __future__ import annotations

from pathlib import Path

from pydantic import ValidationError

from app.errors import PipelineError
from app.pipeline.constants.audio_plan_constants import AudioPlanConstants as Constants
from app.pipeline.models.audio_plan import AudioPlan


class AudioPlanError(PipelineError, ValueError):
    """O `audio.json` está fora do contrato."""


def audio_ceiling(folder: Path) -> float | None:
    """O teto de pico declarado, em dB; `None` quando o vídeo não declara."""
    path = folder / Constants.FILE
    if not path.is_file():
        return None
    try:
        return AudioPlan.model_validate_json(path.read_text(encoding="utf-8")).ceiling_db
    except ValidationError as error:
        where = f"{folder.name}/{Constants.FILE}"
        raise AudioPlanError(f"{where} fora do contrato: {_problems(error)}") from error


def _problems(error: ValidationError) -> str:
    return "; ".join(f"{'.'.join(map(str, e['loc'])) or '(arquivo)'}: {e['msg']}" for e in error.errors())
