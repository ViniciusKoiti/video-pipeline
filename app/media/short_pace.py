"""Pausas e velocidade da narração do Short, levando junto o tempo de cada palavra (ADR 069).

Os silêncios de cada fala são encurtados para a pausa padrão ou levados ao valor pedido; depois a fala é
acelerada. Os tempos são todos em milissegundos.
"""

from __future__ import annotations

import re
import subprocess
import wave
from collections.abc import Mapping, Sequence
from pathlib import Path

from app.errors import PipelineError
from app.media.constants.short_pace_constants import ShortPaceConstants as C

Silence = tuple[int, int]
Edit = tuple[int, int, int]  # (corta de, até, ms de silêncio acrescentado)


class ShortPaceError(PipelineError, RuntimeError):
    pass


def _ffmpeg(args: list[str], name: str) -> str:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", *args], capture_output=True, text=True, check=False
    )
    if result.returncode:
        raise ShortPaceError(f"{name}: falha ao ajustar o ritmo: {result.stderr.strip()[-250:]}")
    return result.stderr


def silences_ms(wav: Path) -> list[Silence]:
    log = _ffmpeg(["-i", str(wav), "-af", C.SILENCE_FILTER, "-f", "null", "-"], wav.name)
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    return [(int(a * 1000), int(b * 1000)) for a, b in zip(starts, ends, strict=False)]


def pause_edits(found: Sequence[Silence], pause_ms: int, wanted: Mapping[int, int]) -> list[Edit]:
    """Silêncio maior que o que fica é encurtado; o menor só cresce quando tem valor pedido (`wanted`)."""
    edits: list[Edit] = []
    for order, (begin, end) in enumerate(found):
        keep = wanted.get(order, pause_ms)
        if end - begin > keep:
            edits.append((begin + keep // 2, end - (keep - keep // 2), 0))
        elif order in wanted:
            middle = (begin + end) // 2
            edits.append((middle, middle, keep - (end - begin)))
    return edits


def moved(ms: int, edits: Sequence[Edit], offset: int, speed: float) -> int:
    """Onde um instante da fala original cai na narração pronta."""
    delta = sum(added - max(0, min(ms, end) - begin) for begin, end, added in edits if ms > begin)
    return offset + int((ms + delta) / speed)


def after_silence(ms: int, found: Sequence[Silence]) -> int:
    """O começo de palavra que o reconhecedor marcou dentro de um silêncio passa para o fim dele."""
    for begin, end in found:
        if begin + C.WORD_IN_SILENCE_MS <= ms < end:
            ms = end
    return ms


def frames_of(ms: int, rate: int, width: int) -> int:
    """Quantos bytes de áudio cabem em `ms`, com `width` bytes por quadro."""
    return ms * rate // 1000 * width


def retimed(source: Path, edits: Sequence[Edit], speed: float, scratch: Path) -> tuple[bytes, int]:
    """Os quadros da fala com as pausas ajustadas e acelerada, e a duração dela em ms."""
    with wave.open(str(source), "rb") as reader:
        params = reader.getparams()
        data = reader.readframes(reader.getnframes())
    width = params.nchannels * params.sampwidth

    def at(ms: int) -> int:
        return frames_of(ms, params.framerate, width)

    position, parts = 0, []
    for begin, end, added in edits:
        parts.append(data[at(position) : at(begin)] + bytes(at(added)))
        position = end
    parts.append(data[at(position) :])
    adjusted, faster = scratch / f"{source.stem}-pausas.wav", scratch / f"{source.stem}-ritmo.wav"
    with wave.open(str(adjusted), "wb") as writer:
        writer.setparams(params)
        writer.writeframes(b"".join(parts))
    _ffmpeg(["-v", "error", "-y", "-i", str(adjusted), "-af", f"atempo={speed}", "-c:a", "pcm_s16le",
             str(faster)], source.name)
    with wave.open(str(faster), "rb") as reader:
        frames = reader.readframes(reader.getnframes())
        return frames, reader.getnframes() * 1000 // reader.getframerate()
