"""Emenda os trechos renderizados do cem-reais-dinheiro-pt num vídeo só, com a voz inteira.

Lê `lotes/<lote>/planos.json` e o MP4 de cada lote (mudo, de `out/production/<execução>/video.mp4`, pelo
`render.json`), confere que as cenas, juntas, são as do roteiro na ordem, emenda os vídeos sem recodificar e põe a
voz das 66 cenas por cima. Rodar da raiz do repositório:

    python3 -I data/episodes/cem-reais-dinheiro-pt/kit/emendar.py abertura regua meio antes-moedas colunas inflacao fecho
"""

from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
OUT = HERE / "lotes" / "episodio"


def main(lotes: list[str]) -> int:
    order = [s["id"] for s in json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]]
    scenes, videos = [], []
    for lote in lotes:
        plan = json.loads((HERE / "lotes" / lote / "planos.json").read_text(encoding="utf-8"))
        scenes += [sid for t in plan["trechos"] for sid in t["cenas"]]
        run = json.loads((HERE / "lotes" / lote / "render.json").read_text(encoding="utf-8"))
        videos.append(Path(run["directory"]) / "video.mp4")
    if scenes != order:
        missing = [s for s in order if s not in scenes]
        raise SystemExit(f"os lotes não cobrem o roteiro na ordem; faltam {missing}, sobram {[s for s in scenes if s not in order]}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "lista.txt").write_text("".join(f"file '{v}'\n" for v in videos), encoding="utf-8")
    frames, params = [], None
    for sid in order:
        wav = sorted((EPISODE / "voice").glob(f"{sid}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)[-1]
        with wave.open(str(wav), "rb") as audio:
            params = params or audio.getparams()
            frames.append(audio.readframes(audio.getnframes()))
    with wave.open(str(OUT / "voz.wav"), "wb") as out:
        out.setparams(params)
        for chunk in frames:
            out.writeframes(chunk)
    target = OUT / "cem-reais-quadro-com-voz.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "lista.txt"),
                    "-i", str(OUT / "voz.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", str(target)], check=True)
    print(f"{len(order)} cenas, {len(lotes)} lotes -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
