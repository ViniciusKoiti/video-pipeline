"""Grava fundo.wav: a trilha da série da ilha 19 dB abaixo da voz, mais o mar baixo.

Mesma conta de renders/serie-ilha/shorts/fazer.py.

  .venv/bin/python data/episodes/3d/ilha-chuva-de-conchas-pt/short-v1/fundo.py
Trilha: "Happy Tails", Biblioteca de Áudio do YouTube (só vale no YouTube).
Ficha em data/music/animado/ytal-happy-tails.json.
"""

import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
TRILHA = RAIZ / "data/music/animado/ytal-happy-tails.mp3"
SR = 48000


def ler(caminho: Path) -> np.ndarray:
    bruto = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(caminho), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(bruto, dtype=np.float32).copy()


def passa_baixa(x: np.ndarray, n: int) -> np.ndarray:
    return np.convolve(x, np.ones(n, dtype=np.float32) / n, mode="same")


def main() -> None:
    voz = ler(AQUI / "narracao-final.wav")
    n, dur = len(voz), len(voz) / SR
    tt = np.arange(n) / SR
    mar = passa_baixa(passa_baixa(np.random.default_rng(7).standard_normal(n).astype(np.float32), 56), 24)
    mar *= 0.6 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 4.6 - 1.2)) ** 2
    mar *= 0.005 / np.sqrt(np.mean(mar**2))
    mar *= np.clip(np.minimum(tt / 0.3, (dur - tt) / 0.3), 0, 1)
    musica = ler(TRILHA)
    musica = np.tile(musica, n // len(musica) + 1)[:n]
    ativa = voz[np.abs(voz) > 0.01]
    musica *= np.sqrt(np.mean(ativa**2)) * 10 ** (-19 / 20) / np.sqrt(np.mean(musica**2))
    musica *= np.clip(np.minimum(tt / 0.15, (dur - tt) / 0.35), 0, 1)
    sf.write(AQUI / "fundo.wav", (mar + musica).astype(np.float32), SR)
    print("fundo.wav", round(dur, 2), "s")


if __name__ == "__main__":
    main()
