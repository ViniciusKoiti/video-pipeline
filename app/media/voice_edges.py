"""Cópia da fala sem o silêncio das pontas, com uma folga antes e depois (ADR 069)."""

from __future__ import annotations

import array
import wave
from pathlib import Path

from app.errors import PipelineError
from app.media.constants.short_pace_constants import ShortPaceConstants as C


class VoiceEdgesError(PipelineError, RuntimeError):
    pass


def trim_edges(source: Path, out: Path) -> Path:
    """Grava em `out` o trecho falado de `source` (WAV de 16 bits); o original não muda."""
    with wave.open(str(source), "rb") as reader:
        params = reader.getparams()
        if params.sampwidth != 2:
            raise VoiceEdgesError(f"{source.name}: o corte das pontas lê só WAV de 16 bits")
        data = array.array("h", reader.readframes(reader.getnframes()))
    channels, rate = params.nchannels, params.framerate
    loud = [index for index, value in enumerate(data) if abs(value) > C.EDGE_THRESHOLD]
    if not loud:
        raise VoiceEdgesError(f"{source.name}: não há fala no WAV")
    begin = max(0, loud[0] // channels - rate * C.EDGE_BEFORE_MS // 1000)
    end = min(len(data) // channels, loud[-1] // channels + rate * C.EDGE_AFTER_MS // 1000)
    out.parent.mkdir(parents=True, exist_ok=True)
    partial = out.with_name(f".{out.name}.tmp")
    with wave.open(str(partial), "wb") as writer:
        writer.setparams(params)
        writer.writeframes(data[begin * channels : end * channels].tobytes())
    partial.replace(out)
    return out
