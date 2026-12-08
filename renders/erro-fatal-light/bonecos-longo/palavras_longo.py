"""Tempos de cada palavra da narração do longo, pelo Whisper local (ADR 062), para as deixas dos bonecos.
Sem rede.

Usa o WAV que o `vp voice --conferir` registrou por cena (`voice/conferencia.json`) e soma as durações reais
(ffprobe) para pôr cada palavra no tempo do vídeo, como o render faz.
Uso (raiz do projeto):
  HF_HUB_OFFLINE=1 uv run --no-sync python renders/erro-fatal-light/bonecos-longo/palavras_longo.py \
    erro-fatal-light
Grava data/episodes/<id>/palavras.words.json ([{from, to, text}] em segundos do vídeo) e cenas.words.json
(início e fim de cada cena).
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from app.providers.alignment.whisper_local import WhisperLocalWordAligner  # noqa: E402


def _duration(wav: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(out.stdout)


def main(episode: str) -> int:
    base = ROOT / "data/episodes" / episode
    report = json.loads((base / "voice/conferencia.json").read_text(encoding="utf-8"))
    aligner = WhisperLocalWordAligner(model="openai/whisper-small", num_threads=4)
    words, scenes, start = [], [], 0.0
    for scene in report["scenes"]:
        wav = base / scene["wav"]
        length = _duration(wav)
        for w in aligner.recognize_words(wav, "pt-BR"):
            words.append(
                {
                    "from": round(start + w.start_ms / 1000, 3),
                    "to": round(start + w.end_ms / 1000, 3),
                    "text": w.text,
                    "scene": scene["scene_id"],
                }
            )
        scenes.append({"id": scene["scene_id"], "start": round(start, 3), "end": round(start + length, 3)})
        print(f"{scene['scene_id']:4s} {start:7.2f}s", flush=True)
        start += length
    (base / "palavras.words.json").write_text(
        json.dumps(words, ensure_ascii=False, indent=0) + "\n", encoding="utf-8"
    )
    (base / "cenas.words.json").write_text(
        json.dumps(scenes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(f"{len(words)} palavras, {len(scenes)} cenas, {start:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
