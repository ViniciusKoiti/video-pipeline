"""Narração v5 pelo Azure Speech (Caio, MAI-Voice-2.1) no ritmo natural da voz,
com marcas de emoção (ADR 063).

Cada frase sai no tempo que a voz leva para falá-la, sem esticar. O vídeo acompanha a voz: `voz_montar.py`
monta a linha do tempo. Frases fora das marcas seguem o texto aprovado (só CAIXA e PORÃO viram minúsculas).
A chave e a região vêm das configurações do projeto (`.env`), lidas pelo próprio app;
este script não as imprime.

Uso: python voz_azure.py [--teste] [--raiz <checkout com o .env>]
"""

import io
import json
import sys
from pathlib import Path

import numpy as np  # noqa: F401  (mantido para o ambiente do auto-play)
import soundfile as sf


def raiz_do_projeto():
    if "--raiz" in sys.argv:
        return Path(sys.argv[sys.argv.index("--raiz") + 1])
    return Path("/home/viniciusk/orca/workspaces/auto-play/americanas-3d-122s")


ROOT = raiz_do_projeto()
sys.path.insert(0, str(ROOT))
from app.bootstrap.azure_speech import build_azure_speech  # noqa: E402
from app.providers.tts.azure_speech import ssml  # noqa: E402
from app.settings import load_settings  # noqa: E402

HERE = Path(__file__).resolve().parent
RATE = 24000
# Marca de emoção por frase (ADR 063). Frases com menos de três palavras ficam sem marca.
MARCAS = {
    "Quer esconder vinte bilhões?": ("firme", "Quer esconder vinte bilhões?"),
    "E o banco?": ("suspense", "E o banco?"),
    "Cadê a dívida?": ("suspense", "Cadê a dívida?"),
    "E tem alguém pisando bem em cima.": ("suspense", "E tem alguém pisando bem em cima."),
    "No dia seguinte, a ação despenca setenta e sete por cento.": (
        "surpresa", "No dia seguinte, a ação despenca setenta e sete por cento."),
    "Esse foi o caso Americanas.": ("firme", "Esse foi o caso Americanas."),
}
FALA = {"Comenta CAIXA.": "Comenta caixa.", "Comenta PORÃO.": "Comenta porão."}


def fala_de(texto):
    for velho, novo in FALA.items():
        texto = texto.replace(velho, novo)
    return texto


def marcada(texto):
    if texto in MARCAS:
        estilo, corpo = MARCAS[texto]
        return f"<{estilo}>{fala_de(corpo)}</{estilo}>"
    return fala_de(texto)


def ativo(audio, limiar=0.008):
    """Corta o silêncio do começo e do fim, com 10 ms de folga em cada lado."""
    idx = np.where(np.abs(audio) > limiar)[0]
    if len(idx) == 0:
        return audio[:0]
    return audio[max(0, idx[0] - 240): idx[-1] + 480]


def sintetizar(tts, cfg, texto):
    doc = ssml(marcada(texto), language="pt-BR", voice=cfg.azure_speech.voices["pt-BR"],
               rate=cfg.azure_speech.rate, pause_ms=cfg.azure_speech.pause_ms, lexicon={},
               styles=cfg.azure_speech.styles)
    wav = tts._call(doc.encode("utf-8"))
    audio, sr = sf.read(io.BytesIO(wav), dtype="float32")
    assert sr == RATE, sr
    return audio if audio.ndim == 1 else audio.mean(axis=1)


def main(frases, saida):
    cfg = load_settings(ROOT)
    tts = build_azure_speech(cfg)
    saida.mkdir(parents=True, exist_ok=True)
    relatorio = []
    for item in frases:
        audio = ativo(sintetizar(tts, cfg, item["text"]))
        sf.write(saida / f"s{item['scene']}-{item['i']:02d}.wav", audio, RATE, subtype="PCM_16")
        relatorio.append({"scene": item["scene"], "i": item["i"], "text": item["text"],
                          "duracao": round(len(audio) / RATE, 3),
                          "intervalo_kokoro": round(item["end"] - item["start"], 3)})
        print(item["scene"], item["i"], round(len(audio) / RATE, 3), item["text"], flush=True)
    (saida / "relatorio.json").write_text(json.dumps(relatorio, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    tempos = json.loads((HERE / "tempos.json").read_text())
    por_cena = {}
    for t in tempos:
        por_cena.setdefault(t["scene"], []).append(t)
    frases = [{**t, "i": i} for lista in por_cena.values() for i, t in enumerate(lista)]
    if "--teste" in sys.argv:
        teste = {"Quer esconder vinte bilhões?", "E o banco?", "Já conhecia?", "Tem cópia."}
        main([f for f in frases if f["text"] in teste], HERE / "voice" / "azure-teste")
    else:
        main(frases, HERE / "voice" / "azure")
