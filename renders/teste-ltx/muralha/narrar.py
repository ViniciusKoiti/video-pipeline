"""Narração de rascunho do teste da muralha com o Kokoro local (pm_alex), um WAV por cena em `voz/`.

Uso (raiz do auto-play): uv run python renders/teste-ltx/muralha/narrar.py
"""

import json
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

AQUI = Path(__file__).resolve().parent
TAXA = 24000


def main() -> None:
    dados = json.loads((AQUI / "cenas.json").read_text(encoding="utf-8"))
    voz = AQUI / "voz"
    voz.mkdir(exist_ok=True)
    modelo = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M")
    total = 0.0
    for cena in dados["cenas"]:
        arquivo = voz / f"{cena['id']}.wav"
        if not arquivo.exists():
            partes = [np.asarray(r.audio) for r in modelo(cena["fala"], voice="pm_alex")]
            sf.write(arquivo, np.concatenate(partes), TAXA)
        segundos = sf.info(arquivo).duration
        total += segundos
        print(f"{cena['id']}: {segundos:.2f} s{'  PASSA DOS 9,6 s DO CLIPE' if segundos > 9.6 else ''}")
    print(f"total: {total:.1f} s")


if __name__ == "__main__":
    main()
