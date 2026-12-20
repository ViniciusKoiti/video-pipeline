"""Remonta o master v4 a partir das partes de quadros e da mixagem, e valida o MP4 (dois streams)."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "saida" / os.environ.get("VERSAO", "v4")
FPS = 24
TOTAL = json.loads((HERE / "ritmo.json").read_text())["quadros"]


def partes():
    """Partes de quadros em ordem, sem buracos, do quadro 0 ao último."""
    pares = []
    for x in OUT.glob("imagem-*-*.mp4"):
        if x.name.endswith(".tmp.mp4"):
            continue
        a, b = (int(v) for v in x.stem.split("-")[1:3])
        pares.append((a, b, x))
    pares.sort()
    cursor = 0
    for a, b, _ in pares:
        assert a == cursor, (a, cursor)
        cursor = b
    assert cursor == TOTAL, (cursor, TOTAL)
    return [x for *_, x in pares]


def probe(path):
    return json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]
        )
    )


def main():
    pieces = partes()
    assert sum(int(probe(x)["streams"][0]["nb_frames"]) for x in pieces) == TOTAL
    index = OUT / "montagem.txt"
    index.write_text("".join("file '" + x.name + "'\n" for x in pieces))
    final = OUT / "americanas-final.mp4"
    tmp = final.with_suffix(".tmp.mp4")
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "1", "-i", str(index),
            "-i", str(OUT / "mix-final.wav"), "-map", "0:v:0", "-map", "1:a:0",
            "-vf", "scale=in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-threads", "4",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            "-t", f"{TOTAL / FPS:.6f}", "-movflags", "+faststart", str(tmp),
        ],
        check=True,
    )
    verificar(tmp, final)


def verificar(tmp, final):
    report = probe(tmp)
    v, a = report["streams"]
    assert (v["codec_name"], v["width"], v["height"], v["pix_fmt"]) == ("h264", 1080, 1920, "yuv420p")
    assert int(v["nb_frames"]) == TOTAL, v["nb_frames"]
    assert a["codec_name"] == "aac" and a["channels"] == 2 and a["sample_rate"] == "48000"
    assert abs(float(report["format"]["duration"]) - TOTAL / FPS) < 0.02, report["format"]["duration"]
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(tmp), "-f", "null", "-"], check=True)
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(tmp), "-vn", "-af",
         "loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    report["audio_medida"] = json.loads(re.findall(r"\{[^{}]*\}", res.stderr)[-1])
    report["sha256"] = hashlib.sha256(tmp.read_bytes()).hexdigest()
    report["format"]["filename"] = final.name
    (OUT / "conferencia.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    tmp.replace(final)
    print(final, report["audio_medida"], flush=True)


def atualizar_som():
    final = OUT / "americanas-final.mp4"
    tmp = final.with_suffix(".som.tmp.mp4")
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-i", str(final), "-i", str(OUT / "mix-final.wav"),
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            "-t", f"{TOTAL / FPS:.6f}", "-movflags", "+faststart", str(tmp),
        ],
        check=True,
    )
    verificar(tmp, final)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--som", action="store_true", help="Remixa o master existente trocando só o áudio.")
    if cli.parse_args().som:
        atualizar_som()
    else:
        main()
