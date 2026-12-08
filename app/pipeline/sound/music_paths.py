"""Onde fica cada faixa do catálogo em `data/music/` (ADR 030, emenda de 2026-11-22).

As faixas ficam em pastas por gênero ou clima (`lofi/`, `calmo/`…), cada uma com o ativo `<id>.json` ao lado
do áudio. O `file` do `catalog.json` é o caminho relativo a `data/music/` (`lofi/ytal-never-play.mp3`); faixa
antiga sem pasta continua valendo na raiz. No episódio a cópia vai sempre para a raiz de `assets/`, então a
pasta do catálogo não muda nada no episódio nem no render.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath

from app.pipeline.schemas import MusicTrack
from app.pipeline.sound.music import MusicCatalogError


def relative_file(track: MusicTrack) -> PurePosixPath:
    """O `file` da faixa, recusando caminho absoluto ou que saia de `data/music/`."""
    path = PurePosixPath(track.file)
    if path.is_absolute() or ".." in path.parts or not path.name:
        raise MusicCatalogError(f"{track.asset_id}: caminho {track.file!r} fora de data/music/")
    return path


def media_path(music_dir: Path, track: MusicTrack) -> Path:
    return music_dir / relative_file(track)


def asset_path(music_dir: Path, track: MusicTrack) -> Path:
    """O ativo fica na mesma pasta do áudio."""
    return music_dir / relative_file(track).parent / f"{track.asset_id}.json"


def episode_media_name(track: MusicTrack) -> str:
    return f"assets/{relative_file(track).name}"


def folder_name(folder: str | None) -> str:
    """A pasta pedida, como um nome só (sem barra nem `..`); vazia é a raiz."""
    name = (folder or "").strip()
    if name in {".", ".."} or "/" in name or "\\" in name:
        raise MusicCatalogError(f"pasta {folder!r} inválida: use um nome só, como 'lofi'")
    return name
