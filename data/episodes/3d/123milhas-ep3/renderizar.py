import argparse
import subprocess
import time
from pathlib import Path

from aeroporto import opening
from edicao import Edit
from estudio import Studio


def render(file, w, fps, start, end):
    stage = Studio(w, round(w * 738 / 1080))
    ed = Edit(w, round(w * 16 / 9))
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
        f"{w}x{ed.h}",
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
        if t < 15:
            opening(stage, t)
        else:
            from cenas import draw

            draw(stage, t, shot, ed)
        frame = ed.compose(stage.render(), shot["shot"], cap, t)
        proc.stdin.write(frame.tobytes())
        if (i - round(start * fps)) % (fps * 5) == 0:
            print(round(t, 2), round(time.perf_counter() - beg, 1), flush=True)
    proc.stdin.close()
    assert proc.wait() == 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float, default=152)
    a = p.parse_args()
    render(a.file, a.width, a.fps, a.start, a.end)
