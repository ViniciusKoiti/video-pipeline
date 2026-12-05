from __future__ import annotations

from app.pipeline.models._schemas_types import AudioCeiling
from app.pipeline.models.model import Model


class AudioPlan(Model):
    """`audio.json`: o que o vídeo decide sobre o próprio som (ADR 067)."""

    ceiling_db: AudioCeiling
