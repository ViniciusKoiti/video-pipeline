"""Brilho de cada fala: centroide, frequência abaixo da qual há 95% da energia e energia acima de 6 kHz (dB relativo ao total)."""  # noqa: E501

import csv
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, welch

HERE = Path(__file__).resolve().parent
shelf_db = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
FC = float(sys.argv[2]) if len(sys.argv) > 2 else 5000


def met(x, sr):
    f, p = welch(x, sr, nperseg=4096)
    c = (f * p).sum() / p.sum()
    cum = np.cumsum(p) / p.sum()
    return (
        round(c),
        round(f[np.searchsorted(cum, 0.95)]),
        round(10 * np.log10(p[f > 6000].sum() / p.sum()), 1),
    )


def shelf(x, sr, g, fc=5000):
    """Prateleira alta simples: x + (10^(g/20)-1) * passa-alta(x)."""
    hp = sosfilt(butter(2, fc, "high", fs=sr, output="sos"), x)
    return x + (10 ** (g / 20) - 1) * hp


for estilo, shot in [(r[1], r[2]) for r in csv.reader((HERE / "roteiro.tsv").open(), delimiter="\t")]:
    sr, x = wavfile.read(HERE / "voz" / (shot + ".wav"))
    x = x.astype("f8") / 32768
    print(
        "%-11s %-8s" % (shot, estilo),  # noqa: UP031
        met(x, sr),
        ("com prateleira %.0f dB: %s" % (shelf_db, met(shelf(x, sr, shelf_db, FC), sr)))  # noqa: UP031
        if shot == "condenados" and shelf_db
        else "",
    )
