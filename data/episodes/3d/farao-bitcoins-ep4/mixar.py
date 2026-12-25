"""Mistura do episódio 3: narração, efeitos (earshot, Generated) e trilha opcional (audio/trilha.mp3 ou .wav).

Efeitos gerados localmente (earshot). Trilha opcional da Biblioteca de Áudio do YouTube, só se o arquivo for colocado em audio/trilha.mp3 ou .wav. Saída: audio/mix.wav com −14 LUFS.
"""  # noqa: E501

import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
VOICE = HERE / "voz" / "montada.wav"
OUT = AUDIO / "mix.wav"
DURATION = 152.0

# (arquivo, segundo do marcador, volume linear)
CUES = [
    ("01-turbina.wav", 0.0, 0.5),
    ("02-papel-rasgando.wav", 2.0, 0.6),
    ("03-portao-metal.wav", 3.4, 0.7),
    ("16-rewind.wav", 15.9, 0.5),
    ("29-clique-botao.wav", 29.4, 0.8),
    ("29-moeda.wav", 29.8, 0.5),
    ("29-moeda.wav", 29.95, 0.5),
    ("29-moeda.wav", 30.1, 0.5),
    ("102-alarme.wav", 102.0, 0.5),
    ("102-carimbo.wav", 102.6, 0.8),
    ("102-queda-sub.wav", 102.6, 0.7),
]
# Caixa registradora com tensão crescente, entre 1:12 e 1:18.
for i, t in enumerate([72.0, 72.8, 73.4, 73.8, 74.1, 74.35, 74.55, 74.7, 74.8, 74.9]):
    CUES.append(("72-tique-caixa.wav", t, 0.35 + 0.02 * i))


def build_command():
    inputs = ["-i", str(VOICE)]
    filters = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[v0]"]
    labels = ["[v0]"]
    for n, (name, at, vol) in enumerate(CUES, start=1):
        inputs += ["-i", str(AUDIO / name)]
        ms = int(round(at * 1000))
        filters.append(
            f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[c{n}]"
        )
        labels.append(f"[c{n}]")
    k = len(CUES) + 1
    # Trilha da Biblioteca de Áudio do YouTube (só no YouTube). Entra se o arquivo existir; sem ele, sem fundo musical.  # noqa: E501
    track = next((p for p in (AUDIO / "trilha.mp3", AUDIO / "trilha.wav") if p.exists()), None)
    if track is not None:
        inputs += ["-i", str(track)]
        filters.append(
            f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DURATION},"
            f"afade=t=in:d=2,afade=t=out:st={DURATION - 3}:d=3,volume=0.22[trk]"
        )
        labels.append("[trk]")
    mix = "".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0[m]"
    filters.append(mix)
    filters.append("[m]loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:" + str(DURATION) + "[out]")
    graph = ";".join(filters)
    return (
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        + inputs
        + ["-filter_complex", graph, "-map", "[out]", "-ar", "48000", "-ac", "2", str(OUT)]
    )


def two_pass_loudness(pre: Path, out: Path):
    # Passo 1: medir. Passo 2: aplicar ganho linear com os valores medidos (sem compressão dinâmica).
    res = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(pre),
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    text = res.stderr
    js = text[text.rindex("{") : text.rindex("}") + 1]
    import json

    m = json.loads(js)
    af = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
        f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(pre),
            "-af",
            af,
            "-ar",
            "48000",
            "-ac",
            "2",
            str(out),
        ],
        check=True,
    )
    return m


if __name__ == "__main__":
    pre = AUDIO / "mix-pre.wav"
    graph_cmd = build_command()
    # Remove a normalização do grafo e grava o mix sem ajuste de volume final.
    graph_cmd = [
        c.replace(
            "[m]loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:" + str(DURATION) + "[out]",
            "[m]atrim=0:" + str(DURATION) + "[out]",
        )
        if c.startswith("[m]loudnorm")
        else c
        for c in graph_cmd
    ]
    graph_cmd[-1] = str(pre)
    subprocess.run(graph_cmd, check=True)
    m = two_pass_loudness(pre, OUT)
    print("mix ok", OUT, "medido I", m["input_i"], "TP", m["input_tp"])
