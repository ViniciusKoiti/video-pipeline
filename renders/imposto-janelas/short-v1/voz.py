"""Voz (Caio, Azure F0), nivelamento e tempo de cada palavra (Whisper local). Uso, na raiz do auto-play:

  .venv/bin/python renders/imposto-janelas/short-v1/voz.py

Idempotente: fala já gravada não é gerada de novo. Saídas em voz/, narracao.wav e tempos.json.
"""

from __future__ import annotations

import json
import wave
from dataclasses import asdict
from pathlib import Path

from app.bootstrap import build_context
from app.media.probe import duration_ms
from app.media.voice_level import level_voice
from app.media.word_captions import match_words, script_words
from app.providers.alignment.base import TimedWord
from app.providers.tts.base import SpeechRequest

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
RESPIRO_MS = 140  # silêncio entre uma fala e a outra
CAUDA_MS = 900  # sobra no fim para os cartões

# (entrega, texto falado, texto da legenda)
FALAS = [
    ("hook", "Sua casa tem sete janelas. E uma delas <short pause> precisa sumir.", None),
    ("neutral", "Inglaterra, 1766. Imposto por janela, e sete já entram na conta.", None),
    ("neutral", "Pagar? Que nada. Tijolo nela.", None),
    ("neutral", "Pronto. Com seis janelas, você escapa dessa cobrança.", None),
    ("neutral", "E não foi só você: o número de casas com sete janelas caiu quase dois terços.", None),
    ("neutral", "O imposto acabou. Alguns tijolos continuam lá.", None),
    ("invite", "Você taparia a sua? Tijolo ou janela?", None),
]


def aparar(origem: Path, destino: Path) -> int:
    """Copia o WAV sem o silêncio das pontas (deixa 40 ms antes e 80 ms depois) e devolve a duração em ms."""
    import array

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


def main() -> None:
    pasta = AQUI / "voz"
    pasta.mkdir(exist_ok=True)
    contexto = build_context(RAIZ)
    tts = contexto.tts_named("azure_speech")
    cenas, pedacos, inicio = [], [], 0
    ouvinte = contexto.speech_checker
    for n, (entrega, fala, tela) in enumerate(FALAS, 1):
        bruto = pasta / f"F{n}.wav"
        if not bruto.exists():
            tts.synthesize_speech(
                SpeechRequest(text=fala, out_path=bruto, language="pt-BR", delivery=entrega)
            )
            print(f"F{n} gerada", flush=True)
        nivelado = level_voice(bruto)
        curto = pasta / f"F{n}-aparada.wav"
        dur = aparar(nivelado, curto)
        guardado = pasta / f"F{n}-palavras.json"  # o reconhecimento é a parte lenta: guarda por fala
        if guardado.exists():
            ouvidas = [TimedWord(**p) for p in json.loads(guardado.read_text())]
        else:
            ouvidas = ouvinte.recognize_words(curto, "pt-BR", prompt=tela or fala)
            guardado.write_text(json.dumps([asdict(w) for w in ouvidas], ensure_ascii=False))
        print(f"F{n} ouvida", flush=True)
        palavras = match_words(script_words(tela or fala), ouvidas, duration_ms(curto))
        cenas.append(
            {
                "n": n,
                "inicio": inicio,
                "fim": inicio + dur,
                "ouvido": " ".join(w.text.strip() for w in ouvidas),
                "palavras": [
                    {**asdict(p), "start_ms": p.start_ms + inicio, "end_ms": p.end_ms + inicio}
                    for p in palavras
                ],
            }
        )
        pedacos.append(curto)
        inicio += dur + (RESPIRO_MS if n < len(FALAS) else CAUDA_MS)
    with wave.open(str(pedacos[0]), "rb") as w:
        params = w.getparams()
    with wave.open(str(AQUI / "narracao.wav"), "wb") as saida:
        saida.setparams(params)
        for n, caminho in enumerate(pedacos):
            with wave.open(str(caminho), "rb") as w:
                quadros = w.readframes(w.getnframes())
            silencio = RESPIRO_MS if n < len(pedacos) - 1 else CAUDA_MS
            saida.writeframes(
                quadros + bytes(params.framerate * silencio // 1000 * params.nchannels * params.sampwidth)
            )
    (AQUI / "tempos.json").write_text(
        json.dumps({"total_ms": inicio, "cenas": cenas}, ensure_ascii=False, indent=1)
    )
    for c in cenas:
        print(c["n"], c["inicio"], c["fim"], "| ouvido:", c["ouvido"])
        print(
            "   ",
            " ".join(
                f"{p['text']}@{p['start_ms']}{'' if p.get('matched', True) else '*'}" for p in c["palavras"]
            ),
        )
    print("total_ms", inicio)


if __name__ == "__main__":
    main()
