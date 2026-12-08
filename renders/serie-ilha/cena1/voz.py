"""Voz de rascunho (Kokoro local) frase a frase, linha do tempo, boca do Pescador e mixagem.
Rodar com o .venv do projeto."""

import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

AQUI = Path(__file__).resolve().parent
KIT = Path("/home/viniciusk/projetos/auto-play/data/sfx/kit/sounds")
SR, FPS = 24000, 30
FALAS = [  # id, quem, voz, texto, pausa depois
    (
        "a",
        "PESCADOR",
        "pm_alex",
        "Como é que eu compro um sapato, se o sapateiro não quer o meu peixe?",
        0.55,
    ),
    ("n1", "", "pm_santa", "Imagine tentar viver só na troca direta:", 0.20),
    ("n2", "", "pm_santa", "você tem peixe, quer sapato,", 0.18),
    ("n3", "", "pm_santa", "mas o sapateiro quer lenha,", 0.40),
    ("n4", "", "pm_santa", "e o lenhador quer sopa.", 0.60),
    ("n5", "", "pm_santa", "Sem alguém querer exatamente o que o outro tem na hora,", 0.15),
    ("n6", "", "pm_santa", "tudo trava.", 1.60),
]
modelo = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M")
pedacos, tempos, t = [np.zeros(int(0.35 * SR))], {}, 0.35
for ident, quem, voz, texto, pausa in FALAS:
    a = np.concatenate([np.asarray(x) for _, _, x in modelo(texto, voice=voz)]).astype(np.float32)
    ativo = np.flatnonzero(np.abs(a) > 0.012)
    a = a[max(0, ativo[0] - 600) : ativo[-1] + 1400]
    a *= 0.11 / np.sqrt(np.mean(a[np.abs(a) > 0.012] ** 2))
    tempos[ident] = {"ini": round(t, 3), "fim": round(t + len(a) / SR, 3), "quem": quem, "texto": texto}
    pedacos += [a, np.zeros(int(pausa * SR))]
    t += len(a) / SR + pausa
fala = np.concatenate(pedacos).astype(np.float32)
dur = len(fala) / SR

# boca: só o Pescador fala em cena
passo = SR // FPS
rms = np.array([np.sqrt(np.mean(fala[i : i + passo] ** 2)) for i in range(0, len(fala), passo)])
ta = tempos["a"]
boca = [
    round(float(min(1, v / 0.16)) ** 0.8, 3) if ta["ini"] - 0.03 <= i / FPS <= ta["fim"] else 0
    for i, v in enumerate(rms)
]


def quando(ident, trecho):
    """Instante aproximado de um trecho dentro da frase, pela posição das letras."""
    f = tempos[ident]
    return round(f["ini"] + (f["fim"] - f["ini"]) * f["texto"].index(trecho) / len(f["texto"]), 3)


marcas = {
    "sapato": quando("a", "sapato"),
    "volta": quando("a", "se o"),
    "peixe": quando("a", "peixe"),
    "querSapato": quando("n2", "quer sapato"),
    "querLenha": quando("n3", "quer lenha"),
    "querSopa": quando("n4", "quer sopa"),
}
(AQUI / "tempo.json").write_text(
    json.dumps(
        {"fps": FPS, "dur": round(dur, 3), "falas": tempos, "marcas": marcas, "boca": boca},
        ensure_ascii=False,
    )
)

# mixagem: voz, efeitos CC0 do kit e um mar gerado aqui (ruído filtrado)
mix = fala.copy()


def efeito(nome, instante, ganho):
    arq = next(KIT.rglob(f"{nome}.wav"))
    x, sr = sf.read(arq, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)
    i = int(instante * SR)
    n = min(len(x), len(mix) - i)
    if n > 0:
        mix[i : i + n] += x[:n] * ganho / max(1e-6, np.abs(x).max())


efeito("pop-medium-in", marcas["sapato"], 0.16)
efeito("whoosh-fast-soft", tempos["n1"]["ini"] - 0.15, 0.12)
efeito("pop-medium-in", tempos["n2"]["ini"] + 0.25, 0.18)
efeito("pop-medium-in", marcas["querSapato"] + 0.1, 0.18)
efeito("notification-failure-knock", tempos["n3"]["ini"] + 0.35, 0.30)
efeito("pop-medium-in", marcas["querLenha"] + 0.15, 0.18)
efeito("whoosh-fast-soft", tempos["n4"]["ini"] - 0.15, 0.12)
efeito("pop-medium-in", marcas["querSopa"] + 0.1, 0.18)
efeito("notification-failure-pluck", tempos["n4"]["fim"] + 0.05, 0.30)
efeito("whoosh-medium-soft", tempos["n5"]["ini"] - 0.2, 0.12)
efeito("impact-heavy-firm", tempos["n6"]["ini"] + 0.05, 0.35)
efeito("notification-failure-deflate", tempos["n6"]["fim"] + 0.35, 0.18)

rng = np.random.default_rng(7)
ruido = rng.standard_normal(len(mix)).astype(np.float32)


def passa_baixa(x, n):
    c = np.cumsum(np.concatenate([[0.0], x], dtype=np.float64))
    y = (c[n:] - c[:-n]) / n
    return np.pad(y, (0, len(x) - len(y)), mode="edge").astype(np.float32)


mar = passa_baixa(passa_baixa(ruido, 28), 12)
tt = np.arange(len(mix)) / SR
mar *= (
    0.6 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 4.6 - 1.2)) ** 2
)  # onda vai e vem sem sumir entre uma e outra
mar *= 0.007 / np.sqrt(np.mean(mar**2))
borda = np.minimum(1, np.minimum(tt / 0.4, (dur - tt) / 0.6))
mix += mar * borda
sf.write(AQUI / "saida" / "mix-bruto.wav", mix / max(1.0, np.abs(mix).max() / 0.97), SR)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        str(AQUI / "saida" / "mix-bruto.wav"),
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
print(json.dumps({k: (v["ini"], v["fim"]) for k, v in tempos.items()}), round(dur, 2), marcas)
