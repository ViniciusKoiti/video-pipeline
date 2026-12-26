"""Testes de `conferir.py` (skill `conferir-video`): defeitos plantados em vídeo minúsculo e contas puras."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "conferir-video" / "conferir.py"
spec = importlib.util.spec_from_file_location("conferir_video", SCRIPT)
assert spec and spec.loader
cv: Any = importlib.util.module_from_spec(spec)
sys.modules["conferir_video"] = cv
spec.loader.exec_module(cv)

FPS = 24


def _gray(levels: list[int], covered: int = cv.GRID) -> bytes:
    """Um quadro por nível: `covered` pontos piscam, o resto fica cinza."""
    return b"".join(bytes([level]) * covered + bytes([90]) * (cv.GRID - covered) for level in levels)


def test_flashes_count_only_above_three_per_second() -> None:
    fast = [255 if i % 4 < 2 else 0 for i in range(FPS * 2)]  # 6 por segundo
    slow = [255 if i % 12 < 6 else 0 for i in range(FPS * 2)]  # 2 por segundo
    assert max(cv.flash_area(_gray(fast), FPS)) == 1.0
    assert max(cv.flash_area(_gray(slow), FPS)) == 0.0


def test_flash_needs_a_quarter_of_the_screen() -> None:
    fast = [255 if i % 4 < 2 else 0 for i in range(FPS * 2)]
    small = cv.flash_area(_gray(fast, cv.GRID // 5), FPS)
    assert max(small) == pytest.approx(0.2, abs=0.01)
    assert cv.flash_spans(small, FPS, 2.0) == []
    assert cv.flash_spans(cv.flash_area(_gray(fast), FPS), FPS, 2.0)[0][0] == 0.0


def test_pieces_follow_the_cuts() -> None:
    spans, hidden = cv.pieces(10.0, [1.0, 1.2, 6.0], 3)
    assert spans == [(0.0, 1.0), (1.2, 6.0), (6.0, 10.0)]  # o plano de 0,2 s é o que fica sem quadro
    assert hidden == 1
    spans, hidden = cv.pieces(8.0, [2.0], 4)
    assert len(spans) == 4 and hidden == 0 and (0.0, 2.0) in spans


def test_open_span_runs_to_the_end_of_the_file() -> None:
    log = "freeze_start: 1.5\nfreeze_end: 2.5\nfreeze_start: 7"
    assert cv.spans(log, "freeze_start", "freeze_end", 9.0) == [(1.5, 2.5), (7.0, 9.0)]


def _video(path: Path, picture: str = "", sound: str = "", size: str = "720x1280") -> Path:
    """4 s com imagem que se mexe e ruído; `picture` e `sound` são filtros com o defeito."""
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s={size}:r=12:d=4{picture}"]
        + ["-f", "lavfi", "-i", "anoisesrc=c=pink:d=4:r=48000:a=0.35:seed=1"]
        + ["-af", f"aformat=channel_layouts=stereo{sound},loudnorm=I=-14:TP=-2", "-ar", "48000"]
        + ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"]
        + ["-c:a", "aac", "-shortest", str(path)],
        check=True,
    )
    return path


def _reasons(video: Path) -> str:
    return "; ".join(cv.measure(video, "short", -14.0, -45.0, video.parent)["motivos"])


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="sem ffmpeg")
def test_good_video_is_ok_and_planted_defects_are_named(tmp_path: Path) -> None:
    good = _video(tmp_path / "bom.mp4")
    assert _reasons(good) == ""
    assert (tmp_path / "folha-1.jpg").stat().st_size > 10_000

    black = ",drawbox=c=black:t=fill:enable='between(t,1,1.5)'"
    bad = _video(tmp_path / "ruim.mp4", black, ",volume=0:enable='between(t,2,2.8)'", "1280x720")
    found = _reasons(bad)
    for expected in ("formato 1280x720", "preto: 1.0", "silêncio de 0.5 s ou mais: 2."):
        assert expected in found
