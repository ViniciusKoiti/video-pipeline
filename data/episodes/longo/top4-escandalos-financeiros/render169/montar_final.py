"""Monta o longo 16:9: conectores + quatro casos. Vídeos mudos em renders/top4-escandalos-financeiros/partes/,
áudio dos casos vem de originais-copia/ (cortado no corte, fade de 0,2 s) e a voz dos conectores de voz/ (nivelada em -14 LUFS).
Uso: montar_final.py saida.mp4"""  # noqa: E501

import json
import os
import subprocess
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
R = EP.parents[3] / "renders" / "top4-escandalos-financeiros"
P = R / "partes"
W = R / "trabalho"
W.mkdir(exist_ok=True)
FPS = 24
SUF = os.environ.get("SUFIXO", "")  # ex.: -v3: usa as partes refeitas, se existirem
ORDEM = [
    ("C0", "c0"),
    ("master", None),
    ("C1", "c1"),
    ("americanas", None),
    ("C2", "c2"),
    ("panamericano", None),
    ("C3", "c3"),
    ("123milhas", None),
    ("F", "f"),
]
CASO = {
    "master": "originais-copia/02-banco-master.mp4",
    "americanas": "originais-copia/01-americanas.mp4",
    "panamericano": "originais-copia/04-panamericano.mp4",
    "123milhas": "originais-copia/03-123milhas.mp4",
}


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(path):
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            text=True,
        )
    )


def main(saida):
    lista_v, lista_a, info = [], [], []
    for nome, voz in ORDEM:
        base = f"{nome}-169-mudo" if voz is None else nome.lower()
        video = P / f"{base}{SUF}.mp4"
        if not video.exists():
            video = P / f"{base}.mp4"  # parte que não mudou nesta versão
        d = dur(video)
        wav = W / f"a-{nome}.wav"
        if voz is None:
            fim = d
            filtro = (
                f"atrim=0:{fim:.6f},asetpts=PTS-STARTPTS,afade=t=out:st={fim - 0.2:.6f}:d=0.2,aresample=48000"
            )
            run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    str(EP / CASO[nome]),
                    "-vn",
                    "-af",
                    filtro,
                    "-ac",
                    "2",
                    "-t",
                    f"{d:.6f}",
                    str(wav),
                ]
            )
        else:
            run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    str(EP / "voz" / f"{voz}.wav"),
                    "-af",
                    f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur={d:.6f},atrim=0:{d:.6f}",
                    "-ac",
                    "2",
                    "-t",
                    f"{d:.6f}",
                    str(wav),
                ]
            )
        lista_v.append(f"file '{video}'\n")
        lista_a.append(f"file '{wav}'\n")
        info.append((nome, round(d, 3)))
    (W / "v.txt").write_text("".join(lista_v))
    (W / "a.txt").write_text("".join(lista_a))
    run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(W / "a.txt"),
            "-c:a",
            "pcm_s16le",
            str(W / "audio-final.wav"),
        ]
    )
    run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(W / "v.txt"),
            "-i",
            str(W / "audio-final.wav"),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(FPS),
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-shortest",
            saida,
        ]
    )
    print(json.dumps(info))


if __name__ == "__main__":
    main(sys.argv[1])
