"""A fala do Short nivelada; a curta demais para o nivelador recebe ganho direto (ADR 069, emenda da 054)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from app.media.constants.short_pace_constants import ShortPaceConstants as C
from app.media.constants.voice_level_constants import VoiceLevelConstants
from app.media.voice_level import VoiceLevelError, level_voice
from app.media.wav import wav_is_valid


def _ffmpeg(args: list[str], name: str) -> str:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", *args], capture_output=True, text=True, check=False
    )
    if result.returncode:
        raise VoiceLevelError(f"{name}: falha no ganho direto: {result.stderr.strip()[-250:]}")
    return result.stderr


def _gain(source: Path, reason: VoiceLevelError) -> tuple[Path, str]:
    log = _ffmpeg(["-i", str(source), "-af", "ebur128", "-f", "null", "-"], source.name)
    found = re.findall(r"I:\s+(-?[0-9.]+) LUFS", log)
    if not found or float(found[-1]) <= C.UNMEASURABLE_LUFS:
        raise reason
    measured = float(found[-1])
    gain = VoiceLevelConstants.TARGET_LUFS - measured
    out = source.parent / C.GAIN_DIRECTORY / f"{source.stem}-gain.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    filters = (
        f"volume={gain:.2f}dB,alimiter=limit={C.GAIN_LIMIT}:level=false,"
        f"aresample={VoiceLevelConstants.SAMPLE_RATE}"
    )
    _ffmpeg(["-v", "error", "-y", "-i", str(source), "-af", filters, "-ac", "2", "-c:a", "pcm_s16le",
             str(out)], source.name)
    return out, f"ganho direto de {gain:.1f} dB (medido {measured} LUFS); o nivelador recusou: {reason}"


def level_or_gain(source: Path) -> tuple[Path, str | None]:
    """A cópia nivelada e, quando foi preciso o ganho direto, a nota para mostrar a quem monta."""
    try:
        return level_voice(source), None
    except VoiceLevelError as reason:
        if not wav_is_valid(source):
            raise
        return _gain(source, reason)
