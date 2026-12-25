"""Ouve a mistura final com o Whisper local (openai/whisper-small, do cache) e mostra o que ele entendeu.

Uso (Python do auto-play): transcrever.py saida/v2.mp4 [outro.wav ...]
"""

import os
import subprocess
import sys

os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np
import torch
from transformers import WhisperForConditionalGeneration, WhisperProcessor

torch.set_num_threads(4)
NOME = "openai/whisper-small"
proc = WhisperProcessor.from_pretrained(NOME)
modelo = WhisperForConditionalGeneration.from_pretrained(NOME).eval()
for arq in sys.argv[1:]:
    bruto = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", arq, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    )
    som = np.frombuffer(bruto, np.float32)
    x = proc(som, sampling_rate=16000, return_tensors="pt", return_attention_mask=True)
    with torch.no_grad():
        ids = modelo.generate(
            x.input_features, attention_mask=x.attention_mask, language="pt", task="transcribe", num_beams=3
        )
    print(arq, "->", proc.batch_decode(ids, skip_special_tokens=True)[0].strip(), flush=True)
