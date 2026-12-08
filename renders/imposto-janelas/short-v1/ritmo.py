"""Aperta as pausas e acelera a narração, levando junto o tempo de cada palavra. Roda depois do voz.py.

  .venv/bin/python renders/imposto-janelas/short-v1/ritmo.py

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
PAUSA_MS = 160
# pausas que o roteiro pede: (fala, ordem da pausa na fala) -> ms que ficam
PAUSAS_DO_TEXTO = {(1, 2): 260, (7, 0): 220}
# palavras que o reconhecedor marcou fora do lugar, acertadas pelo fim do silêncio (ms dentro da fala)
ACERTOS = {(1, "E"): 2060, (1, "precisa"): 4500, (1, "sumir."): 4950, (6, "lá."): 3410}
RESPIRO_MS, CAUDA_MS = 120, 800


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
    cenas, blocos, inicio, params = [], [], 0, None
    for cena in bruto["cenas"]:
        n = cena["n"]
        fonte = AQUI / "voz" / f"F{n}-aparada.wav"
        cortes = []
        for k, (a, b) in enumerate(silencios(fonte)):
            fica = PAUSAS_DO_TEXTO.get((n, k), PAUSA_MS)
            if b - a > fica:  # tira o miolo do silêncio
                cortes.append((a + fica // 2, b - (fica - fica // 2)))
        with wave.open(str(fonte), "rb") as w:
            params = w.getparams()
            dados = w.readframes(w.getnframes())
        passo = params.nchannels * params.sampwidth
        pos, partes = 0, []
        for a, b in cortes:
            ia, ib = a * params.framerate // 1000, b * params.framerate // 1000
            partes.append(dados[pos * passo : ia * passo])
            pos = ib
        partes.append(dados[pos * passo :])
        cortada = AQUI / "voz" / f"F{n}-cortada.wav"
        with wave.open(str(cortada), "wb") as w:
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
                str(cortada),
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

        def novo(ms: int, cortes=cortes, inicio=inicio) -> int:
            tirado = sum(max(0, min(ms, b) - a) for a, b in cortes)
            return inicio + int((ms - tirado) / TEMPO)

        palavras = []
        for p in cena["palavras"]:
            rel_ini = ACERTOS.get((n, p["text"]), p["start_ms"] - cena["inicio"])
            rel_fim = max(rel_ini, p["end_ms"] - cena["inicio"])
            palavras.append({"text": p["text"], "start_ms": novo(rel_ini), "end_ms": novo(rel_fim)})
        cenas.append({"n": n, "inicio": inicio, "fim": inicio + dur, "palavras": palavras})
        silencio = RESPIRO_MS if n < len(bruto["cenas"]) else CAUDA_MS
        blocos.append(quadros + bytes(params.framerate * silencio // 1000 * passo))
        inicio += dur + silencio
    with wave.open(str(AQUI / "narracao-final.wav"), "wb") as saida:
        saida.setparams(params)
        saida.writeframes(b"".join(blocos))
    (AQUI / "tempos-final.json").write_text(
        json.dumps({"total_ms": inicio, "cenas": cenas}, ensure_ascii=False, indent=1)
    )
    for c in cenas:
        print(c["n"], c["inicio"], c["fim"], " ".join(f"{p['text']}@{p['start_ms']}" for p in c["palavras"]))
    print("total_ms", inicio)


if __name__ == "__main__":
    main()
