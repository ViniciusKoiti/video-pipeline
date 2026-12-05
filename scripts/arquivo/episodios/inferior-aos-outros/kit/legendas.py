"""Legenda por frase do inferior-aos-outros (`captions.srt`), para o vídeo montado pelo kit.

Mesma conta do render do pipeline (ADR 021): as frases saem do divisor `phrases` com o texto do roteiro aprovado e
as fronteiras se ajustam aos silêncios reais de cada WAV (`episode_cues`). O WAV é o mesmo que deu o tempo dos lotes
e da emenda (`voice/paced/` se houver, senão `voice/`). Rodar da raiz do repositório:

    uv run --no-sync python data/episodes/inferior-aos-outros/kit/legendas.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from app.media.captions import episode_cues, timing_problems, to_srt  # noqa: E402
from app.media.models.scene_audio import SceneAudio  # noqa: E402
from app.media.pauses import silences  # noqa: E402

EPISODE = HERE.parent


def duracao_ms(path: Path) -> int:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return round(float(out.stdout) * 1000)


def main() -> int:
    cenas, inicio = [], 0
    for s in json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]:
        wav = next(sorted(p.glob(f"{s['id']}-*.wav"), key=lambda w: w.stat().st_mtime)[-1]
                   for p in (EPISODE / "voice" / "paced", EPISODE / "voice") if p.is_dir() and any(p.glob(f"{s['id']}-*.wav")))
        d = duracao_ms(wav)
        cenas.append(SceneAudio(start_ms=inicio, duration_ms=d, narration=s["narration"],
                                silences_ms=[(round(a * 1000), round(b * 1000)) for a, b in silences(wav)]))
        inicio += d
    cues, aproximadas = episode_cues(cenas)
    problemas = timing_problems(cues, inicio)
    (EPISODE / "captions.srt").write_text(to_srt(cues), encoding="utf-8")
    print(f"{len(cues)} legendas até {inicio / 1000:.1f} s ({aproximadas} fronteiras aproximadas) -> {EPISODE / 'captions.srt'}")
    for p in problemas:
        print(f"  atenção: {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
