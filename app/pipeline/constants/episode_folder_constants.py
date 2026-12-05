"""Os tipos de vídeo com pasta própria em `data/episodes/` (ADR 068); dados fixos sem I/O."""

from __future__ import annotations

from typing import Final


class EpisodeFolderConstants:
    GROUPS: Final = ("3d", "motion", "flow")  # o ensaio longo e os cortes seguem direto em data/episodes/
