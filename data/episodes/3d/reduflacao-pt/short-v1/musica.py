"""Mede o trecho da música: batidas, energia da voz e palavras (Whisper small,
alinhamento forçado pela letra)."""

import os
import subprocess
import sys

os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np
import torch

M = "/mnt/d/musica-reduflacao/reduflacao-versao-2.mp3"
A, B = float(sys.argv[1]), float(sys.argv[2])
SR = 16000
x = np.frombuffer(
    subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", M, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    ),
    np.float32,
).copy()
N, H = 1024, 160
S = torch.stft(torch.tensor(x), N, H, window=torch.hann_window(N), return_complex=True).abs().numpy()
np.save("/tmp/redu-S.npy", S)
lg = np.log1p(50 * S)
fl = np.maximum(0, np.diff(lg, axis=1)).sum(0)
fl = np.r_[0, fl]
fl -= np.convolve(fl, np.ones(50) / 50, "same")
fl = np.maximum(fl, 0)
# bpm e fase no trecho 5-30 s
t = np.arange(len(fl)) * H / SR
m = (t > 5) & (t < 30)
best = []
for bpm in np.arange(95, 112, 0.1):
    p = 60 / bpm
    z = (fl[m] * np.exp(-2j * np.pi * t[m] / p)).sum()
    best.append((abs(z), bpm, (np.angle(z) / (-2 * np.pi) * p) % p))
best.sort(reverse=True)
print("bpm", best[:3])
seg = (t >= A) & (t <= B)
on = [
    round(float(t[i]), 3)
    for i in np.where(seg)[0]
    if fl[i] == fl[max(0, i - 8) : i + 9].max() and fl[i] > np.percentile(fl[seg], 90)
]
print("ataques", on)
from transformers import WhisperForConditionalGeneration, WhisperProcessor  # noqa: E402

torch.set_num_threads(4)
n = "openai/whisper-small"
P = WhisperProcessor.from_pretrained(n)
W = WhisperForConditionalGeneration.from_pretrained(n).eval()
for a, b in [(A, B), (A - 1, B + 1), (0, 29.9)]:
    f = P(x[int(a * SR) : int(b * SR)], sampling_rate=SR, return_tensors="pt", return_attention_mask=True)
    with torch.no_grad():
        r = W.generate(
            f.input_features,
            attention_mask=f.attention_mask,
            language="pt",
            task="transcribe",
            return_timestamps=True,
            return_token_timestamps=True,
            num_frames=int((b - a) * 100),
        )
    ids = r["sequences"][0] if isinstance(r, dict) else r[0]
    ts = r["token_timestamps"][0]
    pares = zip(ids, ts, strict=False)
    print([(P.tokenizer.decode([int(i)]), round(float(s) + a, 2)) for i, s in pares if int(i) < 50257])
