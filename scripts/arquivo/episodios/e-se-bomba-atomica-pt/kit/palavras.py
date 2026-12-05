"""Tempo de cada palavra do roteiro na voz de cada cena, pelo Whisper local (sem rede).

Ouve o WAV mais novo de cada cena em `voice/`, casa as palavras ouvidas com as do roteiro (`match_words`, a mesma
da legenda palavra a palavra, ADR 023) e grava `palavras/<cena>.json`: o nome do WAV, a duração e, por palavra do
roteiro, [texto, início, fim, casou]. O `linha_do_tempo.py` usa esses tempos no lugar da estimativa. Cena cujo
WAV não mudou não é ouvida de novo. Rodar da raiz do repositório:

    HF_HUB_OFFLINE=1 uv run --no-sync python data/episodes/e-se-bomba-atomica-pt/kit/palavras.py [S01 S02 ...]
"""

from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from app.media.word_captions import match_words, script_words  # noqa: E402
from app.providers.alignment.whisper_local import WhisperLocalWordAligner  # noqa: E402


def latest_wav(scene_id: str) -> Path | None:
    wavs = sorted((EPISODE / "voice").glob(f"{scene_id}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)
    return wavs[-1] if wavs else None


def seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as audio:
        return audio.getnframes() / audio.getframerate()


def main(only: list[str]) -> int:
    scenes = json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    out_dir = HERE / "palavras"
    out_dir.mkdir(exist_ok=True)
    aligner = WhisperLocalWordAligner(model="openai/whisper-small")
    missing = 0
    for scene in scenes:
        scene_id = scene["id"]
        if only and scene_id not in only:
            continue
        wav = latest_wav(scene_id)
        if wav is None:
            print(f"{scene_id}: sem voz")
            missing += 1
            continue
        target = out_dir / f"{scene_id}.json"
        if target.exists() and json.loads(target.read_text(encoding="utf-8")).get("wav") == wav.name:
            continue
        length = seconds(wav)
        heard = aligner.recognize_words(wav, "pt-BR")
        words = match_words(script_words(scene["narration"]), heard, round(length * 1000))
        rows = [[w.text, round(w.start_ms / 1000, 3), round(w.end_ms / 1000, 3), w.matched] for w in words]
        target.write_text(json.dumps({"scene": scene_id, "wav": wav.name, "durationSec": round(length, 3), "words": rows},
                                     ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        loose = sum(1 for r in rows if not r[3])
        print(f"{scene_id}: {len(rows)} palavras, {loose} sem casar, {length:.1f} s")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
