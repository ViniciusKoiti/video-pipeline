"""Ajusta as pausas e acelera a narração, levando junto o tempo de cada palavra. Roda depois do voz.py.

  .venv/bin/python renders/onca-na-choca/short-v1/ritmo.py

Entrada: voz/F*-aparada.wav e tempos.json. Saída: narracao-final.wav e tempos-final.json.
"""

from __future__ import annotations

import json
import re
import subprocess
import wave
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TEMPO = 1.0  # sussurro: sem acelerar; o ritmo vem das pausas
PAUSA_MS = 170
# pausas medidas no voz/F*-aparada.wav (silencedetect): (fala, ordem do silêncio) -> ms que ficam
PAUSAS_DO_TEXTO = {
    (1, 0): 450,
    (2, 0): 500,
    (2, 1): 650,
    (2, 2): 700,
    (2, 3): 900,
    (2, 4): 600,  # o estalo cai depois da última
    (3, 0): 450,
    (3, 1): 600,
    (3, 2): 420,
    (4, 0): 500,
    (4, 1): 250,
    (4, 2): 450,
    (4, 3): 650,
    (5, 0): 550,
    (5, 1): 400,
}
COMECOS: dict[tuple[int, str], int] = {}
ABERTURA_MS = 1400  # o primeiro som é a respiração presa, sem voz
DEPOIS = {1: 350, 2: 450, 3: 700, 4: 400, 5: 2400}  # silêncio depois de cada fala (a 5 termina no preto)


def silencios(wav: Path) -> list[tuple[int, int]]:
    saida = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(wav),
            "-af",
            "silencedetect=noise=-38dB:d=0.18",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", saida)]
    fim = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", saida)]
    return [(int(a * 1000), int(b * 1000)) for a, b in zip(ini, fim, strict=False)]


def main() -> None:
    bruto = json.loads((AQUI / "tempos.json").read_text())
    cenas, blocos, inicio, params = [], [], ABERTURA_MS, None
    for cena in bruto["cenas"]:
        n = cena["n"]
        fonte = AQUI / "voz" / f"F{n}-aparada.wav"
        with wave.open(str(fonte), "rb") as w:
            params = w.getparams()
            dados = w.readframes(w.getnframes())
        passo = params.nchannels * params.sampwidth

        def byte(ms: int, params=params, passo=passo) -> int:
            return ms * params.framerate // 1000 * passo

        pausas = silencios(fonte)
        trocas = []  # (de, ate, ms de silêncio acrescentado)
        for k, (a, b) in enumerate(pausas):
            fica = PAUSAS_DO_TEXTO.get((n, k), PAUSA_MS)
            if b - a > fica:
                trocas.append((a + fica // 2, b - (fica - fica // 2), 0))
            elif (n, k) in PAUSAS_DO_TEXTO:
                trocas.append(((a + b) // 2, (a + b) // 2, fica - (b - a)))
        pos, partes = 0, []
        for a, b, mais in trocas:
            partes.append(dados[byte(pos) : byte(a)] + bytes(byte(mais)))
            pos = b
        partes.append(dados[byte(pos) :])
        ajustada = AQUI / "voz" / f"F{n}-ajustada.wav"
        with wave.open(str(ajustada), "wb") as w:
            w.setparams(params)
            w.writeframes(b"".join(partes))
        rapida = AQUI / "voz" / f"F{n}-rapida.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                str(ajustada),
                "-af",
                f"atempo={TEMPO}",
                "-c:a",
                "pcm_s16le",
                str(rapida),
            ],
            check=True,
        )
        with wave.open(str(rapida), "rb") as w:
            quadros = w.readframes(w.getnframes())
            dur = w.getnframes() * 1000 // w.getframerate()

        def novo(ms: int, trocas=trocas, inicio=inicio) -> int:
            delta = sum(mais - max(0, min(ms, b) - a) for a, b, mais in trocas if ms > a)
            return inicio + int((ms + delta) / TEMPO)

        palavras = []
        for p in cena["palavras"]:
            ini = COMECOS.get((n, p["text"]), p["start_ms"])
            for a, b in pausas:  # palavra marcada dentro de um silêncio começa no fim dele
                if a + 60 <= ini < b:
                    ini = b
            palavras.append({"text": p["text"], "start_ms": novo(ini), "end_ms": novo(max(ini, p["end_ms"]))})
        cenas.append({"n": n, "inicio": inicio, "fim": inicio + dur, "palavras": palavras})
        blocos.append(quadros + bytes(byte(DEPOIS[n])))
        inicio += dur + DEPOIS[n]
    with wave.open(str(AQUI / "narracao-final.wav"), "wb") as saida:
        saida.setparams(params)
        saida.writeframes(bytes(params.framerate * ABERTURA_MS // 1000 * params.nchannels * params.sampwidth))
        saida.writeframes(b"".join(blocos))
    (AQUI / "tempos-final.json").write_text(
        json.dumps({"total_ms": inicio, "cenas": cenas}, ensure_ascii=False, indent=1)
    )
    for c in cenas:
        print(c["n"], c["inicio"], c["fim"], " ".join(f"{p['text']}@{p['start_ms']}" for p in c["palavras"]))
    print("total_ms", inicio)


if __name__ == "__main__":
    main()
