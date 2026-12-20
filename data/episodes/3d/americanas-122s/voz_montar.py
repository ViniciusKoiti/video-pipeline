"""Monta a voz natural do Azure na linha do tempo do vídeo (v5), com as palavras alinhadas.

Cada frase ocupa o tempo que a voz leva para falá-la. As pausas entre frases seguem a regra do v4
(`ritmo.py`). O motor de cena continua no tempo lógico de `tempos.json`: as palavras e os nós são
convertidos para ele, então cortes e cues não mudam de lugar. Grava `ritmo.json`, `legenda.json` e
`voice/voz-azure-saida.wav`. Com `--teste`, grava em `voice/montagem-teste/` e não toca nesses arquivos.

Uso: python voz_montar.py [--pasta voice/azure] [--teste]
"""

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
APP = Path("/home/viniciusk/orca/workspaces/auto-play/americanas-3d-122s")
sys.path.insert(0, str(APP))
from app.media.word_captions import match_words  # noqa: E402
from app.providers.alignment.base import TimedWord  # noqa: E402
from app.providers.alignment.whisper_local import WhisperLocalWordAligner  # noqa: E402

sys.path.insert(0, str(HERE))
import ritmo  # noqa: E402

RATE = 24000


def argumento(nome, padrao):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else padrao


def main():
    pasta = HERE / argumento("--pasta", "voice/azure")
    teste = "--teste" in sys.argv
    destino = HERE / "voice" / "montagem-teste" if teste else HERE / "voice"
    destino.mkdir(parents=True, exist_ok=True)
    tempos = json.loads((HERE / "tempos.json").read_text())
    por_cena = {}
    for t in tempos:
        por_cena.setdefault(t["scene"], []).append(t)
    frases = []
    for cena, lista in por_cena.items():
        for i, t in enumerate(lista):
            audio, sr = sf.read(pasta / f"s{cena}-{i:02d}.wav", dtype="float32")
            assert sr == RATE, sr
            frases.append({"scene": cena, "start": t["start"], "end": t["end"], "text": t["text"],
                           "audio": audio, "dur": len(audio) / RATE})

    # Linha do tempo de saída: cada frase no tempo natural da voz, pausas pela regra do v4.
    cursor = ritmo.CABECA
    nos = [[0.0, 0.0], [frases[0]["start"], cursor]]
    for j, f in enumerate(frases):
        a = cursor
        b = a + f["dur"]
        f["out"] = (a, b)
        nos += [[f["start"], a], [f["end"], b]]
        cursor = b
        if j + 1 < len(frases):
            prox = frases[j + 1]
            cursor = b + ritmo.pausa_depois(f["text"], prox["scene"] != f["scene"])
    total = cursor + ritmo.CAUDA
    quadros = round(total * ritmo.FPS)
    total = quadros / ritmo.FPS
    nos.append([ritmo.LOG_FIM, total])
    unicos = []
    for log, out in nos:
        if unicos and abs(unicos[-1][0] - log) < 1e-9:
            assert abs(unicos[-1][1] - out) < 1e-6, (log, unicos[-1], out)
            continue
        unicos.append([log, out])
    assert all(
        a[0] < b[0] and a[1] <= b[1] for a, b in zip(unicos, unicos[1:], strict=False)
    ), "nós fora de ordem"

    master = np.zeros(round(total * RATE), "float32")
    for f in frases:
        ini = round(f["out"][0] * RATE)
        master[ini : ini + len(f["audio"])] = f["audio"][: len(master) - ini]
    sf.write(destino / "voz-azure-saida.wav", master, RATE, subtype="PCM_16")

    # Alinhamento por cena (um reconhecimento por cena, como no conferir.py): palavras por frase.
    reconhecedor = WhisperLocalWordAligner(model="openai/whisper-small", num_threads=8)
    for cena, _lista in por_cena.items():
        grupo = [f for f in frases if f["scene"] == cena]
        ini_c = max(0, round((grupo[0]["out"][0] - 0.2) * RATE))
        fim_c = min(len(master), round((grupo[-1]["out"][1] + 0.2) * RATE))
        arq = destino / f"montagem-cena-{cena}.wav"
        sf.write(arq, master[ini_c:fim_c], RATE, subtype="PCM_16")
        ouvido = reconhecedor.recognize_words(arq, "pt-BR")
        absolutas = [
            (ini_c / RATE + w.start_ms / 1000, ini_c / RATE + w.end_ms / 1000, w.text) for w in ouvido
        ]
        for f in grupo:
            a, b = f["out"]
            do_frase = [
                (x0 - a, x1 - a, txt) for x0, x1, txt in absolutas if a - 0.06 <= (x0 + x1) / 2 < b + 0.07
            ]
            dur_ms = round(f["dur"] * 1000)
            palavras = match_words(
                f["text"].split(),
                [TimedWord(txt, round(x0 * 1000), round(x1 * 1000)) for x0, x1, txt in do_frase],
                dur_ms,
            )
            fator = (f["end"] - f["start"]) / f["dur"]  # palavra na voz natural -> tempo lógico da cena
            f["words"] = [
                {"text": w.text, "start_ms": round(w.start_ms * fator), "end_ms": round(w.end_ms * fator),
                 "matched": w.matched}
                for w in palavras
            ]
            f["ouvido"] = [{"text": txt, "start_ms": round(x0 * 1000), "end_ms": round(x1 * 1000)}
                           for x0, x1, txt in do_frase]
        print("cena", cena, " ".join(txt for _, _, txt in absolutas), flush=True)

    legenda = [{k: f[k] for k in ("scene", "start", "end", "text", "words")} for f in frases]
    ritmo.exibir(legenda)
    ritmo_novo = {
        "fps": ritmo.FPS,
        "quadros": quadros,
        "duracao": round(total, 4),
        "nos": [[round(x, 4), round(y, 5)] for x, y in unicos],
        "cortes_audio": [],
        "frases_saida": [[f["text"], round(f["out"][0], 4), round(f["out"][1], 4)] for f in frases],
        "voz": "azure natural",
    }
    # O motor lê ritmo.json e legenda.json da pasta do episódio; no teste ficam em montagem-teste/.
    (destino if teste else HERE / ".").joinpath("ritmo.json").write_text(
        json.dumps(ritmo_novo, ensure_ascii=False, indent=1)
    )
    (destino if teste else HERE).joinpath("legenda.json").write_text(
        json.dumps(legenda, ensure_ascii=False, indent=1)
    )
    (destino / "palavras.json").write_text(json.dumps([{k: f[k] for k in ("scene", "text", "ouvido")}
                                                       for f in frases], ensure_ascii=False, indent=1))
    print("duracao", round(total, 3), "quadros", quadros, "frases", len(frases), "->", destino, flush=True)


if __name__ == "__main__":
    main()
