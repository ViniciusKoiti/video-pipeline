"""Os silêncios de um WAV, em segundos, pelo `silencedetect` do ffmpeg."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from app.errors import PipelineError


class SilenceSpansError(PipelineError, RuntimeError):
    """O ffmpeg não leu o áudio."""


def silence_spans_s(wav: Path, noise_db: float, min_s: float) -> list[tuple[float, float | None]]:
    """(início, fim) de cada silêncio; o fim é `None` quando o silêncio vai até o fim do arquivo."""
    detect = f"silencedetect=noise={noise_db:g}dB:d={min_s:g}"
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "info", "-i", str(wav), "-af", detect, "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise SilenceSpansError(f"ffmpeg falhou em {wav.name}: {result.stderr.strip()[-200:]}")
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", result.stderr)]
    ends: list[float | None] = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", result.stderr)]
    ends += [None] * (len(starts) - len(ends))
    return list(zip(starts, ends, strict=False))
