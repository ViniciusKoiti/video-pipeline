"""Carrega a direção de arte do episódio, `kit/direcao.py` (ADR 070).

É o único ponto em que o `vp` executa código de um episódio: o arquivo é do dono, versionado com o episódio,
e roda com as permissões de quem chamou o comando, como rodava o `gerar_planos.py`. Não é descoberta de
comandos: o registro do CLI segue por import explícito (RF4).
"""

from __future__ import annotations

import importlib.util
from collections.abc import Callable
from pathlib import Path
from typing import Any

from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.constants.kit_studio_constants import KitStudioConstants as Studio
from app.pipeline.visuals.kit_clip.error import KitClipError


def load_direction(kit: Path) -> Callable[[Any], Any]:
    """A função `montar` do `direcao.py` da pasta `kit`."""
    path = kit / Studio.DIRECTION_FILE
    if not path.is_file():
        raise KitClipError(f"falta a direção de arte do episódio: {Constants.FOLDER}/{Studio.DIRECTION_FILE}")
    spec = importlib.util.spec_from_file_location(f"direcao_{kit.parent.name.replace('-', '_')}", path)
    if spec is None or spec.loader is None:
        raise KitClipError(f"não consegui carregar {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    entry = getattr(module, Studio.ENTRY, None)
    if not callable(entry):
        raise KitClipError(f"{Studio.DIRECTION_FILE} precisa de uma função `{Studio.ENTRY}(clip)`")
    loaded: Callable[[Any], Any] = entry
    return loaded
