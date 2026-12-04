"""Voz de rascunho (Kokoro local, pm_alex) e o envelope por quadro que move a boca.
Rodar com o .venv do projeto."""

import json
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

AQUI = Path(__file__).resolve().parent
FALA = "Como é que eu compro um sapato, se o sapateiro não quer o meu peixe?"
FPS, SR, ANTES, DEPOIS = 30, 24000, 0.5, 0.9

voz = np.concatenate(
    [
        np.asarray(a)
        for _, _, a in KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M")(FALA, voice="pm_alex")
    ]
)
onda = np.concatenate([np.zeros(int(ANTES * SR)), voz, np.zeros(int(DEPOIS * SR))]).astype(np.float32)
sf.write(AQUI / "saida" / "fala.wav", onda, SR)
passo = SR // FPS
rms = np.array([np.sqrt(np.mean(onda[i : i + passo] ** 2)) for i in range(0, len(onda), passo)])
rms = np.clip(rms / np.percentile(rms[rms > 0.01], 90), 0, 1) ** 0.8
(AQUI / "envelope.json").write_text(
    json.dumps({"fps": FPS, "dur": len(onda) / SR, "boca": [round(float(x), 3) for x in rms]})
)
print(round(len(onda) / SR, 2), "s")
