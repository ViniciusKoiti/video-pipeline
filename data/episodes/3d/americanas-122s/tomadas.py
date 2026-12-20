"""Retomadas de ataques curtos. Encaixa a pronúncia no espaço da frase original."""

import os

os.environ["HF_HUB_OFFLINE"] = "1"
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from kokoro import KPipeline

p = Path(__file__).resolve().parent
torch.set_num_threads(3)
pipe = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M", device="cpu")
voice, rate = sf.read(p / "voice/voz.wav")
phonetics = {
    "E o banco?": "i u bˈɐ̃ŋku?",
    "Tem cópia.": "tˈẽj̃ kˈɔpjɐ.",
    "E o lucro?": "i u lˈukɾu?",
    "Presidente novo, alçapão aberto.": "pɾezidˈẽŋʧi nˈovu, awsaˈpɐ̃w̃ abˈɛʁtu.",
}
phrases = json.loads((p / "tempos.json").read_text())
for phrase in phrases:
    text = phrase["text"]
    if text not in phonetics and text != "Quer esconder vinte bilhões?":
        continue
    gen = (
        pipe.generate_from_tokens(phonetics[text], voice="pf_dora", speed=0.89)
        if text in phonetics
        else pipe(text, voice="pf_dora", speed=0.85)
    )
    a = np.concatenate([r.audio.numpy() for r in gen])
    if text == "Tem cópia.":
        context = pipe("E o banco? Tem cópia. Então você muda de plano.", voice="pf_dora", speed=0.85)
        utterance = np.concatenate([r.audio.numpy() for r in context])
        a = utterance[round(rate * 0.89) : round(rate * 1.71)]
    ids = np.where(np.abs(a) > 0.006)[0]
    a = a[max(0, ids[0] - 330) : ids[-1] + 510]
    beg, end = [round(phrase[k] * rate) for k in ("start", "end")]
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(rate),
            "-ac",
            "1",
            "-i",
            "pipe:0",
            "-af",
            f"atempo={len(a) / (end - beg)}",
            "-f",
            "f32le",
            "-",
        ],
        input=a.astype("<f4").tobytes(),
    )
    retake = np.frombuffer(raw, "<f4")
    voice[beg:end] = 0
    voice[beg : beg + min(len(retake), end - beg)] = retake[: end - beg]
sf.write(p / "voice/voz.wav", voice, rate)
