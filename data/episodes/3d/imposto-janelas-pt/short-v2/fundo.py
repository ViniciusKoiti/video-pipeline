"""Grava fundo.wav: a trilha 19 dB abaixo da voz, do começo ao fim da narração.

  .venv/bin/python data/episodes/3d/imposto-janelas-pt/short-v2/fundo.py

Trilha: "Jewelry Box", Tim Bluhm, Biblioteca de Áudio do YouTube (só vale no YouTube; corte para Reel sai sem
ela).
Ficha em data/music/animado/ytal-jewelry-box.json. A faixa abre com 2,37 s de silêncio: a trilha entra dali.
Mesma conta de data/episodes/3d/ilha-chuva-de-conchas-pt/short-v1/fundo.py, sem o mar.
"""

import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
TRILHA = RAIZ / "data/music/animado/ytal-jewelry-box.mp3"
ENTRADA_S = 2.37
SR = 48000


def ler(caminho: Path, inicio: float = 0.0) -> np.ndarray:
    bruto = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(inicio), "-i", str(caminho), "-ac", "1", "-ar", str(SR),
         "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(bruto, dtype=np.float32).copy()


def main() -> None:
    voz = ler(AQUI / "narracao-final.wav")
    n, dur = len(voz), len(voz) / SR
    tt = np.arange(n) / SR
    musica = ler(TRILHA, ENTRADA_S)
    musica = np.tile(musica, n // len(musica) + 1)[:n]
    ativa = voz[np.abs(voz) > 0.01]
    musica *= np.sqrt(np.mean(ativa**2)) * 10 ** (-19 / 20) / np.sqrt(np.mean(musica**2))
    musica *= np.clip(np.minimum(tt / 0.08, (dur - tt) / 0.12), 0, 1)
    sf.write(AQUI / "fundo.wav", musica.astype(np.float32), SR)
    print("fundo.wav", round(dur, 2), "s")


if __name__ == "__main__":
    main()
