"""Tempo de cada palavra do roteiro nas seis falas (Whisper local), para a legenda em blocos."""

import json
import subprocess
from pathlib import Path

from app.bootstrap import build_context
from app.media.word_captions import match_words, script_words

AQUI = Path(__file__).resolve().parent
VOZ = AQUI.parent / "voz"
falas = json.loads((VOZ / "falas.json").read_text())
ouvinte = build_context(Path(".")).speech_checker
saida = {}
for k in sorted(falas):
    wav16 = AQUI / f"{k}-16k.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(VOZ / "ritmo" / f"{k}.wav"),
            "-ac",
            "1",
            "-ar",
            "16000",
            str(wav16),
        ],
        check=True,
    )
    ouvidas = ouvinte.recognize_words(wav16, "pt-BR")
    pal = match_words(script_words(falas[k]), ouvidas, max(p.end_ms for p in ouvidas))
    saida[k] = {
        "ouvido": " ".join(p.text for p in ouvidas),
        "palavras": [
            {"text": p.text, "start_ms": p.start_ms, "end_ms": p.end_ms, "casou": p.matched} for p in pal
        ],
    }
    print(k, "|", saida[k]["ouvido"], "| sem casar:", [p.text for p in pal if not p.matched])
(AQUI / "tempos.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n")
