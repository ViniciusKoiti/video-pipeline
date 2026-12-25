"""Mistura sem trilha, para o Reel no Instagram: só narração e efeitos (earshot, Generated).

A trilha "Spirit of Fire" é da Biblioteca de Áudio do YouTube, válida só em vídeo publicado no YouTube (ADR 007 e 030).
Reusa as cues e a medição de loudness de mixar.py; não entra em audio/trilha.mp3.
Saída: audio/mix-sem-trilha.wav com −14 LUFS.
"""  # noqa: E501

import subprocess

import mixar

PRE = mixar.AUDIO / "mix-sem-trilha-pre.wav"
OUT = mixar.AUDIO / "mix-sem-trilha.wav"


def build_command():
    inputs = ["-i", str(mixar.VOICE)]
    filters = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[v0]"]
    labels = ["[v0]"]
    for n, (name, at, vol) in enumerate(mixar.CUES, start=1):
        inputs += ["-i", str(mixar.AUDIO / name)]
        ms = int(round(at * 1000))
        filters.append(
            f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[c{n}]"
        )
        labels.append(f"[c{n}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0[m]")
    filters.append(f"[m]atrim=0:{mixar.DURATION}[out]")
    return (
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        + inputs
        + ["-filter_complex", ";".join(filters), "-map", "[out]", "-ar", "48000", "-ac", "2", str(PRE)]
    )


if __name__ == "__main__":
    subprocess.run(build_command(), check=True)
    m = mixar.two_pass_loudness(PRE, OUT)
    print("mix sem trilha ok", OUT, "medido I", m["input_i"], "TP", m["input_tp"])
