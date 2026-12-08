"""Ajusta as pausas e acelera a narração, levando junto o tempo de cada palavra. Roda depois do voz.py.

  .venv/bin/python renders/banco-vila-paes/short-v1/ritmo.py

Entrada: voz/F*-aparada.wav e tempos.json. Saída: narracao-final.wav e tempos-final.json.
"""

from __future__ import annotations

import json
import re
import subprocess
import wave
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TEMPO = 1.10
PAUSA_MS = 170
# pausas pedidas pelo roteiro: (fala, ordem da pausa na fala) -> ms que ficam (antes de acelerar)
PAUSAS_DO_TEXTO = {
    (2, 0): 330,
    (3, 0): 240,
    (3, 1): 280,
    (4, 1): 100,
    (5, 0): 990,  # "Volta." mais o rebobinar
    (5, 3): 250,
    (6, 0): 250,
    (6, 1): 230,
}
ABERTURA_MS = 400  # a pancada do carimbo vem antes da voz
DEPOIS = {1: 150, 2: 180, 3: 180, 4: 620, 5: 180, 6: 250, 7: 1500}  # silêncio depois de cada fala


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
            ini = p["start_ms"]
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
