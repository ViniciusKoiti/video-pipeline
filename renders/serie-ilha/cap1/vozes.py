"""Vozes do capítulo 1 da ilha (Azure Speech F0: Caio narra, Antonio é o Pescador), nivelamento e tempo de
cada palavra (Whisper local). Uso, na raiz do auto-play:

  .venv/bin/python renders/serie-ilha/cap1/vozes.py

Idempotente: fala já gravada não é gerada de novo. Saídas em voz/ e voz/falas.json; o mix.py monta o áudio.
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
ANTONIO = "pt-BR-AntonioNeural"

# id, quem, voz (None = Caio, a da configuração), texto (o que a legenda mostra, sem as marcas de pausa)
FALAS = [
    ("a", "PESCADOR", ANTONIO, "Como é que eu compro um sapato, se o sapateiro não quer o meu peixe?"),
    (
        "b",
        "",
        None,
        "Imagine tentar viver só na troca direta: <short pause> você tem peixe, quer sapato, "
        "mas o sapateiro quer lenha "
        "e o lenhador quer sopa. Sem alguém querer exatamente o que o outro tem na hora, tudo trava.",
    ),
    (
        "c",
        "",
        None,
        "Para resolver esse nó na nossa ilha imaginária, eles combinam uma ficha única de troca: "
        "<short pause> "
        "cem conchas no total, vinte para cada morador.",
    ),
    (
        "d",
        "",
        None,
        "Agora o pescador paga dez conchas pelo sapato, "
        "o sapateiro usa as mesmas conchas para comprar lenha, "
        "e a ilha inteira começa a girar.",
    ),
    (
        "f",
        "PESCADOR",
        ANTONIO,
        "A troca destravou, mas espera pra ver o que aconteceu quando choveram conchas. "
        "Segue o Cena e Economia.",
    ),
]


def aparar(origem: Path, destino: Path) -> int:
    """Copia o WAV sem o silêncio das pontas (deixa 40 ms antes e 120 ms depois) e devolve a duração em ms."""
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
    pasta = AQUI / "voz"
    pasta.mkdir(exist_ok=True)
    contexto = build_context(RAIZ)
    tts = contexto.tts_named("azure_speech")
    for ident, _, voz, texto in FALAS:
        bruto = pasta / f"{ident}.wav"
        if not bruto.exists():
            tts.synthesize_speech(
                SpeechRequest(text=texto, out_path=bruto, language="pt-BR", delivery="neutral", voice=voz)
            )
            print(f"{ident} gerada", flush=True)
    ouvinte = contexto.speech_checker
    saida = {}
    for ident, quem, voz, texto in FALAS:
        curto = pasta / f"{ident}-aparada.wav"
        dur = aparar(nivelar(pasta / f"{ident}.wav"), curto)
        guardado = pasta / f"{ident}-palavras.json"
        if guardado.exists():
            ouvidas = [TimedWord(**p) for p in json.loads(guardado.read_text())]
        else:
            ouvidas = ouvinte.recognize_words(curto, "pt-BR", prompt=strip_pauses(texto))
            guardado.write_text(json.dumps([asdict(w) for w in ouvidas], ensure_ascii=False))
        palavras = match_words(script_words(texto), ouvidas, duration_ms(curto))
        print(ident, dur, "ms | ouvido:", " ".join(w.text.strip() for w in ouvidas), flush=True)
        saida[ident] = {
            "quem": quem,
            "voz": voz or "Caio",
            "texto": strip_pauses(texto),
            "dur_ms": dur,
            "arquivo": f"voz/{ident}-aparada.wav",
            "palavras": [
                {"p": p.text, "ini": p.start_ms, "fim": p.end_ms, "ok": p.matched} for p in palavras
            ],
        }
    (pasta / "falas.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1))
    print("soma (ms):", sum(v["dur_ms"] for v in saida.values()))


main()
