"""Grava uma tomada por fala, pelo adapter gratuito do projeto."""

import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from app.bootstrap.azure_speech import build_azure_speech  # noqa: E402
from app.providers.tts.base import SpeechRequest  # noqa: E402
from app.settings import load_settings  # noqa: E402

if __name__ == "__main__":
    cfg = load_settings(Path(os.environ.get("VP_SETTINGS_ROOT", HERE.parents[3])))
    tts = build_azure_speech(cfg)
    assert tts.info.usd_per_call == 0 and cfg.azure_speech.tier == "F0"
    for _, style, shot, line in csv.reader((HERE / "roteiro.tsv").open(), delimiter="\t"):
        out = HERE / "voz" / (shot + ".wav")
        if not out.exists():
            spoken = f"<{style}>{line}</{style}>" if style != "neutral" else line
            tts.synthesize_speech(SpeechRequest(spoken, out, language="pt-BR"))
            print(shot, out.stat().st_size, flush=True)
