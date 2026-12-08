"""Palavras com tempo da voz de cada cena, pelo Whisper local (sem rede), para a boca da capivara.

A boca do kit 0.17.0 segue o texto de cada trecho de `speech`; o trecho mais curto que sincroniza bem é uma
palavra, com o tempo da voz. Este script ouve o WAV com pausas (`voice/paced`, o mesmo que o vídeo usa) e
grava `palavras/<wav>.json` com [texto, início, fim] em segundos. O nome do arquivo segue o WAV: voz nova,
arquivo novo. Rodar da raiz do repositório:

    HF_HUB_OFFLINE=1 uv run --no-sync python data/episodes/banco-digital-dinheiro-pt/kit/palavras.py S01 S02 ...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from app.providers.alignment.whisper_local import WhisperLocalWordAligner  # noqa: E402


def latest_wav(scene_id: str) -> Path:
    wavs = sorted((EPISODE / "voice/paced").glob(f"{scene_id}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)
    return wavs[-1]


def main(scene_ids: list[str]) -> int:
    out_dir = HERE / "palavras"
    out_dir.mkdir(exist_ok=True)
    aligner = WhisperLocalWordAligner(model="openai/whisper-small")
    for scene_id in scene_ids:
        wav = latest_wav(scene_id)
        target = out_dir / f"{wav.stem}.json"
        if target.exists():
            print(f"{scene_id}: já ouvida ({target.name})")
            continue
        words = aligner.recognize_words(wav, "pt-BR")
        rows = [[w.text, round(w.start_ms / 1000, 3), round(w.end_ms / 1000, 3)] for w in words]
        target.write_text(json.dumps({"scene": scene_id, "wav": wav.name, "words": rows}, ensure_ascii=False, indent=1) + "\n")
        print(f"{scene_id}: {len(rows)} palavras -> {target.name}: {' '.join(r[0] for r in rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
