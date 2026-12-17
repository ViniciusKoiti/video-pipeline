"""Fala do piloto: recorta uma frase pronta do Short do rodízio (voz e tempos já existentes, sem gerar voz
nova) e a põe no tempo da cena de 8 s. Depois gera a trilha de visemas com o módulo pt-BR do TalkingHead
(visemas.js).

Uso, na raiz do auto-play:
  python3 data/episodes/3d/piloto-riggado/short-v1/preparar.py [pasta-do-rodizio-short-v1]

Grava, nesta pasta (fora do Git): fala.wav (8 s, a frase entra em INICIO), tempos-fala.json e visemas.json.
"""

from __future__ import annotations

import array
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
ORIGEM = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "data/episodes/3d/rodizio-short-pt/short-v1"
CENA_ORIGEM = 2  # "O cliente paga um preço fixo, e come o quanto aguenta."
INICIO = 3.4  # segundo da cena em que a primeira palavra começa
TOTAL = 8.0
# início real da palavra: primeiro trecho de 10 ms acima disso (o Whisper cola a pausa na palavra seguinte)
LIMIAR_DB = -38.0
FOLGA = (0.25, 0.2)  # respiro antes e depois da frase (a próxima palavra do rodízio começa 238 ms depois)


def ajustar_inicios(palavras: list[dict], wav: Path) -> None:
    """Empurra o início de cada palavra para onde a voz começa (a pausa depois de "fixo," caía no "e")."""
    with wave.open(str(wav)) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        amostras = array.array("h", w.readframes(w.getnframes()))[::ch]
    janela = sr // 100

    def db(i: int) -> float:
        trecho = amostras[i * janela:(i + 1) * janela]
        return 20 * math.log10(math.sqrt(sum(x * x for x in trecho) / max(1, len(trecho))) / 32768 + 1e-9)

    for p in palavras:
        ini, fim = p["start_ms"] // 10, max(p["start_ms"] // 10, (p["end_ms"] - 60) // 10)
        achado = next((i for i in range(ini, fim) if db(i) > LIMIAR_DB), ini)
        if achado != ini:
            p["start_ms_whisper"] = p["start_ms"]
            p["start_ms"] = achado * 10


def main() -> None:
    tempos = json.loads((ORIGEM / "tempos-final.json").read_text())
    cena = tempos["cenas"][CENA_ORIGEM - 1]
    p0, p1 = cena["palavras"][0]["start_ms"] / 1000, cena["palavras"][-1]["end_ms"] / 1000
    desloc = INICIO - p0
    palavras = [{"text": p["text"], "start_ms": round(p["start_ms"] + desloc * 1000),
                 "end_ms": round(p["end_ms"] + desloc * 1000)} for p in cena["palavras"]]
    novo = {"total_ms": int(TOTAL * 1000), "origem": f"{ORIGEM.name}/tempos-final.json, cena {CENA_ORIGEM}",
            "cenas": [{"n": 1, "inicio": palavras[0]["start_ms"], "fim": palavras[-1]["end_ms"],
                       "palavras": palavras}]}
    (AQUI / "tempos-fala.json").write_text(json.dumps(novo, ensure_ascii=False, indent=1))
    a, b = p0 - FOLGA[0], p1 + FOLGA[1]
    atraso = int((INICIO - FOLGA[0]) * 1000)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(ORIGEM / "narracao-final.wav"), "-af",
         f"atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,areverse,afade=t=in:d=0.08,areverse,"
         f"adelay={atraso}|{atraso},apad=whole_dur={TOTAL}", str(AQUI / "fala.wav")],
        check=True,
    )
    ajustar_inicios(palavras, AQUI / "fala.wav")
    (AQUI / "tempos-fala.json").write_text(json.dumps(novo, ensure_ascii=False, indent=1))
    subprocess.run(["node", "visemas.js", "tempos-fala.json", "visemas.json"], cwd=AQUI, check=True)
    print(" ".join(p["text"] for p in palavras), f"| {palavras[0]['start_ms']}–{palavras[-1]['end_ms']} ms")


if __name__ == "__main__":
    main()
