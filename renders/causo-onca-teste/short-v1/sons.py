"""Efeitos e trilha sintéticos do causo (ativo `Original`: ruído filtrado, senos e envelopes; nenhuma
amostra de terceiros).

  .venv/bin/python renders/causo-onca-teste/short-v1/sons.py

Saída: sons/*.wav (48 kHz, estéreo). Semente fixa. A viola caipira é síntese aditiva de cordas dobradas
(acordes G–C–D–G em arpejo).
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / "sons"
SR = 48000
RNG = np.random.default_rng(20261203)


def ruido(dur):
    return RNG.standard_normal(int(dur * SR))


def tempo(dur):
    return np.arange(int(dur * SR)) / SR


def hann(n):
    return np.sin(np.pi * np.arange(n) / max(1, n - 1)) ** 2


def banda(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo) / (0.25 * lo + 1), 0, 1) * np.clip((hi - f) / (0.25 * hi + 1), 0, 1)
    return np.fft.irfft(X * m, len(x))


def lento(n, corte):
    x = banda(RNG.standard_normal(n), 0.2, corte)
    return (x - x.min()) / (x.max() - x.min() + 1e-9)


def salvar(nome, x, pico=0.8):
    SAIDA.mkdir(exist_ok=True)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    x = x / (np.abs(x).max() + 1e-9) * pico
    with wave.open(str(SAIDA / f"{nome}.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print(nome, f"{len(x) / SR:.2f} s")


def corda(freq, dur, brilho=1.0):
    """Corda dedilhada por Karplus-Strong em blocos (linha de atraso com média móvel): soa como
    violão/viola, não como sintetizador."""
    n = int(dur * SR)
    N = max(8, int(round(SR / freq)))
    buf = banda(RNG.standard_normal(N), 80, 3800 * brilho) * 1.0
    buf = buf / (np.abs(buf).max() + 1e-9)
    saida = np.empty(n + N)
    i = 0
    amorte = 0.9955 if freq < 300 else 0.994
    while i < n:
        saida[i : i + N] = buf[: len(saida[i : i + N])]
        buf = amorte * 0.5 * (buf + np.roll(buf, -1))
        i += N
    y = saida[:n] * np.exp(-np.arange(n) / SR / 1.3)
    return y * (1 - np.exp(-np.arange(n) / SR / 0.002))


def viola(dur=40.0):
    """Viola caipira: cada nota é um par de cordas levemente desafinado (e a oitava, nas graves).
    Arpejo calmo, 84 bpm."""
    n = int(dur * SR)
    saida = np.zeros(n)
    bpm = 84
    passo = 60 / bpm / 2
    acordes = {
        "G": [98.0, 196.0, 246.94, 293.66, 392.0],
        "C": [130.81, 196.0, 261.63, 329.63, 392.0],
        "D": [146.83, 220.0, 293.66, 369.99, 440.0],
    }
    seq = ["G", "G", "C", "G", "D", "C", "G", "G"]
    padrao = [0, 1, 2, 3, 2, 1, 2, 4]  # raiz, 3ª..., como arpejo de viola
    t0, i = 0.0, 0
    while t0 < dur - 1.0:
        ac = acordes[seq[(i // 8) % len(seq)]]
        k = padrao[i % 8]
        f = ac[k] if k else ac[0]
        nota = 0.9 * corda(f, 1.6, 0.9) + 0.7 * corda(f * 1.004, 1.6, 0.9)
        if f < 200:
            nota += 0.5 * corda(f * 2, 1.6, 0.8)
        a = int(t0 * SR)
        m = min(len(nota), n - a)
        saida[a : a + m] += nota[:m] * (1.0 if i % 4 == 0 else 0.75)
        t0 += passo * (1.0 + 0.015 * np.sin(i * 0.9))
        i += 1
    saida = np.convolve(
        saida, np.exp(-np.arange(int(0.05 * SR)) / (0.012 * SR)), mode="same"
    )  # um pouco de sala
    return saida * (0.7 + 0.3 * np.clip(np.arange(n) / SR / 1.5, 0, 1))


def grilos(dur=34.0):
    n = int(dur * SR)
    saida = np.zeros((n, 2))
    for v in range(7):
        f0 = 4200 + 160 * v + 40 * RNG.random()
        taxa = 26 + 2 * v
        amp = 0.16 + 0.12 * RNG.random()
        pan = RNG.random()
        x = np.zeros(n)
        t0 = RNG.random() * 0.5
        while t0 < dur - 0.4:
            for k in range(int(4 + RNG.integers(0, 3))):
                a = int((t0 + k / taxa) * SR)
                m = int(0.011 * SR)
                if a + m < n:
                    x[a : a + m] += np.sin(2 * np.pi * f0 * np.arange(m) / SR) * hann(m)
            t0 += 0.38 + RNG.random() * 0.28
        saida[:, 0] += x * amp * np.cos(pan * np.pi / 2)
        saida[:, 1] += x * amp * np.sin(pan * np.pi / 2)
    return saida


def passo(variacao=0):
    t = tempo(0.32)
    f = 70 + 12 * variacao
    batida = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.045) * (1 - np.exp(-t / 0.004))
    terra = (
        banda(ruido(0.32), 300, 1800) * np.exp(-t / 0.07) * 0.55
        + banda(ruido(0.32), 3000, 8000) * np.exp(-t / 0.13) * 0.2
    )
    return batida + terra


def farejo():
    x = np.zeros(int(1.5 * SR))
    for t0, d in [(0.0, 0.14), (0.38, 0.14), (0.70, 0.14), (1.0, 0.42)]:
        t = tempo(d)
        env = np.minimum(t / 0.02, 1) * np.exp(-t / (d * 0.5)) * (1 + 0.4 * np.sin(2 * np.pi * 24 * t))
        s = banda(ruido(d), 900, 4500) * env + banda(ruido(d), 150, 420) * env * 0.5
        a = int(t0 * SR)
        x[a : a + len(s)] += s
    return x


def mastigar(dur=3.0):
    x = np.zeros(int(dur * SR))
    t0 = 0.0
    while t0 < dur - 0.25:
        t = tempo(0.22)
        mordida = (
            banda(ruido(0.22), 400, 2600) * np.exp(-t / 0.05)
            + np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.04) * 0.22
        )
        estalo = banda(ruido(0.22), 1800, 6000) * np.exp(-t / 0.02) * 0.9 * (0.5 + RNG.random())
        s = (mordida + estalo) * (0.7 + 0.5 * RNG.random())
        a = int(t0 * SR)
        x[a : a + len(s)] += s
        t0 += 0.24 + 0.06 * RNG.random()
    return x


def ronco(dur=6.0):
    t = tempo(dur)
    ciclo = 1.9
    fase = (t % ciclo) / ciclo
    entra = np.where(fase < 0.45, np.sin(np.pi * fase / 0.45) ** 1.5, 0)
    sai = np.where((fase >= 0.45) & (fase < 0.95), 0.8 * np.sin(np.pi * (fase - 0.45) / 0.5) ** 1.5, 0)
    serra = sum(np.sin(2 * np.pi * (58 + 6 * np.sin(t * 1.3)) * k * t) / k for k in range(1, 7)) * (
        0.55 + 0.45 * np.sin(2 * np.pi * 26 * t)
    )
    return banda(
        serra * 0.28 + banda(ruido(dur), 120, 1100) * 1.0 * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t)), 60, 1800
    ) * (entra + sai)


def bocejo():
    d = 1.5
    t = tempo(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.4
    f = 260 + 220 * np.sin(np.pi * np.clip(t / d, 0, 1)) - 60 * t / d
    fase = 2 * np.pi * np.cumsum(f) / SR
    voz = sum(np.sin(k * fase) / k for k in range(1, 6)) * 0.5 + banda(ruido(d), 500, 3000) * 0.55
    return banda(voz, 120, 3800) * env


def passos_silenciosos():
    return passo(0)


def main():
    salvar("viola", viola(), 0.7)
    salvar("grilos", grilos(), 0.7)
    salvar("passo", passo(0), 0.85)
    salvar("passo2", passo(1), 0.85)
    salvar("farejo", farejo(), 0.8)
    salvar("mastigar", mastigar(), 0.85)
    salvar("ronco", ronco(), 0.9)
    salvar("bocejo", bocejo(), 0.85)


if __name__ == "__main__":
    main()
