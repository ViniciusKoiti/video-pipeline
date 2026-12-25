"""Render 9:16 (1080x1920) do episódio 3 para Shorts. Mesmo roteiro de tempo e mesmas cenas do renderizar169.py."""  # noqa: E501

import argparse
import subprocess
import time
from pathlib import Path

import cenas
from aeroporto import opening
from edicao import Edit
from estudio import Studio
from quadro916 import SAFE, H, W, compose


def render(file, fps, start, end):
    stage = Studio(W, H, fit_height=False, zoom=0.8)
    ed = Edit(W, H)
    beg = time.perf_counter()
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-framerate",
        str(fps),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(file),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(round(start * fps), round(end * fps)):
        t = i / fps
        shot, cap = ed.when(t)
        stage.reset()
        # Letreiros 3D encaixados no quadro só nos blocos 2 a 5; a abertura (t < 15 s) fica como estava.
        stage.safe = SAFE if t >= 15 else None
        if t < 15:
            cenas.face_block1(stage)
            opening(stage, t)
            cenas.focus_block1(stage, t)
        else:
            cenas.draw(stage, t, shot, ed)
        frame = compose(stage.render(), shot["shot"], cap, t)
        proc.stdin.write(frame.tobytes())
        if (i - round(start * fps)) % (fps * 5) == 0:
            print(round(t, 2), round(time.perf_counter() - beg, 1), flush=True)
    proc.stdin.close()
    assert proc.wait() == 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float, default=152)
    a = p.parse_args()
    render(a.file, a.fps, a.start, a.end)
