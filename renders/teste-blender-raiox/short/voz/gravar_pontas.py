"""Abertura (f0) e fecho (f5) do Short, no Caio (Azure), com o mesmo ajuste de ritmo do miolo.

Pedido do dono em 2026-12-08."""

import json
import subprocess
from pathlib import Path

from app.bootstrap import build_azure_speech
from app.providers.tts.base import SpeechRequest
from app.settings import load_settings

AQUI = Path(__file__).resolve().parent
FALAS = {
    "f0": "Deitou, e o corpo continua ligado? Faz isso comigo.",
    "f5": "No canal tem o método inteiro, e o que a pesquisa diz dele. Vem ver.",
}
RITMO = (
    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03:stop_periods=-1:stop_duration=0.22:"
    "stop_threshold=-38dB:stop_silence=0.22,atempo=1.12"
)
voz = build_azure_speech(load_settings(Path(".")))
todas = json.loads((AQUI / "falas.json").read_text())
for k, texto in FALAS.items():
    bruto = AQUI / f"{k}.wav"
    if not bruto.exists():
        voz.synthesize_speech(SpeechRequest(text=texto, out_path=bruto, language="pt-BR"))
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(bruto),
            "-af",
            RITMO,
            str(AQUI / "ritmo" / f"{k}.wav"),
        ],
        check=True,
    )
    todas[k] = texto
(AQUI / "falas.json").write_text(json.dumps(dict(sorted(todas.items())), ensure_ascii=False, indent=1) + "\n")
