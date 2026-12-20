"""Confere a voz renderizada e alinha a grafia aprovada pelo pipeline local."""

import json
import os
from dataclasses import asdict
from pathlib import Path

import soundfile as sf

from app.media.word_captions import match_words
from app.providers.alignment.base import TimedWord
from app.providers.alignment.whisper_local import WhisperLocalWordAligner

os.environ["HF_HUB_OFFLINE"] = "1"
here = Path(__file__).resolve().parent
voice, rate = sf.read(here / "voice/voz.wav")
phrases = json.loads((here / "tempos.json").read_text())
scenes = json.loads((here / "narracao.json").read_text())
recognizer = WhisperLocalWordAligner(model="openai/whisper-small", num_threads=4)
for i, (a, b, _) in enumerate(scenes, 1):
    wav = here / "voice" / f"cena-{i}.wav"
    sf.write(wav, voice[a * rate : b * rate], rate)
    heard = recognizer.recognize_words(wav, "pt-BR")
    (here / "voice" / f"ouvido-{i}.json").write_text(
        json.dumps([asdict(w) for w in heard], ensure_ascii=False)
    )
    print(i, " ".join(w.text for w in heard), flush=True)
    for p in (p for p in phrases if p["scene"] == i):
        offset = round((p["start"] - a) * 1000)
        dur = round((p["end"] - p["start"]) * 1000)
        words = [
            TimedWord(w.text, max(0, w.start_ms - offset), w.end_ms - offset)
            for w in heard
            if offset - 60 <= (w.start_ms + w.end_ms) / 2 < offset + dur + 70
        ]
        p["words"] = [asdict(w) for w in match_words(p["text"].split(), words, dur)]
(here / "palavras.json").write_text(json.dumps(phrases, ensure_ascii=False, indent=1))
