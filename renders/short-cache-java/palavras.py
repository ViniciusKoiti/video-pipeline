"""Palavras com tempo de cada fala do Short, pelo Whisper local do projeto (ADR 062). Sem rede.

Serve a dois usos: conferir o que a voz clonada disse (nomes, números) e sincronizar as animações com a fala.
Uso (na raiz do projeto):
  HF_HUB_OFFLINE=1 uv run --no-sync python renders/short-hashmap-colisoes-java/palavras.py <pasta do episódio>
Grava <pasta>/voice/palavras.json: {cena: {"texto", "ouvido", "palavras": [[palavra, ini_s, fim_s], ...]}}.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app.providers.alignment.whisper_local import WhisperLocalWordAligner  # noqa: E402


def main(folder: str) -> int:
    base = Path(folder)
    registry = json.loads((base / "narracao.voz.json").read_text(encoding="utf-8"))
    aligner = WhisperLocalWordAligner(model="openai/whisper-small", num_threads=4)
    out = {}
    for line in registry["lines"]:
        words = aligner.recognize_words(base / line["wav"], registry["language"])
        out[line["scene"]] = {
            "texto": line["text"],
            "ouvido": " ".join(w.text for w in words),
            "palavras": [[w.text, w.start_ms / 1000, w.end_ms / 1000] for w in words],
        }
        print(f"{line['scene']:10s} {out[line['scene']]['ouvido']}")
    target = base / "voice/palavras.json"
    target.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
