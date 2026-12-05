"""ADR 067: o teto de pico que cada vídeo declara no `audio.json`; ffmpeg local, sem rede."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.media.short_mix import mix_filter
from app.pipeline.production.episode_build import with_audio_ceiling
from app.pipeline.schemas import EpisodeManifest, VideoSpec
from app.pipeline.sound.audio_plan import AudioPlanError, audio_ceiling
from app.render.audio_graph import limiter, music_mix
from app.render.constants.ffmpeg_constants import FfmpegConstants
from app.render.ffmpeg import assemble, audio_key
from tests.test_music import bed, build_inputs, episode


def declare(folder: Path, content: object) -> None:
    (folder / "audio.json").write_text(json.dumps(content), encoding="utf-8")


def ffmpeg(*args: str) -> str:
    return subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-y", *args], capture_output=True, text=True, check=True
    ).stderr


def sample_peak_db(path: Path) -> float:
    log = ffmpeg("-i", str(path), "-map", "0:a:0", "-af", "astats", "-f", "null", "-")
    return float(re.findall(r"Peak level dB:\s+(-?[\d.]+)", log)[-1])


def test_a_video_without_the_file_declares_nothing(tmp_path: Path) -> None:
    assert audio_ceiling(tmp_path) is None
    declare(tmp_path, {"ceiling_db": -1.5})
    assert audio_ceiling(tmp_path) == -1.5


@pytest.mark.parametrize("content", [{"ceiling_db": -0.2}, {"ceiling_db": -12}, {}, {"teto": -1.5}])
def test_the_file_refuses_a_ceiling_outside_the_range(tmp_path: Path, content: object) -> None:
    declare(tmp_path, content)
    with pytest.raises(AudioPlanError, match=r"audio\.json fora do contrato"):
        audio_ceiling(tmp_path)


def test_the_episode_only_carries_the_ceiling_when_the_video_asks() -> None:
    plain = episode()
    assert "audio_ceiling_db" not in plain.model_dump(mode="json")  # o carimbo do gate 4 de antes vale
    assert with_audio_ceiling(plain, None) is plain
    asked = with_audio_ceiling(plain, -1.5)
    assert asked.model_dump(mode="json")["audio_ceiling_db"] == -1.5
    assert EpisodeManifest.model_validate_json(asked.model_dump_json()) == asked
    with pytest.raises(ValidationError):
        with_audio_ceiling(plain, 0.0)


def test_the_default_mix_is_written_exactly_as_before(tmp_path: Path) -> None:
    assert limiter(None) == FfmpegConstants.LIMITER == "alimiter=limit=0.89:level=false"
    assert limiter(-1.5) == "alimiter=limit=0.8414:level=false"
    assert music_mix([bed(0, 3500)], tmp_path, 48000, 0.0)[1].endswith(f"{FfmpegConstants.LIMITER}[a]")
    asked = music_mix([bed(0, 3500)], tmp_path, 48000, 0.0, ceiling_db=-3.0)[1]
    assert asked.endswith("alimiter=limit=0.7079:level=false[a]")
    assert "TP=-1.5:" in mix_filter([0], 2.0)
    assert "TP=-3.0:" in mix_filter([0], 2.0, ceiling_db=-3.0)


@pytest.mark.parametrize("with_bed", [False, True])
def test_the_ceiling_reaches_the_encoded_audio_with_or_without_a_bed(tmp_path: Path, with_bed: bool) -> None:
    ms = (1500, 1500, 1000)
    root, segments = build_inputs(tmp_path, ms)
    for scene in ("S01", "S02", "S03"):  # fala quase no máximo, para o teto ter o que segurar
        wav = root / "voice" / f"{scene}.wav"
        loud = wav.with_suffix(".alto.wav")
        ffmpeg("-i", str(wav), "-af", "volume=18dB", "-ar", "24000", "-ac", "1", str(loud))
        loud.replace(wav)
    manifest = episode(ms, music=[bed(0, 3500, loop=True)] if with_bed else [])
    spec = VideoSpec(width=320, height=180, fps=10)
    asked = with_audio_ceiling(manifest, -6.0)
    assert audio_key(asked, root, spec, "192k") != audio_key(manifest, root, spec, "192k")
    out = tmp_path / "out" / "final.mp4"
    out.parent.mkdir()
    assemble(asked, root, segments, spec, out)
    assert sample_peak_db(out) <= -4.5  # o AAC passa um pouco do teto de amostra; sem ele ficaria perto de 0
