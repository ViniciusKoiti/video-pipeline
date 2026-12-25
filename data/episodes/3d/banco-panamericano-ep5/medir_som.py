"""Mede, para cada efeito, quantos dB ele fica abaixo da voz (RMS na janela do próprio efeito, antes da normalização final)."""  # noqa: E501

import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
SR = 48000


def load(p):
    sr, x = wavfile.read(p)
    scale = np.iinfo(x.dtype).max + 1 if x.dtype.kind == "i" else 1.0
    x = x.astype("f8") / scale
    if x.ndim > 1:
        x = x.mean(1)
    return sr, x


import subprocess  # noqa: E402

sub = subprocess.run(
    [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(HERE / "voz" / "montada.wav"),
        "-ar",
        str(SR),
        "-ac",
        "1",
        "-f",
        "wav",
        "/tmp/ep5-voz48.wav",
    ],
    check=True,
)
_, voz = load("/tmp/ep5-voz48.wav")
voz = voz.copy()
voz[int(21.7 * SR) : int(24.9 * SR)] *= 0.79


def rms(a):
    return 20 * np.log10(np.sqrt(np.mean(a**2)) + 1e-12)


out = []
for r in json.load((HERE / "audio" / "registro-sons.json").open()):
    if r["arquivo"].startswith("base"):
        continue
    sr, x = load(HERE / "audio" / r["arquivo"])
    if sr != SR:
        continue
    x = x * r["volume"]
    a = int(r["segundo"] * SR)
    b = min(a + len(x), len(voz))
    v = voz[a:b]
    e = x[: b - a]
    # só onde a voz fala (> -40 dBFS em janelas de 50 ms)
    w = SR // 20
    n = (len(v) // w) * w
    act = (np.sqrt((v[:n].reshape(-1, w) ** 2).mean(1)) > 0.01).repeat(w)
    if act.sum() < SR * 0.2:
        out.append((r["arquivo"], r["segundo"], None, "sem fala na janela"))
        continue
    out.append((r["arquivo"], r["segundo"], round(rms(e[:n][act]) - rms(v[:n][act]), 1), ""))
for o in out:
    print("%-34s %7.2f s  efeito vs voz (nas falas): %s dB %s" % (o[0], o[1], o[2], o[3]))  # noqa: UP031


# ---- leito (todos os efeitos + base) contra a voz, na janela de cada efeito crítico, como na revisão de som ----  # noqa: E501
def stem(skip=()):
    total = np.zeros(len(voz) + SR * 6)
    for r in json.load((HERE / "audio" / "registro-sons.json").open()):
        if r["arquivo"] in skip:
            continue
        sr, x = load(HERE / "audio" / r["arquivo"])
        x = x * r["volume"]
        a = int(r["segundo"] * SR)
        total[a : a + len(x)] += x[: len(total) - a]
    return total


bed = stem()
print("\nLeito (todos os efeitos + base) contra a voz, janela do efeito, só onde a voz fala:")
for nome, a, b in [
    ("metal (cofre)", 0.2, 2.3),
    ("motor do carro", 29.0, 31.6),
    ('sub drop sobre "4,3 bi"', 75.45, 77.6),
    ("impacto do fecho", 118.7, 120.0),
    ("socorro (moedas)", 21.85, 24.0),
]:
    v = voz[int(a * SR) : int(b * SR)]
    e = bed[int(a * SR) : int(b * SR)]
    w = SR // 20
    n = (len(v) // w) * w
    act = (np.sqrt((v[:n].reshape(-1, w) ** 2).mean(1)) > 0.01).repeat(w)
    if act.sum() < SR * 0.15:
        print("  %-28s janela sem fala" % nome)  # noqa: UP031
        continue
    only = stem(skip=("base-gerada.wav",))[int(a * SR) : int(b * SR)]

    def hp(x):
        return sosfilt(butter(4, 1500, "high", fs=SR, output="sos"), x)

    print(
        "  %-28s leito+base %.1f dB | só efeitos %.1f dB | só efeitos acima de 1,5 kHz %.1f dB (todos vs voz, nas falas)"  # noqa: E501, UP031
        % (
            nome,
            rms(e[:n][act]) - rms(v[:n][act]),
            rms(only[:n][act]) - rms(v[:n][act]),
            rms(hp(only)[:n][act]) - rms(hp(v)[:n][act]),
        )
    )
