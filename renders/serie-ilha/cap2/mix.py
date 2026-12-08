"""Linha do tempo, boca do Pescador e mixagem do capítulo 2. Depois do vozes.py; rodar com o .venv do projeto:

  .venv/bin/python renders/serie-ilha/cap2/mix.py

Saídas: tempo.json (o que o cena.js lê) e saida/mix.wav (longo seguido do fecho do Short;
`durLongo` marca o corte).
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

AQUI = Path(__file__).resolve().parent
KIT = Path("/home/viniciusk/projetos/auto-play/data/sfx/kit/sounds")
SR, FPS = 48000, 30
V = json.loads((AQUI / "voz" / "falas.json").read_text())

# começos absolutos das falas (s)
ini = {"a": 0.35}
ini["b"] = ini["a"] + V["a"]["dur_ms"] / 1000 + 0.5
ini["c"] = ini["b"] + V["b"]["dur_ms"] / 1000 + 0.6
ini["d"] = ini["c"] + V["c"]["dur_ms"] / 1000 + 0.6
dur_longo = ini["d"] + V["d"]["dur_ms"] / 1000 + 1.2
ini["f"] = dur_longo + 0.35
dur = ini["f"] + V["f"]["dur_ms"] / 1000 + 0.75

# frases (blocos de legenda): id, fala, primeira palavra, última palavra
BLOCOS = [
    ("a", "a", 0, 13),
    ("b1", "b", 0, 7),
    ("b2", "b", 8, 12),
    ("b3", "b", 13, 16),
    ("b4", "b", 17, 21),
    ("c1", "c", 0, 6),
    ("c2", "c", 7, 16),
    ("d1", "d", 0, 8),
    ("d2", "d", 9, 15),
    ("d3", "d", 16, 28),
    ("d4", "d", 29, 34),
    ("d5", "d", 35, 40),
    ("f1", "f", 0, 7),
    ("f2", "f", 8, 15),
    ("f3", "f", 16, 20),
]
falas = {}
for ident, fala, i0, i1 in BLOCOS:
    ps = V[fala]["palavras"]
    pal = [
        {
            "p": p["p"],
            "ini": round(ini[fala] + p["ini"] / 1000, 3),
            "fim": round(ini[fala] + p["fim"] / 1000, 3),
        }
        for p in ps[i0 : i1 + 1]
    ]
    ult = pal[-1]
    ult["fim"] = round(
        min(ult["fim"], ult["ini"] + 0.12 + 0.065 * len(ult["p"])), 3
    )  # a palavra não leva a pausa que vem depois
    falas[ident] = {
        "ini": pal[0]["ini"],
        "fim": pal[-1]["fim"],
        "quem": V[fala]["quem"],
        "texto": " ".join(p["p"] for p in pal),
        "palavras": pal,
    }


def w(fala, i):
    return round(ini[fala] + V[fala]["palavras"][i]["ini"] / 1000, 3)


marcas = {
    "dobroA": w("a", 7),
    "rico": w("a", 13),
    "caem": w("b", 2),
    "cem": w("b", 4),
    "duzentas": w("b", 10),
    "dobro": w("b", 14),
    "todo": w("b", 17),
    "sente": w("b", 20),
    "mudou": w("c", 5),
    "mesmos": w("c", 12),
    "dez": w("c", 13),
    "dia": w("c", 16),
    "quem": w("d", 9),
    "jantar": w("d", 13),
    "oferece": w("d", 14),
    "preco": w("d", 17),
    "dezD": w("d", 23),
    "ir": w("d", 25),
    "vinte": w("d", 28),
    "maisConcha": w("d", 29),
    "naoPesca": w("d", 31),
    "preco2": w("d", 37),
    "esticar": w("d", 40),
    "concha": w("f", 2),
    "comida": w("f", 7),
    "cofre": w("f", 12),
    "segue": w("f", 16),
}


def ler(arq: str) -> np.ndarray:
    cru = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(AQUI / arq), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(cru, dtype=np.float32).copy()


N = int(dur * SR)
mix = np.zeros(N, dtype=np.float32)
fala = np.zeros(N, dtype=np.float32)
for k in "abcdf":
    x = ler(V[k]["arquivo"])
    i = int(ini[k] * SR)
    fala[i : i + len(x)] += x[: N - i]
mix += fala

# boca da Cozinheira (falas a e f)
passo = SR // FPS
rms = np.array([np.sqrt(np.mean(fala[i : i + passo] ** 2)) for i in range(0, N, passo)])
ref = np.percentile(rms[rms > 0.005], 90)


def dentro(t):
    return any(ini[k] - 0.03 <= t <= ini[k] + V[k]["dur_ms"] / 1000 for k in "af")


boca = [round(float(min(1, v / ref)) ** 0.8, 3) if dentro(i / FPS) else 0 for i, v in enumerate(rms)]


def efeito(nome, instante, ganho):
    arq = next(KIT.rglob(f"{nome}.wav"))
    x, sr = sf.read(arq, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)
    i = int(instante * SR)
    n = min(len(x), N - i)
    if n > 0:
        mix[i : i + n] += x[:n] * ganho / max(1e-6, np.abs(x).max())


m, f = marcas, falas
# 2.1: as duas mãos cheias
efeito("money-coin-stack", 0.1, 0.16)
efeito("pop-medium-in", m["dobroA"], 0.14)
# 2.2: chuva de mais cem conchas, contador vira 200, pulos
efeito("whoosh-medium-soft", f["b1"]["ini"] - 0.22, 0.14)
efeito("money-coins-pour", m["caem"] - 0.1, 0.24)
efeito("money-coins-pour", m["cem"] + 0.7, 0.16)
efeito("shimmer-short-bright", m["duzentas"] + 0.1, 0.18)
efeito("pop-large-in", m["dobro"], 0.18)
efeito("celebration-confetti", m["sente"] - 0.5, 0.14)
for j in range(5):
    efeito("pop-small-in", m["todo"] + j * 0.12, 0.12)
# 2.3: o mar e os dez peixes
efeito("whoosh-medium-soft", f["c1"]["ini"] - 0.22, 0.14)
efeito("props-splash", m["mudou"] + 0.15, 0.14)
efeito("whoosh-fast-soft", f["c2"]["ini"] - 0.2, 0.12)
passo_peixe = (m["dez"] + 0.35 - (f["c2"]["ini"] + 0.35)) / 9
for j in range(10):
    efeito("pop-small-in", f["c2"]["ini"] + 0.35 + j * passo_peixe + 0.3, 0.16)
# 2.4: corrida à banca, ofertas, placa virando, preço esticando
efeito("whoosh-medium-soft", f["d1"]["ini"] - 0.22, 0.14)
for j in range(4):
    efeito("whoosh-fast-soft", f["d1"]["ini"] + 0.15 + j * 0.28, 0.10)
for j in range(4):
    efeito("pop-medium-in", m["quem"] + 0.1 + j * 0.42, 0.18)
efeito("whoosh-fast-soft", f["d3"]["ini"] - 0.2, 0.12)
for quando in (m["ir"], m["vinte"]):
    efeito("foley-wood-slide", quando - 0.12, 0.22)
    efeito("money-card-tap", quando + 0.1, 0.20)
efeito("whoosh-medium-soft", f["d4"]["ini"] - 0.2, 0.12)
efeito("notification-failure-knock", m["naoPesca"] + 0.1, 0.20)
efeito("whoosh-fast-soft", f["d5"]["ini"] - 0.15, 0.10)
efeito("pop-large-in", m["esticar"], 0.22)
# 2.F (só no Short): o peixe, o cofre
efeito("whoosh-medium-soft", ini["f"] - 0.3, 0.14)
efeito("props-box-open", m["cofre"] - 0.1, 0.20)
efeito("shimmer-short-sparkle", m["segue"] - 0.1, 0.12)

# mar contínuo (ruído filtrado) por baixo de tudo
rng = np.random.default_rng(7)
ruido = rng.standard_normal(N).astype(np.float32)


def passa_baixa(x, n):
    c = np.cumsum(np.concatenate([[0.0], x], dtype=np.float64))
    y = (c[n:] - c[:-n]) / n
    return np.pad(y, (0, len(x) - len(y)), mode="edge").astype(np.float32)


mar = passa_baixa(passa_baixa(ruido, 56), 24)
tt = np.arange(N) / SR
mar *= 0.6 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 4.6 - 1.2)) ** 2
mar *= 0.007 / np.sqrt(np.mean(mar**2))
borda = np.minimum(1, np.minimum(tt / 0.4, (dur - tt) / 0.6))
mix += mar * borda

(AQUI / "tempo.json").write_text(
    json.dumps(
        {
            "fps": FPS,
            "dur": round(dur, 3),
            "durLongo": round(dur_longo, 3),
            "falas": falas,
            "marcas": marcas,
            "boca": boca,
        },
        ensure_ascii=False,
    )
)
bruto = AQUI / "saida" / "mix-bruto.wav"
sf.write(bruto, mix / max(1.0, np.abs(mix).max() / 0.97), SR)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        str(bruto),
        "-af",
        "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-ar",
        "48000",
        "-ac",
        "2",
        str(AQUI / "saida" / "mix.wav"),
    ],
    check=True,
)
print("dur", round(dur, 2), "longo", round(dur_longo, 2), "frames", round(dur * FPS))
print({k: (v["ini"], v["fim"]) for k, v in falas.items()})
print(marcas)
