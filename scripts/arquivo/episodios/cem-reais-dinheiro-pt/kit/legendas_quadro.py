"""Legenda por frase do cem-reais-dinheiro-pt (`captions.srt`), para o vídeo montado pelo kit.

As frases saem do divisor do pipeline (`app.media.captions.phrases`, ADR 021) e o texto é o do roteiro aprovado; o
tempo de cada frase é o da primeira palavra dela na voz real (`palavras/<cena>.json`, Whisper local), contado do
começo da cena na emenda. A frase vai até a próxima começar (a última, até o fim da cena). Rodar da raiz:

    uv run --no-sync python data/episodes/cem-reais-dinheiro-pt/kit/legendas_quadro.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import linha_do_tempo as lt  # noqa: E402
from app.media.captions import Cue, phrases, to_srt  # noqa: E402

EPISODE = HERE.parent


def main() -> int:
    cues, start = [], 0.0
    for scene in json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]:
        sid, length = scene["id"], lt.scene_length(scene["id"], lt.clean(scene["narration"]))
        words = (lt.heard(sid) or {}).get("words", [])
        found = phrases(scene["narration"])
        if len(words) != len(lt.clean(scene["narration"]).split()):
            raise SystemExit(f"{sid}: as palavras medidas não batem com a fala")
        index, starts = 0, []
        for phrase in found:
            starts.append(words[index][1] if index < len(words) else length)
            index += len(phrase.text.split())
        for k, phrase in enumerate(found):
            begin = start + (0.0 if k == 0 else starts[k])
            end = start + (starts[k + 1] if k + 1 < len(found) else length)
            cues.append(Cue(round(begin * 1000), round(end * 1000), phrase.text))
        start += length
    (EPISODE / "captions.srt").write_text(to_srt(cues), encoding="utf-8")
    print(f"{len(cues)} legendas, até {start:.1f} s -> {EPISODE / 'captions.srt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
