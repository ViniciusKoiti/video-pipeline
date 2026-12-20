"""Render determinístico WebGL em loopback. Recebe 'quadros' ou 'video'."""

import argparse
import base64
import functools
import http.server
import os
import subprocess
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS = 24
FRAMES = FPS * 122
SAMPLES = [
    0,
    7.75,
    10.9,
    15.9,
    23.8,
    26.4,
    28.3,
    37,
    38.9,
    40.6,
    47.8,
    52.2,
    55.5,
    59,
    66.2,
    69.8,
    75.9,
    79.8,
    83.3,
    87.7,
    91.6,
    97.4,
    101.1,
    106.5,
    108.8,
    111.4,
    114.7,
    118.2,
    121.3,
]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def render(mode, scale, start, stop):
    root = HERE / "saida"
    root.mkdir(exist_ok=True)
    frames = root / "quadros"
    frames.mkdir(exist_ok=True)
    chrome = sorted(
        Path.home().glob(
            ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
        )
    )[-1]
    with (
        http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=HERE)) as srv,
        sync_playwright() as pw,
    ):
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(
            executable_path=str(chrome),
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page()
        page.on("pageerror", lambda e: print(e, flush=True))
        page.goto(f"http://127.0.0.1:{srv.server_port}/index.html?scale={scale}", wait_until="load")
        page.wait_for_function("window.pronto || window.erro", timeout=180000)
        if error := page.evaluate("window.erro"):
            raise RuntimeError(error)
        numbers = (
            range(start, stop)
            if mode == "video"
            else [
                round(t * FPS)
                for t in (
                    map(float, os.environ["AM_SAMPLES"].split(",")) if "AM_SAMPLES" in os.environ else SAMPLES
                )
            ]
        )
        if mode == "closes":
            intervals = [(30.84, 33.27), (69.47, 72.00), (84.95, 87.56)]
            numbers = [n for a, b in intervals for n in range(round(a * FPS), round(b * FPS))]
        video = None
        if mode in ("video", "closes"):
            output = root / f"imagem-{start:04d}-{stop:04d}.mp4"
            if mode == "closes":
                output = root / "closes-imagem.mp4"
            video = subprocess.Popen(
                [
                    "ffmpeg",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-y",
                    "-framerate",
                    str(FPS),
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "mjpeg",
                    "-i",
                    "pipe:0",
                    "-vf",
                    "scale=540:960" if mode == "closes" else "null",
                    "-an",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "18",
                    "-threads",
                    "3",
                    "-pix_fmt",
                    "yuv420p",
                    str(output.with_suffix(".tmp.mp4")),
                ],
                stdin=subprocess.PIPE,
            )
        tick = time.monotonic()
        try:
            for i, frame in enumerate(numbers):
                raw = page.evaluate("f=>window.renderFrame(f)", frame)
                data = base64.b64decode(raw.split(",", 1)[1], validate=True)
                if video:
                    video.stdin.write(data)
                else:
                    (frames / f"{frame:04d}.jpg").write_bytes(data)
                if (i + 1) % 120 == 0 or i == 0:
                    print(f"{i + 1}/{len(numbers)}, {time.monotonic() - tick:.1f} s", flush=True)
        finally:
            if video:
                video.stdin.close()
                status = video.wait()
            browser.close()
            srv.shutdown()
        if video:
            if status:
                raise RuntimeError(f"ffmpeg: {status}")
            os.replace(output.with_suffix(".tmp.mp4"), output)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["quadros", "video", "closes"])
    p.add_argument("--scale", type=float, default=1)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stop", type=int, default=FRAMES)
    args = p.parse_args()
    assert 0 <= args.start < args.stop <= FRAMES
    render(args.mode, args.scale, args.start, args.stop)
