"""Legendas do Short do Rasengan: frases do roteiro ajustadas aos silêncios reais de cada WAV (ADR 021) e depois
cortadas em pedaços de até 3 palavras, com o tempo dividido pelo tamanho de cada pedaço (legenda curta no centro,
no lugar da palavra a palavra). Cada cena começa onde o content.voz.json a põe, como no `vp short juntar`.

Rodar da raiz do repositório:  uv run --no-sync python data/episodes/naruto-rasengan-pt/kit/legendas.py
Grava `captions.srt` (frases) e `captions-curtas.srt` (pedaços) na pasta do episódio.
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
MAX_WORDS = 3


def duracao_ms(path: Path) -> int:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return round(float(out.stdout) * 1000)


def ts(ms: int) -> str:
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def pedacos(cue) -> list[tuple[int, int, str]]:
    words = cue.text.split()
    chunks = [" ".join(words[i:i + MAX_WORDS]) for i in range(0, len(words), MAX_WORDS)]
    total = sum(len(c) for c in chunks)
    out, t = [], cue.start_ms
    for c in chunks:
        d = round((cue.end_ms - cue.start_ms) * len(c) / total)
        out.append((t, t + d, c))
        t += d
    return out


def main() -> int:
    content = json.loads((HERE / "content.voz.json").read_text(encoding="utf-8"))
    durations = {s["id"]: round(s["durationSec"] * 1000) for s in content["scenes"]}
    voz = json.loads((EPISODE / "narracao.voz.json").read_text(encoding="utf-8"))
    wavs = {item["scene"]: EPISODE / item["wav"] for item in voz["lines"]}
    cenas, inicio = [], 0
    for line in json.loads((EPISODE / "narracao.json").read_text(encoding="utf-8"))["lines"]:
        wav = wavs.get(line["scene"]) or sorted((EPISODE / "voice").glob(f"{line['scene']}-azure_speech-*.wav"),
                                                key=lambda p: p.stat().st_mtime)[-1]
        d = duracao_ms(wav)
        cenas.append(SceneAudio(start_ms=inicio, duration_ms=d, narration=line["text"],
                                silences_ms=[(round(a * 1000), round(b * 1000)) for a, b in silences(wav)]))
        inicio += durations[line["scene"]]
    cues, aproximadas = episode_cues(cenas)
    (EPISODE / "captions.srt").write_text(to_srt(cues), encoding="utf-8")
    curtas = [p for cue in cues for p in pedacos(cue)]
    srt = "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{texto}\n" for i, (a, b, texto) in enumerate(curtas, 1))
    (EPISODE / "captions-curtas.srt").write_text(srt, encoding="utf-8")
    print(f"{len(cues)} frases e {len(curtas)} pedaços até {inicio / 1000:.1f} s ({aproximadas} fronteiras aproximadas)")
    for p in timing_problems(cues, inicio):
        print(f"  atenção: {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
