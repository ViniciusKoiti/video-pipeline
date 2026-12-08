"""As falas novas dos Shorts cortados do cem-reais-dinheiro-pt: a pergunta da capivara na abertura e o fecho chamando
para o canal (regra do dono de 2026-11-09; CLAUDE.md §4), na voz do longo (Azure, pt-BR-AntonioNeural, velocidade
1,05). Chama o adaptador de produção direto, com a voz e a velocidade do Antonio, sem trocar o `providers.toml` (que
aponta para o Caio). Grava `data/episodes/<short>/voice/<fala>.wav` e `falas.json` com o texto. Rodar da raiz:

    uv run --no-sync python data/episodes/cem-reais-dinheiro-pt/kit/falas_shorts.py
"""

from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from app.providers.tts.azure_speech import AzureSpeechTTS  # noqa: E402
from app.providers.tts.models.speech_request import SpeechRequest  # noqa: E402
from app.settings import load_settings  # noqa: E402

VOZ, VELOCIDADE = "pt-BR-AntonioNeural", 1.05
FALAS = {
    "cem-reais-short-cesta-pt": {
        "abertura": "Quanto pão dá para comprar com cem reais?",
        "fecho": "Por que hoje compram tão pouco, eu mostro no vídeo completo, lá no canal.",
    },
    "cem-reais-short-moedas-pt": {
        "abertura": "Quantas vezes o Brasil trocou de moeda?",
        "fecho": "E o que aconteceu com os preços depois do real está no vídeo completo, no canal.",
    },
    "cem-reais-short-nota-pt": {
        "abertura": "Cem reais guardados desde 1994 valem quanto hoje?",
        "fecho": "E por que isso pesa mais em quem tem menos está no vídeo completo, no canal.",
    },
}


def main() -> int:
    settings = load_settings(ROOT)
    azure, key = settings.azure_speech, settings.secrets.azure_speech_key
    if key is None:
        raise SystemExit("AZURE_SPEECH_KEY ausente no .env")
    tts = AzureSpeechTTS(key.get_secret_value(), azure.region, voices={"pt-BR": VOZ}, output_format=azure.output_format,
                         rate=VELOCIDADE, pause_ms=azure.pause_ms, requests_per_minute=azure.requests_per_minute,
                         tier=azure.tier)
    for short, falas in FALAS.items():
        pasta = ROOT / "data" / "episodes" / short / "voice"
        pasta.mkdir(parents=True, exist_ok=True)
        registro = {}
        for nome, texto in falas.items():
            destino = pasta / f"{nome}.wav"
            tts.synthesize_speech(SpeechRequest(text=texto, out_path=destino, language="pt-BR", voice=VOZ))
            with wave.open(str(destino), "rb") as audio:
                segundos = audio.getnframes() / audio.getframerate()
            registro[nome] = {"texto": texto, "arquivo": f"voice/{nome}.wav", "segundos": round(segundos, 3),
                              "voz": VOZ, "velocidade": VELOCIDADE}
            print(f"{short} {nome}: {segundos:.2f} s")
        (pasta.parent / "falas.json").write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
