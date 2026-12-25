"""Refaz só o áudio do longo 16:9: voz dos conectores com ganho até -14 LUFS (pico <= -1,5 dBFS) e remux sobre o vídeo já codificado.
Uso: refazer_audio.py video_entrada.mp4 saida.mp4"""  # noqa: E501

import re
import subprocess
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
R = EP.parents[3] / "renders" / "top4-escandalos-financeiros"
W = R / "trabalho"
CON = {"C0": "c0", "C1": "c1", "C2": "c2", "C3": "c3", "F": "f"}


def sh(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def lufs(path):
    r = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-nostats",
            "-hide_banner",
            "-i",
            str(path),
            "-af",
            "ebur128",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    ).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def main(entrada, saida):
    for nome, voz in CON.items():
        wav = W / f"a-{nome}.wav"
        d = float(
            sh(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=duration",
                    "-select_streams",
                    "v:0",
                    "-of",
                    "csv=p=0",
                    str(R / "partes" / f"{nome.lower()}.mp4"),
                ]
            ).stdout
        )
        bruto = W / f"b-{nome}.wav"
        # versão sem ganho: nivelamento simples, depois ganho medido
        sh(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-y",
                "-i",
                str(EP / "voz" / f"{voz}.wav"),
                "-af",
                f"aresample=48000,apad=whole_dur={d:.6f},atrim=0:{d:.6f}",
                "-ac",
                "2",
                "-t",
                f"{d:.6f}",
                str(bruto),
            ]
        )
        g = -14.0 - lufs(bruto)
        sh(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-y",
                "-i",
                str(bruto),
                "-af",
                f"volume={g:.2f}dB,alimiter=limit=0.84:level=disabled",
                "-ac",
                "2",
                "-t",
                f"{d:.6f}",
                str(wav),
            ]
        )
        print(nome, "ganho", round(g, 2), "dB; depois", lufs(wav), "LUFS")
    sh(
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
    sh(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-i",
            entrada,
            "-i",
            str(W / "audio-final.wav"),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-t",
            str(
                float(
                    sh(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            "-show_entries",
                            "stream=duration",
                            "-select_streams",
                            "v:0",
                            "-of",
                            "csv=p=0",
                            entrada,
                        ]
                    ).stdout
                )
            ),
            saida,
        ]
    )


if __name__ == "__main__":
    main(*sys.argv[1:3])
