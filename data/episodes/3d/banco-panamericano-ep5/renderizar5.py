"""Render 9:16 (1080x1920) do Ep. 5. Uso: renderizar5.py saida.mp4 [--start s --end s]  ou  --stills 'tempo,tempo,...' pasta"""  # noqa: E501

import argparse
import bisect
import json
import subprocess
import time
from pathlib import Path

import cenas5
from estudio import HERE, Studio
from quadro5 import XR, H, W, compose


def timeline():
    shots = json.loads((HERE / "timeline.json").read_text())
    caps = json.loads((HERE / "legendas.json").read_text())
    return shots, caps, [q["start"] for q in shots], [q["start"] for q in caps]


def frame(stage, shots, caps, sa, ca, t):
    sh = shots[max(0, bisect.bisect_right(sa, t) - 1)]
    # entre falas a imagem do plano anterior segue até o início do próximo (sem corte morto)
    nxt = bisect.bisect_right(sa, t)
    c = caps[max(0, bisect.bisect_right(ca, t) - 1)]
    cap = c["text"] if c["start"] <= t < c["end"] else ""
    stage.reset()
    stage.shift = tuple(float(v) for v in __import__("os").environ.get("SHIFT", "-45,-120").split(","))
    stage.safe = (40, 395, XR, 1900)
    end = shots[nxt]["start"] if nxt < len(shots) else sh["end"] + 0.4
    cenas5.draw(stage, t, dict(sh, end=max(sh["end"], end - 0.01)))
    d = max(sh["end"], end - 0.01) - sh["start"]
    p = min(1, max(0, (t - sh["start"]) / max(d, 1e-6)))
    return compose(stage.render(), sh["shot"], p, cap, t)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file", type=Path)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float, default=126)
    ap.add_argument("--stills", default="")
    a = ap.parse_args()
    stage = Studio(W, H, fit_height=False, zoom=float(__import__("os").environ.get("ZOOM", "1.12")))
    shots, caps, sa, ca = timeline()
    if a.stills:
        a.file.mkdir(parents=True, exist_ok=True)
        for t in [float(x) for x in a.stills.split(",")]:
            frame(stage, shots, caps, sa, ca, t).save(a.file / f"q_{t:06.2f}.png")
        raise SystemExit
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
        str(a.fps),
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
        str(a.file),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(round(a.start * a.fps), round(a.end * a.fps)):
        t = i / a.fps
        proc.stdin.write(frame(stage, shots, caps, sa, ca, t).tobytes())
        if (i - round(a.start * a.fps)) % (a.fps * 5) == 0:
            print(round(t, 2), round(time.perf_counter() - beg, 1), flush=True)
    proc.stdin.close()
    assert proc.wait() == 0
