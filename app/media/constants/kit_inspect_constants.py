"""Onde fica o checkout do motion-kit e como o `inspect` dele é chamado (ADR 070)."""

from __future__ import annotations

from pathlib import Path
from typing import Final


class KitInspectConstants:
    # roda pelo código-fonte do kit (`scripts/video.mjs`), não pelo `dist`, que pode estar atrás
    CHECKOUT: Final = Path("~/projetos/motion-kit")
    SCRIPT: Final = Path("scripts/video.mjs")
    PROJECT_VARIABLE: Final = "MOTION_VIDEO_PROJECT"
    NODE_FLAGS: Final = ("--disable-warning=ExperimentalWarning",)
    TIMEOUT_S: Final = 600
