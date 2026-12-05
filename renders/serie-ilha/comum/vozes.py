"""Vozes de um bloco (Azure Speech F0), nivelamento (ADR 054) e tempo de cada palavra (Whisper local).

  .venv/bin/python renders/serie-ilha/comum/vozes.py cap3 [cap4 ...]      (na raiz do auto-play)

Idempotente: fala já gravada não é gerada de novo. Saídas em ../<bloco>/voz/.
"""

from __future__ import annotations

import array
import json
import re
import subprocess
import sys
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
sys.path.insert(0, str(AQUI))
from roteiro import BLOCOS  # noqa: E402


def aparar(origem: Path, destino: Path) -> None:
    """Copia o WAV sem o silêncio das pontas (deixa 40 ms antes e 120 ms depois)."""
    with wave.open(str(origem), "rb") as w:
        params = w.getparams()
        dados = array.array("h", w.readframes(w.getnframes()))
    canais, taxa = params.nchannels, params.framerate
    fortes = [i for i, v in enumerate(dados) if abs(v) > 330]  # cerca de -40 dBFS
    ini = max(0, fortes[0] // canais - taxa * 40 // 1000)
    fim = min(len(dados) // canais, fortes[-1] // canais + taxa * 120 // 1000)
    with wave.open(str(destino), "wb") as w:
        w.setparams(params)
        w.writeframes(dados[ini * canais : fim * canais].tobytes())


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
        return saida


def main() -> None:
    contexto = build_context(RAIZ)
    tts = contexto.tts_named("azure_speech")
    ouvinte = contexto.speech_checker
    for nome in sys.argv[1:]:
        pasta = AQUI.parent / nome / "voz"
        pasta.mkdir(parents=True, exist_ok=True)
        saida = {}
        for ident, quem, voz, _, texto in BLOCOS[nome]["falas"]:
            bruto = pasta / f"{ident}.wav"
            if not bruto.exists():
                tts.synthesize_speech(
                    SpeechRequest(text=texto, out_path=bruto, language="pt-BR", delivery="neutral", voice=voz)
                )
            curto = pasta / f"{ident}-aparada.wav"
            aparar(nivelar(bruto), curto)
            guardado = pasta / f"{ident}-palavras.json"
            if guardado.exists():
                ouvidas = [TimedWord(**p) for p in json.loads(guardado.read_text())]
            else:
                ouvidas = ouvinte.recognize_words(curto, "pt-BR", prompt=strip_pauses(texto))
                guardado.write_text(json.dumps([asdict(w) for w in ouvidas], ensure_ascii=False))
            palavras = match_words(script_words(texto), ouvidas, duration_ms(curto))
            ruins = [p.text for p in palavras if not p.matched]
            print(nome, ident, duration_ms(curto), "ms | sem casar:", " ".join(ruins) or "-", flush=True)
            saida[ident] = {
                "quem": quem,
                "voz": voz or "Caio",
                "texto": texto,
                "dur_ms": duration_ms(curto),
                "arquivo": f"voz/{ident}-aparada.wav",
                "palavras": [
                    {"p": p.text, "ini": p.start_ms, "fim": p.end_ms, "ok": p.matched} for p in palavras
                ],
            }
        (pasta / "falas.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1))


main()
