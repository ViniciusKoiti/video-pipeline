# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Linha do tempo (tempo.json), boca de quem fala e mixagem de um bloco. Depois do vozes.py:

.venv/bin/python renders/serie-ilha/comum/mix.py cap3 [cap4 ...]      (na raiz do auto-play)
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
KIT = RAIZ / "data/sfx/kit/sounds"
SR, FPS = 48000, 30
sys.path.insert(0, str(AQUI))
from roteiro import BLOCOS  # noqa: E402
from sons import efeitos  # noqa: E402

TEM_FECHO = ("cap3", "cap4", "cap5", "cap6")


def limpo(p):
    return re.sub(r"[^\wáéíóúâêôãõç]", "", p.lower())


def frases(palavras):
    """Divide a fala em blocos de legenda: no fim de frase e, se passar de 13 palavras, na vírgula mais ao meio."""
    grupos, atual = [], []
    for p in palavras:
        atual.append(p)
        if p["p"][-1] in ".?!:":
            grupos.append(atual)
            atual = []
    if atual:
        grupos.append(atual)

    def partir(g):
        if len(g) <= 13:
            return [g]
        virgulas = [i + 1 for i, p in enumerate(g[:-1]) if p["p"].endswith(",") and 3 <= i + 1 <= len(g) - 3]
        corte = min(virgulas, key=lambda i: abs(i - len(g) / 2)) if virgulas else len(g) // 2
        return partir(g[:corte]) + partir(g[corte:])

    return [b for g in grupos for b in partir(g)]


def ler(arq: Path) -> np.ndarray:
    cru = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(arq), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(cru, dtype=np.float32).copy()


def passa_baixa(x, n):
    c = np.cumsum(np.concatenate([[0.0], x], dtype=np.float64))
    y = (c[n:] - c[:-n]) / n
    return np.pad(y, (0, len(x) - len(y)), mode="edge").astype(np.float32)


def montar(nome):
    pasta = AQUI.parent / nome
    (pasta / "saida").mkdir(parents=True, exist_ok=True)
    V = json.loads((pasta / "voz" / "falas.json").read_text())
    spec = BLOCOS[nome]
    ini, t, dur_longo = {}, 0.0, None
    for ident, _, _, pausa, _ in spec["falas"]:
        if ident == "f" and nome in TEM_FECHO:
            dur_longo = t + 1.2
            t = dur_longo + pausa
        else:
            t += pausa
        ini[ident] = t
        t += V[ident]["dur_ms"] / 1000
    if dur_longo is None:
        dur = dur_longo = t + 1.3
    else:
        dur = t + 0.75
    N = int(dur * SR)

    falas = {}
    for ident, *_ in spec["falas"]:
        ps = V[ident]["palavras"]
        for n, g in enumerate(frases(ps)):
            pal = [
                {
                    "p": p["p"],
                    "ini": round(ini[ident] + p["ini"] / 1000, 3),
                    "fim": round(ini[ident] + p["fim"] / 1000, 3),
                }
                for p in g
            ]
            ult = pal[-1]
            ult["fim"] = round(
                min(ult["fim"], ult["ini"] + 0.12 + 0.065 * len(ult["p"])), 3
            )  # a palavra não leva a pausa que vem depois
            falas[f"{ident}{n + 1}"] = {
                "ini": pal[0]["ini"],
                "fim": pal[-1]["fim"],
                "quem": V[ident]["quem"],
                "texto": " ".join(p["p"] for p in pal),
                "palavras": pal,
            }

    marcas = {}
    for chave, (fala, palavra, qual) in spec["marcas"].items():
        achadas = [p for p in V[fala]["palavras"] if limpo(p["p"]) == limpo(palavra)]
        if len(achadas) < qual:
            raise SystemExit(f"{nome}: marca {chave} não achou {palavra!r} na fala {fala}")
        marcas[chave] = round(ini[fala] + achadas[qual - 1]["ini"] / 1000, 3)

    mix = np.zeros(N, dtype=np.float32)
    voz = np.zeros(N, dtype=np.float32)
    for ident, *_ in spec["falas"]:
        x = ler(pasta / V[ident]["arquivo"])
        i = int(ini[ident] * SR)
        voz[i : i + len(x)] += x[: N - i]
    mix += voz

    # boca: só quando um personagem fala em cena
    passo = SR // FPS
    rms = np.array([np.sqrt(np.mean(voz[i : i + passo] ** 2)) for i in range(0, N, passo)])
    ref = np.percentile(rms[rms > 0.005], 90)
    em_cena = [k for k, quem, *_ in spec["falas"] if quem]
    boca = [
        round(float(min(1, v / ref)) ** 0.8, 3)
        if any(ini[k] - 0.03 <= i / FPS <= ini[k] + V[k]["dur_ms"] / 1000 for k in em_cena)
        else 0
        for i, v in enumerate(rms)
    ]

    def somar(x, instante):
        i = max(0, int(instante * SR))
        n = min(len(x), N - i)
        if n > 0:
            mix[i : i + n] += x[:n]

    rng = np.random.default_rng(7)
    for ev in efeitos(nome, marcas, ini, dur_longo, dur):
        tipo, instante, ganho = ev[:3]
        if tipo == "@cochicho":  # várias vozes sem palavras: ruído em faixa, com sílabas sorteadas
            seg = ev[3]
            n = int(seg * SR)
            base = rng.standard_normal(n).astype(np.float32)
            faixa = passa_baixa(base, 9) - passa_baixa(base, 40)
            silabas = np.maximum(
                0, passa_baixa(passa_baixa(rng.standard_normal(n).astype(np.float32), 3600), 3600)
            )
            silabas /= silabas.max() + 1e-9
            x = faixa * silabas * np.linspace(0.15, 1, n) * np.minimum(1, np.linspace(0, seg / 0.25, n)[::-1])
            somar((x * ganho / np.abs(x).max()).astype(np.float32), instante)
        elif tipo == "@passos":  # passos na areia, cada vez mais juntos
            seg, quando = ev[3], 0.0
            while quando < seg:
                n = int(0.09 * SR)
                x = passa_baixa(rng.standard_normal(n).astype(np.float32), 18) * np.exp(-np.linspace(0, 6, n))
                somar(
                    (x * ganho / np.abs(x).max() * rng.uniform(0.6, 1)).astype(np.float32), instante + quando
                )
                quando += 0.27 - 0.17 * quando / seg + rng.uniform(-0.02, 0.02)
        else:
            arq = next(KIT.rglob(f"{tipo}.wav"))
            x, sr = sf.read(arq, dtype="float32", always_2d=True)
            x = x.mean(axis=1)
            x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)
            somar(x * ganho / max(1e-6, np.abs(x).max()), instante)

    # mar contínuo (ruído filtrado) por baixo de tudo
    ruido = np.random.default_rng(7).standard_normal(N).astype(np.float32)
    mar = passa_baixa(passa_baixa(ruido, 56), 24)
    tt = np.arange(N) / SR
    mar *= 0.6 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 4.6 - 1.2)) ** 2
    mar *= 0.007 / np.sqrt(np.mean(mar**2))
    borda = np.clip(np.minimum(tt / 0.4, (dur - tt) / 0.6), 0, 1)
    mix += mar * borda

    (pasta / "tempo.json").write_text(
        json.dumps(
            {
                "fps": FPS,
                "dur": round(dur, 3),
                "durLongo": round(dur_longo, 3),
                "ini": {k: round(v, 3) for k, v in ini.items()},
                "falas": falas,
                "marcas": marcas,
                "boca": boca,
            },
            ensure_ascii=False,
        )
    )
    bruto = pasta / "saida" / "mix-bruto.wav"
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
            str(pasta / "saida" / "mix.wav"),
        ],
        check=True,
    )
    print(
        nome,
        "dur",
        round(dur, 2),
        "longo",
        round(dur_longo, 2),
        "ini",
        {k: round(v, 2) for k, v in ini.items()},
    )


for bloco in sys.argv[1:]:
    montar(bloco)
