"""Mede a entonação de uma voz: variação de altura (F0) por frase e a inclinação do fim.

Usa os intervalos do `tempos.json`, iguais para todas as vozes. Interrogação com fim subindo e variação maior
que a da voz anterior indicam mais entonação. Estimativa por autocorrelação, sem ouvido.
"""

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
RATE = 24000
JANELA = int(0.04 * RATE)
PASSO = int(0.01 * RATE)
LAG_MIN, LAG_MAX = int(RATE / 400), int(RATE / 70)


def altura(x):
    """F0 em Hz por quadro de 10 ms, NaN onde não há voz."""
    out = np.full(max(0, (len(x) - JANELA - LAG_MAX) // PASSO), np.nan)
    for k in range(len(out)):
        s0 = k * PASSO
        quadro = x[s0 : s0 + JANELA + LAG_MAX]
        s = quadro[:JANELA]
        if np.sqrt(np.mean(s**2)) < 0.01:
            continue
        s = s - s.mean()
        n = 2 * len(quadro)
        espectro = np.fft.rfft(quadro - quadro.mean(), n)
        r = np.fft.irfft(np.abs(espectro) ** 2, n)[: LAG_MAX + 1]
        if r[0] <= 0:
            continue
        r = r / r[0]
        lag = LAG_MIN + int(np.argmax(r[LAG_MIN : LAG_MAX + 1]))
        if r[lag] > 0.5:
            out[k] = RATE / lag
    return out


def medir(caminho, saida=False):
    x, sr = sf.read(caminho, dtype="float32")
    x = x if x.ndim == 1 else x.mean(axis=1)
    if saida:  # voz no tempo de saída (v5): frases em segundos do vídeo, como ritmo.json
        frases = json.loads((HERE / "ritmo.json").read_text())["frases_saida"]
        tempos = [{"text": t, "start": a, "end": b} for t, a, b in frases]
    else:
        tempos = json.loads((HERE / "tempos.json").read_text())
    linhas = []
    for t in tempos:
        a, b = round(t["start"] * RATE), round(t["end"] * RATE)
        f0 = altura(x[a:b])
        ok = np.where(~np.isnan(f0))[0]
        if len(ok) < 8:
            continue
        st = 12 * np.log2(f0[ok] / np.median(f0[ok]))
        cauda = slice(len(ok) // 2, None)
        tempo = ok[cauda] * 0.01
        inclinacao = float(np.polyfit(tempo, st[cauda], 1)[0]) if len(tempo) > 2 else 0.0
        linhas.append({"texto": t["text"], "faixa_st": float(np.percentile(st, 90) - np.percentile(st, 10)),
                       "inclinacao_fim": inclinacao, "f0_mediana": float(np.median(f0[ok]))})
    perg = [linha for linha in linhas if linha["texto"].endswith("?")]
    afir = [linha for linha in linhas if linha["texto"].endswith(".")]
    resumo = {
        "frases": len(linhas),
        "faixa_media_st": round(float(np.mean([linha["faixa_st"] for linha in linhas])), 2),
        "f0_mediana_hz": round(float(np.median([linha["f0_mediana"] for linha in linhas])), 1),
        "interrogacoes": len(perg),
        "interrogacoes_fim_subindo": sum(linha["inclinacao_fim"] > 0 for linha in perg),
        "inclinacao_fim_interrogacao_st_s": (
            round(float(np.median([linha["inclinacao_fim"] for linha in perg])), 2) if perg else None
        ),
        "inclinacao_fim_afirmacao_st_s": (
            round(float(np.median([linha["inclinacao_fim"] for linha in afir])), 2) if afir else None
        ),
    }
    return resumo, linhas


if __name__ == "__main__":
    resumo, linhas = medir(HERE / sys.argv[1], saida="--saida" in sys.argv)
    print(json.dumps(resumo, ensure_ascii=False, indent=1))
    if "--detalhe" in sys.argv:
        for linha in linhas:
            print(round(linha["faixa_st"], 1), round(linha["inclinacao_fim"], 1), round(linha["f0_mediana"]),
                  linha["texto"])
