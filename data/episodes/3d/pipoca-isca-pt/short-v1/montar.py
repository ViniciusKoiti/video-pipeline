"""Mistura voz, efeitos e trilha e fecha o MP4 a partir dos quadros do render_gpu.py.

Uso (Python do auto-play): montar.py <pasta dos quadros> <saida.mp4>
     montar.py <pasta dos quadros> <saida.mp4> sem-musica <pronto.mp4>   copia a imagem do MP4 pronto
Som: -14 LUFS e pico -1,5 dBTP. Efeitos entram pelo ponto de impacto do sync.json/catálogo do kit.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

AQUI = Path(__file__).resolve().parent
TMP = AQUI.parents[4] / "data/cache/tmp-pipoca"
KIT = Path.home() / "projetos/auto-play/data/sfx/kit"
MUSICA = Path.home() / "projetos/auto-play/data/music"
FAIXA, INICIO, GANHO = os.environ.get("TRILHA", "hiphop/ytal-champion.mp3:17.89:-19").rsplit(":", 2)
SR = 48000


def abrir(caminho: Path, inicio: float = 0, dur: float | None = None) -> np.ndarray:
    corte = ["-ss", str(inicio)] + (["-t", str(dur)] if dur else [])
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        *corte,
        "-i",
        str(caminho),
        "-f",
        "f32le",
        "-ac",
        "2",
        "-ar",
        str(SR),
        "-",
    ]
    return np.frombuffer(subprocess.check_output(cmd), np.float32).reshape(-1, 2).copy()


def lufs(x: np.ndarray) -> tuple[float, float]:
    sf.write(TMP / "medir.wav", x, SR, subtype="FLOAT")
    r = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(TMP / "medir.wav"),
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    ).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", r)[-1])


def misturar(dur: float, com_musica: bool) -> Path:
    n = round(dur * SR)
    voz = np.zeros((n, 2), np.float32)
    v = abrir(AQUI / "narracao-final.wav")[:n]
    voz[: len(v)] = v
    voz *= 10 ** ((-16 - lufs(voz)[0]) / 20)
    sinc = dict(re.findall(r"- `([a-z0-9-]+)` [\d.]+ s, sync ([\d.]+) s", (KIT / "catalogue.md").read_text()))
    fx = np.zeros((n, 2), np.float32)
    for t, nome, db in json.loads((AQUI / "saida/eventos.json").read_text())["eventos"]:
        arq = next((KIT / "sounds").glob(nome + ".*"))
        s = abrir(arq) * 10 ** (db / 20)
        i = round((t - float(sinc.get(nome.split("/")[-1], 0))) * SR)
        s = s[max(0, -i) :]
        i = max(0, i)
        s = s[: n - i]
        fx[i : i + len(s)] += s
    mix = voz + fx
    if com_musica:
        m = abrir(MUSICA / FAIXA, float(INICIO), dur)
        m = np.pad(m, ((0, n - len(m)), (0, 0)))[:n] * 10 ** ((-16 + float(GANHO) + 3 - lufs(m)[0]) / 20)
        env = np.sqrt(np.convolve((voz**2).mean(1), np.ones(4800) / 4800, "same"))
        m *= (1 - 0.35 * np.clip(env / 0.05, 0, 1))[:, None]  # abre espaço para a voz
        m[-1200:] *= np.linspace(1, 0, 1200)[:, None]
        mix += m
    bruto, saida = TMP / "mix-bruto.wav", TMP / f"mix{'' if com_musica else '-sem'}.wav"
    ganho = 0.0
    for _ in range(4):  # ganho e limitador até chegar em -14 LUFS com o pico no teto
        sf.write(bruto, mix, SR, subtype="FLOAT")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af",
             f"volume={ganho:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,"
             f"aresample={SR}", str(saida)],
            check=True,
        )  # fmt: skip
        i, pico = lufs(sf.read(saida, dtype="float32")[0])
        ganho += -14 - i
    print("mistura:", i, "LUFS, pico", pico, "dBTP")
    return saida


def main() -> None:
    pasta, saida = TMP / sys.argv[1], AQUI / "saida" / sys.argv[2]
    n = len(list(pasta.glob("*.jpg")))
    total = json.loads((AQUI / "saida/eventos.json").read_text())["total"]
    if n != total:
        raise SystemExit(f"faltam quadros: {n} de {total}")
    som = misturar(n / 30, "sem-musica" not in sys.argv)
    if len(sys.argv) > 4:
        pronto = AQUI / "saida" / sys.argv[4]
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(pronto), "-i", str(som), "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(saida)],
            check=True,
        )  # fmt: skip
        print(saida)
        return
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", str(pasta / "%05d.jpg"), "-i",
         str(som), "-vf",
         "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
         "-c:v", "libx264", "-preset", "medium",
         "-crf", "17", "-threads", "4", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(saida)],
        check=True,
    )  # fmt: skip
    print(saida)


main()
