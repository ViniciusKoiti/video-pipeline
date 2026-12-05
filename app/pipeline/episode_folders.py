"""Onde fica a pasta de um vídeo (ADR 068): direto em `data/episodes/<id>/` ou numa pasta de tipo,
`data/episodes/<tipo>/<id>/`. O id é o mesmo nos dois casos e não se repete entre eles."""

from __future__ import annotations

from pathlib import Path

from app.errors import PipelineError
from app.pipeline.constants.episode_folder_constants import EpisodeFolderConstants as Constants


class EpisodeFolderError(PipelineError, ValueError):
    """Id que não aponta para uma pasta só."""


def episode_folder(root: Path, episode_id: str) -> Path:
    """A pasta que existe com esse id; se não houver nenhuma, a de sempre (`root/<id>`)."""
    if episode_id in Constants.GROUPS:
        raise EpisodeFolderError(f"{episode_id} é o nome de um tipo de vídeo, não um id")
    plain = root / episode_id
    candidates = (plain, *(root / group / episode_id for group in Constants.GROUPS))
    found = [folder for folder in candidates if folder.is_dir()]
    if len(found) > 1:
        places = ", ".join(folder.relative_to(root).as_posix() for folder in found)
        raise EpisodeFolderError(f"{episode_id} existe em mais de uma pasta ({places}): deixe uma só")
    return found[0] if found else plain


def episode_roots(root: Path) -> tuple[Path, ...]:
    """As pastas que têm vídeos direto dentro: `root` e cada tipo."""
    return (root, *(root / group for group in Constants.GROUPS))
