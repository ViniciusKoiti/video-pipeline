"""Voz (Caio, Azure F0), nivelamento e tempo de cada palavra (Whisper local). Uso, na raiz do auto-play:

  .venv/bin/python renders/causo-onca-teste/short-v1/voz.py

Idempotente: fala já gravada não é gerada de novo. Saídas em voz/ e tempos.json; o ritmo.py monta o áudio.
"""

from __future__ import annotations

import array
import json
import re
import subprocess
import wave
from dataclasses import asdict
from pathlib import Path

from app.bootstrap import build_context
from app.media.narration import strip_pauses
from app.media.probe import duration_ms
from app.media.voice_level import VoiceLevelError, level_voice
from app.media.word_captions import match_words, script_words
from app.providers.alignment.base import TimedWord
from app.providers.tts.base import SpeechRequest

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]

# (entrega, texto falado); `<empolgacao>` vira estilo "excited" no Azure (ADR 063)
FALAS = [  # v3: texto enxuto e a MESMA entrega nas cinco falas (empolgado, mais vivo e rápido que o neutro)
    (
        "neutral",
        "<empolgacao> Eu juro: uma onça comeu minha janta e ainda saiu com o meu chapéu. </empolgacao>",
    ),
    (
        "neutral",
        "<empolgacao> Eu vinha da roça, boquinha da noite, com um embornal cheio de linguiça. Aí, "
        "no meio da trilha, <short pause> ela: uma onça pintada, cheirando o ar. Ela cheirou a linguiça. "
        "Eu cheirei o perigo. </empolgacao>",
    ),
    (
        "neutral",
        "<empolgacao> Larguei o embornal e subi num pé de jabuticaba. A onça comeu a linguiça toda, "
        "deitou embaixo da árvore e dormiu, roncando. </empolgacao>",
    ),
    (
        "neutral",
        "<empolgacao> Passei a noite lá em cima. Quando o sol nasceu, ela acordou, me olhou, bocejou… "
        "<short pause> e foi embora, com o meu chapéu na cabeça. </empolgacao>",
    ),
    ("neutral", "<empolgacao> Onça boa é onça de barriga cheia. E linguiça, só no bolso. </empolgacao>"),
]


def aparar(origem: Path, destino: Path) -> int:
    """Copia o WAV sem o silêncio das pontas (deixa 40 ms antes e 80 ms depois) e devolve a duração em ms."""
    with wave.open(str(origem), "rb") as w:
        params = w.getparams()
        dados = array.array("h", w.readframes(w.getnframes()))
    canais, taxa = params.nchannels, params.framerate
    limiar = 330  # cerca de -40 dBFS
    fortes = [i for i, v in enumerate(dados) if abs(v) > limiar]
    ini = max(0, fortes[0] // canais - taxa * 40 // 1000)
    fim = min(len(dados) // canais, fortes[-1] // canais + taxa * 80 // 1000)
    with wave.open(str(destino), "wb") as w:
        w.setparams(params)
        w.writeframes(dados[ini * canais : fim * canais].tobytes())
    return (fim - ini) * 1000 // taxa


def nivelar(bruto: Path) -> Path:
    """Nivelador do projeto; fala curta demais para ele (ADR 054) recebe ganho direto até -16 LUFS."""
    try:
        return level_voice(bruto)
    except VoiceLevelError:
        saida = bruto.with_name(f"{bruto.stem}-ganho.wav")
        medida = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(bruto), "-af", "ebur128", "-f", "null", "-"],
            capture_output=True,
            text=True,
            check=True,
        ).stderr
        lufs = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", medida)[-1])
        filtro = f"volume={-16 - lufs:.2f}dB,alimiter=limit=0.84:level=false,aresample=48000"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                str(bruto),
                "-af",
                filtro,
                "-ac",
                "2",
                "-c:a",
                "pcm_s16le",
                str(saida),
            ],
            check=True,
        )
        print(f"{bruto.name}: ganho direto de {-16 - lufs:.1f} dB (medido {lufs} LUFS)", flush=True)
        return saida


def main() -> None:
    pasta = AQUI / "voz-v3"
    pasta.mkdir(exist_ok=True)
    contexto = build_context(RAIZ)
    tts = contexto.tts_named("azure_speech")
    for n, (entrega, fala) in enumerate(FALAS, 1):
        bruto = pasta / f"F{n}.wav"
        if not bruto.exists():
            tts.synthesize_speech(
                SpeechRequest(text=fala, out_path=bruto, language="pt-BR", delivery=entrega)
            )
            print(f"F{n} gerada", flush=True)
    ouvinte = contexto.speech_checker
    cenas = []
    for n, (_, fala) in enumerate(FALAS, 1):
        curto = pasta / f"F{n}-aparada.wav"
        dur = aparar(nivelar(pasta / f"F{n}.wav"), curto)
        guardado = pasta / f"F{n}-palavras.json"  # o reconhecimento é a parte lenta: guarda por fala
        if guardado.exists():
            ouvidas = [TimedWord(**p) for p in json.loads(guardado.read_text())]
        else:
            ouvidas = ouvinte.recognize_words(curto, "pt-BR", prompt=strip_pauses(fala))
            guardado.write_text(json.dumps([asdict(w) for w in ouvidas], ensure_ascii=False))
        palavras = match_words(script_words(fala), ouvidas, duration_ms(curto))
        ouvido = " ".join(w.text.strip() for w in ouvidas)
        cenas.append({"n": n, "dur_ms": dur, "ouvido": ouvido, "palavras": [asdict(p) for p in palavras]})
        print(n, dur, "| ouvido:", ouvido, flush=True)
        print("   ", " ".join(f"{p.text}@{p.start_ms}" for p in palavras), flush=True)
    (AQUI / "tempos.json").write_text(json.dumps({"cenas": cenas}, ensure_ascii=False, indent=1))
    print("soma das falas (ms):", sum(c["dur_ms"] for c in cenas))


if __name__ == "__main__":
    main()
