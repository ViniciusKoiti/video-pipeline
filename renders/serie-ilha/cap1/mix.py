"""Linha do tempo, boca do Pescador e mixagem do capítulo 1. Depois do vozes.py; rodar com o .venv do projeto:

  .venv/bin/python renders/serie-ilha/cap1/mix.py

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
ini["c"] = ini["b"] + V["b"]["dur_ms"] / 1000 + 1.9  # 1,9 s: o "tudo trava" congela e solta
ini["d"] = ini["c"] + V["c"]["dur_ms"] / 1000 + 0.7
dur_longo = ini["d"] + V["d"]["dur_ms"] / 1000 + 1.2
ini["f"] = dur_longo + 0.35
dur = ini["f"] + V["f"]["dur_ms"] / 1000 + 0.75

# frases (blocos de legenda): id, fala, primeira palavra, última palavra
BLOCOS = [
    ("n1", "b", 0, 6),
    ("n2", "b", 7, 11),
    ("n3", "b", 12, 16),
    ("n4", "b", 17, 21),
    ("n5", "b", 22, 32),
    ("n6", "b", 33, 34),
    ("a", "a", 0, 14),
    ("c1", "c", 0, 7),
    ("c2", "c", 8, 14),
    ("c3", "c", 15, 18),
    ("c4", "c", 19, 22),
    ("d1", "d", 0, 7),
    ("d2", "d", 8, 16),
    ("d3", "d", 17, 23),
    ("f1", "f", 0, 2),
    ("f2", "f", 3, 12),
    ("f3", "f", 13, 17),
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
    "sapato": w("a", 6),
    "volta": w("a", 7),
    "peixe": w("a", 14),
    "querSapato": w("b", 10),
    "querLenha": w("b", 15),
    "querSopa": w("b", 20),
    "cem": w("c", 15),
    "vinte": w("c", 19),
    "morador": w("c", 22),
    "paga": w("d", 3),
    "dez": w("d", 4),
    "sapatoD": w("d", 7),
    "sapateiro": w("d", 9),
    "mesmas": w("d", 12),
    "comprar": w("d", 15),
    "lenha": w("d", 16),
    "ilha": w("d", 19),
    "girar": w("d", 23),
    "choveram": w("f", 11),
    "conchas": w("f", 12),
    "segue": w("f", 13),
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

# boca do Pescador (falas a e f)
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
# cena 1 (os mesmos efeitos do v1, nas marcas reais)
efeito("pop-medium-in", m["sapato"], 0.16)
efeito("whoosh-fast-soft", f["n1"]["ini"] - 0.15, 0.12)
efeito("pop-medium-in", f["n2"]["ini"] + 0.25, 0.18)
efeito("pop-medium-in", m["querSapato"] + 0.1, 0.18)
efeito("notification-failure-knock", f["n3"]["ini"] + 0.35, 0.30)
efeito("pop-medium-in", m["querLenha"] + 0.15, 0.18)
efeito("whoosh-fast-soft", f["n4"]["ini"] - 0.15, 0.12)
efeito("pop-medium-in", m["querSopa"] + 0.1, 0.18)
efeito("notification-failure-pluck", f["n4"]["fim"] + 0.05, 0.30)
efeito("whoosh-medium-soft", f["n5"]["ini"] - 0.2, 0.12)
efeito("impact-heavy-firm", f["n6"]["ini"] + 0.05, 0.35)
efeito("notification-failure-deflate", f["n6"]["fim"] + 0.35, 0.18)
# 1.3: chuva de conchas, rótulo, repartição
c0 = f["c1"]["ini"] - 0.12
efeito("whoosh-medium-soft", c0 - 0.1, 0.14)
efeito("money-coins-pour", m["cem"] - 0.1, 0.22)
efeito("shimmer-short-bright", m["cem"] + 0.35, 0.16)
for j in range(5):
    efeito("money-coin-drop", m["vinte"] + 0.35 + j * 0.2, 0.14)
    efeito("pop-small-in", m["vinte"] + 0.6 + j * 0.2, 0.10)
# 1.4: pagamento, sandália, conchas para a lenha, lenha, fogueira, giro
d0 = f["d1"]["ini"] - 0.12
efeito("whoosh-medium-soft", d0 - 0.1, 0.14)
for j in range(3):
    efeito("money-coin-drop", m["dez"] + 0.1 + j * 0.16, 0.18)
efeito("pop-medium-in", m["sapatoD"] + 0.55, 0.20)
efeito("whoosh-fast-soft", f["d2"]["ini"] - 0.22, 0.12)
for j in range(3):
    efeito("money-coin-drop", m["mesmas"] + 0.2 + j * 0.16, 0.18)
efeito("foley-wood-touch", m["comprar"] + 0.45, 0.22)
efeito("foley-wood-slide", m["lenha"] + 0.5, 0.18)
efeito("pop-large-in", m["lenha"] + 0.95, 0.20)
efeito("whoosh-medium-soft", f["d3"]["ini"] - 0.2, 0.12)
efeito("shimmer-medium-bright", m["girar"] - 0.3, 0.20)
for j in range(4):
    efeito("money-coin-spin", m["ilha"] + 0.25 + j * 0.45, 0.10)
# 1.F (só no Short): corte, chuva de conchas
efeito("whoosh-medium-soft", ini["f"] - 0.3, 0.14)
efeito("money-coins-pour", m["choveram"] - 0.15, 0.20)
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
