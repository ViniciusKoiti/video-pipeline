"""Mede o motor contra a voz como o revisor de som: janelas de 100 ms, RMS antes da normalização final.
Janela com voz = dentro de 12 dB da mediana da fala. Testa deslocamentos da grade de 0, 25, 50 e 75 ms."""

import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
SR = 48000
sr, v = wavfile.read(HERE / "voz" / "montada.wav")
v = v.astype("f8") / 32768
if sr != SR:
    from scipy.signal import resample_poly

    v = resample_poly(v, SR, sr)
v = v.copy()
v[int(21.7 * SR) : int(24.9 * SR)] *= 0.79
sr2, m = wavfile.read(HERE / "audio" / "motor-gerado.wav")
m = m.astype("f8") / (32768 if m.dtype.kind == "i" else 1)
m = m.mean(1) if m.ndim > 1 else m
reg = {r["arquivo"]: r for r in json.load((HERE / "audio" / "registro-sons.json").open())}["motor-gerado.wav"]
m = m * reg["volume"]
t0 = reg["segundo"]
w = SR // 10


def rms(a):
    return np.sqrt(np.mean(a**2)) + 1e-12


allw = np.array([rms(v[i : i + w]) for i in range(0, len(v) - w, w)])
med = np.median(allw[allw > 10 ** (-50 / 20)])
lim = med * 10 ** (-12 / 20)
print("mediana da fala %.1f dBFS; janela com voz: > %.1f dBFS" % (20 * np.log10(med), 20 * np.log10(lim)))  # noqa: UP031
for off in (0, 25, 50, 75):
    d = []
    for i in range(int((t0 + off / 1000) * SR), int((t0 + len(m) / SR) * SR) - w, w):
        vr = rms(v[i : i + w])
        if vr < lim:
            continue
        j = i - int(t0 * SR)
        if j < 0 or j + w > len(m):
            continue
        d.append(20 * np.log10(rms(m[j : j + w]) / vr))
    print(
        "grade +%2d ms: %d janelas com voz | mediana %.1f dB | pior %.1f dB"  # noqa: UP031
        % (off, len(d), np.median(d), max(d))
    )
