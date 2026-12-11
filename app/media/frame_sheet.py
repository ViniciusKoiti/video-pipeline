"""Folhas de quadros: várias imagens com rótulo numa grade, em páginas JPEG (ffmpeg)."""

from __future__ import annotations

import subprocess
import tempfile
from collections.abc import Sequence
from pathlib import Path

from app.errors import PipelineError


class FrameSheetError(PipelineError, RuntimeError):
    """O ffmpeg não montou a folha de quadros."""


def _ffmpeg(arguments: Sequence[str]) -> None:
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", *arguments], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise FrameSheetError(f"ffmpeg falhou na folha de quadros: {result.stderr.strip()[:300]}")


def label_filter(label: str, width: int, height: int) -> str:
    text = label.replace("\\", "").replace("'", "").replace(":", r"\:")
    return (
        f"scale={width}:{height},drawbox=x=0:y=0:w=iw*0.3:h=40:color=black@0.75:t=fill,"
        f"drawtext=text='{text}':x=10:y=8:fontsize=24:fontcolor=white"
    )


def build_frame_sheets(
    files: Sequence[tuple[str, Path]], folder: Path, prefix: str, grid: tuple[int, int, int, int]
) -> list[Path]:
    """Grava `<prefix>-NN.jpg` em `folder`, `colunas × linhas` imagens por página, cada uma com o rótulo no
    canto. As páginas antigas do mesmo prefixo são trocadas pelas novas."""
    columns, rows, width, height = grid
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for number, (label, path) in enumerate(files, start=1):
            _ffmpeg(["-i", str(path), "-vf", label_filter(label, width, height), f"{tmp}/{number:03d}.png"])
        for old in folder.glob(f"{prefix}-*.jpg"):
            old.unlink()
        if files:
            tile = f"tile={columns}x{rows}:padding=6:color=white"
            pages = str(folder / f"{prefix}-%02d.jpg")
            _ffmpeg(["-framerate", "1", "-i", f"{tmp}/%03d.png", "-vf", tile, "-q:v", "3", pages])
    return sorted(folder.glob(f"{prefix}-*.jpg"))
