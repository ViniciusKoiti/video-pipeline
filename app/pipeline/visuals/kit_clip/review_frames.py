"""Quais quadros do `review` do kit entram nas folhas de conferência (ADR 070). Sem render de vídeo.

As pastas vêm da mais nova para a mais antiga: a cena revista de novo depois de um ajuste substitui a da
conferência completa. A tira de corte entre duas cenas só vale se for de uma pasta em que as duas cenas
já estavam como ficaram; por isso, com uma das duas revista, a tira da pasta mais antiga fica de fora.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.visuals.kit_clip.error import KitClipError

Labeled = tuple[str, Path]


def newest(folders: Sequence[Path], pattern: str) -> tuple[Path, int] | None:
    """O primeiro arquivo que casa, na pasta mais nova que o tiver, e o índice dessa pasta."""
    for index, folder in enumerate(folders):
        hits = sorted(folder.glob(pattern))
        if hits:
            return hits[0], index
    return None


def scene_frames(
    folders: Sequence[Path], order: Sequence[str], kind: str, composition: str = Constants.COMPOSITION
) -> tuple[list[Labeled], set[str]]:
    """O quadro (`start` ou `end`) de cada cena, na ordem do vídeo, e as cenas que vieram de uma pasta mais
    nova que a última (as revistas depois do ajuste)."""
    files: list[Labeled] = []
    redone: set[str] = set()
    for scene in order:
        hit = newest(folders, f"{composition}-{scene}-{kind}-f*.png")
        if hit is None:
            raise KitClipError(f"sem quadro {kind} de {scene} nas pastas do review")
        if hit[1] < len(folders) - 1:
            redone.add(scene)
        files.append((scene, hit[0]))
    return files, redone


def cut_strips(
    folders: Sequence[Path], order: Sequence[str], redone: set[str], composition: str = Constants.COMPOSITION
) -> list[Labeled]:
    """As tiras de corte que existem, na ordem do vídeo."""
    strips: list[Labeled] = []
    for before, after in zip(order, order[1:], strict=False):
        stale = before in redone or after in redone
        hit = newest(folders[:-1] if stale else folders, f"{composition}-{before}__{after}-cut.png")
        if hit is not None:
            strips.append((f"{before} > {after}", hit[0]))
    return strips
