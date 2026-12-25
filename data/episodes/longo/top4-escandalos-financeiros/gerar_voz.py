"""Voz Caio (Azure, F0) dos cinco conectores do longo, pelo adapter do projeto.

Lê os blocos "Texto" de `conectores-roteiro.md` (seção 2), troca a grafia pelo `voice/glossary.json` e grava um WAV
por trecho em `voz/`, mais `voz/conectores-voz.json` com o texto e a duração medida. A chave vem do `.env` do
checkout principal pelo `VP_SETTINGS_ROOT`; este script não a lê nem a imprime. Não regrava trecho que já existe.
"""  # noqa: E501

import json
import os
import re
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from app.bootstrap.azure_speech import build_azure_speech  # noqa: E402
from app.media.pronunciation import load_glossary, respell  # noqa: E402
from app.providers.tts.base import SpeechRequest  # noqa: E402
from app.settings import load_settings  # noqa: E402

IDS = ["C0", "C1", "C2", "C3", "F"]
ESTIMATIVA = {"C0": 19, "C1": 17, "C2": 18, "C3": 15, "F": 22}


def textos() -> dict[str, str]:
    md = (HERE / "conectores-roteiro.md").read_text(encoding="utf-8")
    blocos = re.findall(r"\*\*Texto:\*\*\s*\n\s*\n((?:>.*\n?)+)", md)
    assert len(blocos) == 5, len(blocos)
    return {i: " ".join(l[1:].strip() for l in b.splitlines() if l.strip()) for i, b in zip(IDS, blocos)}  # noqa: B905, E741


def segundos(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


if __name__ == "__main__":
    cfg = load_settings(Path(os.environ.get("VP_SETTINGS_ROOT", ROOT)))
    tts = build_azure_speech(cfg)
    assert tts.info.usd_per_call == 0 and cfg.azure_speech.tier == "F0"
    glossario = load_glossary(HERE)
    (HERE / "voz").mkdir(exist_ok=True)
    saida = []
    for i, texto in textos().items():
        arquivo = HERE / "voz" / f"{i.lower()}.wav"
        falado = respell(texto, glossario, keep_ipa=False)
        if not arquivo.exists():
            tts.synthesize_speech(SpeechRequest(falado, arquivo, language="pt-BR"))
        seg = segundos(arquivo)
        palavras = len(re.sub(r"<[^>]+>", "", texto).split())
        saida.append(
            {
                "id": i,
                "arquivo": f"voz/{arquivo.name}",
                "texto": texto,
                "texto_falado": falado,
                "palavras": palavras,
                "caracteres_enviados": len(falado),
                "segundos": round(seg, 3),
                "estimativa_s": ESTIMATIVA[i],
                "diferenca_s": round(seg - ESTIMATIVA[i], 2),
            }
        )
        print(i, round(seg, 2), flush=True)
    meta = {
        "voz": "pt-BR-Caio:MAI-Voice-2.1",
        "provedor": "azure_speech",
        "camada": "F0",
        "formato": "riff-24khz-16bit-mono-pcm",
        "velocidade": 1.0,
        "trechos": saida,
    }
    (HERE / "voz" / "conectores-voz.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
