"""Sintetiza por unidade de atuação e encaixa as pausas nos cortes aprovados."""

import json
import os
import subprocess
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np
import soundfile as sf
import torch
from kokoro import KPipeline

HERE = Path(__file__).resolve().parent
RATE = 24000
torch.manual_seed(13)
torch.set_num_threads(4)
pipe = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M", device="cpu")
out = HERE / "voice"
out.mkdir(exist_ok=True)
scenes = json.loads((HERE / "narracao.json").read_text())
timeline = []
master = np.zeros(122 * RATE, dtype="float32")
for scene, (begin, end, phrases) in enumerate(scenes):
    paths = []
    for j, phrase in enumerate(phrases):
        path = out / f"s{scene + 1}-{j + 1}.wav"
        if not path.is_file():
            utterance = phrase.replace("CAIXA", "caixa").replace("PORÃO", "porão")
            velocity = 0.96 if "?" in phrase else 1.01
            audio = np.concatenate(
                [part.audio.numpy() for part in pipe(utterance, voice="pf_dora", speed=velocity)]
            )
            active = np.where(np.abs(audio) > 0.008)[0]
            audio = audio[max(0, active[0] - 360) : active[-1] + 720]
            sf.write(path, audio, RATE)
        paths.append(path)
    pauses = [0.32 if p.endswith("?") else 0.15 if p.endswith((",", ":")) else 0.23 for p in phrases]
    pauses[-1] = 0.42 if scene == 5 else 0.14
    duration = sum(sf.info(p).duration for p in paths)
    tempo = duration / (end - begin - 0.06 - sum(pauses))
    cursor = int((begin + 0.06) * RATE)
    print(scene + 1, round(tempo, 3), flush=True)
    for phrase, path, pause in zip(phrases, paths, pauses, strict=True):
        raw = subprocess.check_output(
            ["ffmpeg", "-loglevel", "error", "-i", str(path), "-af", f"atempo={tempo}", "-f", "f32le", "-"]
        )
        a = np.frombuffer(raw, dtype="<f4")
        a = a[: min(len(a), end * RATE - cursor)]
        master[cursor : cursor + len(a)] = a
        timeline.append(
            dict(
                scene=scene + 1,
                start=round(cursor / RATE, 3),
                end=round((cursor + len(a)) / RATE, 3),
                text=phrase,
            )
        )
        cursor += len(a) + round(pause * RATE)
    assert (end - 0.8) * RATE < cursor < (end + 0.3) * RATE, cursor / RATE
sf.write(out / "voz.wav", master, RATE)
(HERE / "tempos.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2))
