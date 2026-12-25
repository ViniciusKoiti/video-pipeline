"""Mede o início e fim das palavras das tomadas Caio para a montagem."""

import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

folder = Path(__file__).resolve().parent
model = WhisperModel(sys.argv[1], device="cpu", compute_type="int8", cpu_threads=3)
words = {}
for _, _, name, line in csv.reader((folder / "roteiro.tsv").open(), delimiter="\t"):  # noqa: B007
    segments, _ = model.transcribe(
        np.frombuffer(
            subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(folder / "voz" / (name + ".wav")),
                    "-f",
                    "f32le",
                    "-ar",
                    "16000",
                    "-ac",
                    "1",
                    "-",
                ]
            ),
            "<f4",
        ),
        language="pt",
        word_timestamps=True,
        beam_size=2,
        condition_on_previous_text=False,
    )
    words[name] = [[w.start, w.end, w.word.strip()] for s in segments for w in s.words]
    print(name, " ".join(w[-1] for w in words[name]), flush=True)
(folder / "palavras.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
