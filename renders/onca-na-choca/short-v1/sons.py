"""Efeitos sintéticos que o SFX Kit não tem (respiração, capim, grilos, passos, farejo, batimento, rosnado,
estalo de osso). Ativo `Original`: gerado por este script (ruído filtrado, senos e envelopes), sem amostra
de terceiros.

  .venv/bin/python renders/onca-na-choca/short-v1/sons.py

Saída: sons/*.wav (48 kHz, estéreo). Idempotente (semente fixa); apaga nada. Os tempos dos passos vêm de
tempos-final.json e do PASSEIO do cena.js (60° → 300° ao redor da choça).
"""

from __future__ import annotations

import json
import re
import unicodedata
import wave
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / "sons"
SR = 48000
PASSEIO = (60.0, 300.0)  # graus; o mesmo de cena.js
RNG = np.random.default_rng(20261203)


def ruido(dur: float) -> np.ndarray:
    return RNG.standard_normal(int(dur * SR))


def banda(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Passa-banda por FFT com bordas suaves."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo) / (0.25 * lo + 1), 0, 1) * np.clip((hi - f) / (0.25 * hi + 1), 0, 1)
    return np.fft.irfft(X * m, len(x))


def tempo(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def hann(n: int) -> np.ndarray:
    return np.sin(np.pi * np.arange(n) / max(1, n - 1)) ** 2


def suave_lento(n: int, corte: float) -> np.ndarray:
    """Ruído de baixa frequência entre 0 e 1 (modulação orgânica)."""
    x = banda(RNG.standard_normal(n), 0.2, corte)
    x = (x - x.min()) / (x.max() - x.min() + 1e-9)
    return x


def salvar(nome: str, x: np.ndarray, pico: float = 0.8) -> None:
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


def respira() -> np.ndarray:
    n = int(2.4 * SR)
    x = np.zeros(n)
    t = tempo(2.4)
    ins = banda(ruido(2.4), 350, 3200) * np.where(t < 1.0, np.sin(np.pi * t.clip(0, 1.0)) ** 2, 0) * 0.75
    exa = (
        banda(ruido(2.4), 250, 2200)
        * np.where((t >= 1.15) & (t < 2.3), np.sin(np.pi * (t - 1.15).clip(0, 1.15) / 1.15) ** 2, 0)
        * 0.55
    )
    return x + ins + exa


def inspira() -> np.ndarray:
    t = tempo(0.6)
    env = np.where(t < 0.45, (t / 0.45) ** 2, np.exp(-(t - 0.45) / 0.02))
    return banda(ruido(0.6), 500, 3500) * env


def capim(dur: float, grave: float, pico_em: float, flutua: float = 12) -> np.ndarray:
    t = tempo(dur)
    env = (
        np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
        if pico_em == 0.5
        else (np.clip(t / (dur * pico_em), 0, 1) ** 1.5)
        * np.exp(-np.clip(t - dur * pico_em, 0, None) / (dur * 0.25))
    )
    mod = 0.6 + 0.4 * suave_lento(len(t), flutua)
    return (banda(ruido(dur), 2500, 9500) * 0.8 + banda(ruido(dur), 140, 600) * grave) * env * mod


def capim_longo() -> np.ndarray:
    t = tempo(4.0)
    return banda(ruido(4.0), 1800, 7000) * (0.45 + 0.55 * suave_lento(len(t), 5)) * np.clip(t / 0.5, 0, 1)


def grilos() -> np.ndarray:
    dur = 16.0
    n = int(dur * SR)
    saida = np.zeros((n, 2))
    for v in range(6):
        f0 = 4200 + 160 * v + 40 * RNG.random()
        taxa = 26 + 2 * v
        amp = 0.18 + 0.12 * RNG.random()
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


def estalo_osso() -> np.ndarray:
    t = tempo(0.7)
    estala = banda(ruido(0.7), 600, 9000) * np.exp(-t / 0.010)
    corpo = np.sin(2 * np.pi * 175 * t) * np.exp(-t / 0.05)
    madeira = banda(ruido(0.7), 150, 900) * np.exp(-t / 0.09) * 0.6
    segundo = np.roll(banda(ruido(0.7), 800, 8000) * np.exp(-t / 0.008), int(0.09 * SR)) * 0.5
    return estala * 1.1 + corpo * 0.9 + madeira + segundo


def passo(dur: float = 0.4) -> np.ndarray:
    t = tempo(dur)
    thud = np.sin(2 * np.pi * 62 * t) * np.exp(-t / 0.05) * (1 - np.exp(-t / 0.004))
    capim_ = (
        banda(ruido(dur), 300, 1800) * np.exp(-t / 0.06) * 0.5
        + banda(ruido(dur), 3000, 8000) * np.exp(-t / 0.12) * 0.22
    )
    return thud + capim_


def passos(de: float, ate: float) -> np.ndarray:
    dur = ate - de
    n = int(dur * SR)
    saida = np.zeros((n, 2))
    p = passo()
    k, t0 = 0, 0.0
    while t0 < dur - 0.3:
        frac = t0 / dur
        fi = np.deg2rad(PASSEIO[0] + (PASSEIO[1] - PASSEIO[0]) * frac)
        pan = np.sin(fi)  # +1 direita, -1 esquerda, 0 atrás (o ouvinte olha para -Z)
        th = (pan + 1) * np.pi / 4
        a = int(t0 * SR)
        peso = 0.85 + 0.15 * (k % 2)
        m = min(len(p), n - a)
        saida[a : a + m, 0] += p[:m] * np.cos(th) * peso
        saida[a : a + m, 1] += p[:m] * np.sin(th) * peso
        t0 += 0.75
        k += 1
    return saida


def batimento() -> np.ndarray:
    dur = 9.0
    n = int(dur * SR)
    x = np.zeros(n)

    def tum(f: float, d: float) -> np.ndarray:
        t = tempo(d)
        return (
            (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t))
            * np.exp(-t / 0.07)
            * (1 - np.exp(-t / 0.005))
        )

    lub, dub = tum(55, 0.35), tum(48, 0.35) * 0.7
    t0 = 0.0
    while t0 < dur - 0.4:
        bpm = 64 + 64 * (t0 / dur) ** 1.3
        a = int(t0 * SR)
        x[a : a + len(lub)] += lub
        b = a + int(0.17 * SR)
        x[b : b + len(dub)] += dub
        t0 += 60 / bpm
    return x[:n]


def farejo() -> np.ndarray:
    dur = 1.5
    x = np.zeros(int(dur * SR))
    for t0, d in [(0.0, 0.14), (0.38, 0.14), (0.70, 0.14), (1.0, 0.42)]:
        t = tempo(d)
        env = np.minimum(t / 0.02, 1) * np.exp(-t / (d * 0.5)) * (1 + 0.4 * np.sin(2 * np.pi * 24 * t))
        s = banda(ruido(d), 900, 4500) * env + banda(ruido(d), 150, 420) * env * 0.5
        a = int(t0 * SR)
        x[a : a + len(s)] += s
    return x


def range_palha() -> np.ndarray:
    dur = 1.7
    t = tempo(dur)
    pulsos = (np.sin(2 * np.pi * (22 + 6 * suave_lento(len(t), 3)) * t) > 0.2).astype(float)
    pulsos = np.convolve(pulsos, np.ones(120) / 120, mode="same")
    corpo = banda(ruido(dur), 380, 1900) * pulsos * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    estalos = np.zeros_like(t)
    for q in RNG.random(6) * (dur - 0.2):
        a = int(q * SR)
        estalos[a : a + 300] += RNG.standard_normal(300) * np.exp(-np.arange(300) / 60)
    return corpo + banda(estalos, 500, 5000) * 0.8


def rosnado() -> np.ndarray:
    dur = 3.5
    t = tempo(dur)
    f0 = 62 - 12 * t / dur
    fase = 2 * np.pi * np.cumsum(f0) / SR
    serra = sum(np.sin(k * fase) / k for k in range(1, 9))
    am = 0.55 + 0.45 * np.sin(2 * np.pi * 22 * t + 0.6 * np.sin(2 * np.pi * 3 * t))
    voz = serra * am
    ar = banda(ruido(dur), 140, 800) * am * 0.8
    env = np.minimum(t / 0.5, 1) * np.exp(-np.clip(t - 1.8, 0, None) / 1.0)
    return banda(voz + ar, 40, 1600) * env


def main() -> None:
    salvar("respira", respira())
    salvar("inspira", inspira())
    salvar("capim-passa", capim(2.8, 0.35, 0.5, 6))
    salvar("capim-curto", capim(0.9, 0.2, 0.5, 14))
    salvar("capim-rabo", capim(0.9, 0.3, 0.12, 20))
    salvar("capim-longo", capim_longo())
    salvar("grilos", grilos(), 0.7)
    salvar("estalo-osso", estalo_osso(), 0.9)
    tempos = json.loads((AQUI / "tempos-final.json").read_text())
    c4 = tempos["cenas"][3]

    def norm(s: str) -> str:
        return re.sub(
            r"[^a-z0-9]",
            "",
            "".join(ch for ch in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(ch) != "Mn"),
        )

    t_saiu = next(p["start_ms"] for p in c4["palavras"] if norm(p["text"]) == "saiu") / 1000
    salvar("passos", passos(t_saiu, c4["fim"] / 1000 + 0.4), 0.85)
    salvar("batimento", batimento(), 0.9)
    salvar("farejo", farejo())
    salvar("range-palha", range_palha())
    salvar("rosnado", rosnado(), 0.9)


if __name__ == "__main__":
    main()
