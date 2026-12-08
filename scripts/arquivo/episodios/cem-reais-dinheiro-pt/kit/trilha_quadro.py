"""Prévia com trilha do cem-reais-dinheiro-pt: voz + efeitos do quadro + `music.json` (ADR 030), na mesma conta do
render do pipeline.

Os trechos da trilha saem do `resolve_music` (âncoras do `music.json` sobre a duração real de cada cena) e a mistura,
do `music_mix` do motor ffmpeg (ganho `low`/`mid`, fades, ducking pela voz e limiter), com a voz levada ao alvo de
loudness do vídeo longo. A "voz" aqui é a voz das 66 cenas já somada aos efeitos (`lotes/episodio/sfx.wav`, do
`sfx_quadro.py`), então o ducking segue a fala; os efeitos ficam 17 LU abaixo dela e quase não pesam na chave. A imagem
é a da emenda, sem recodificar. Rodar da raiz do repositório, depois do `emendar.py` e do `sfx_quadro.py`:

    uv run --no-sync python data/episodes/cem-reais-dinheiro-pt/kit/trilha_quadro.py

Saída: `lotes/episodio/cem-reais-quadro-com-voz-sfx-trilha.mp4`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import linha_do_tempo as lt  # noqa: E402
from app.media.constants.loudness_constants import LoudnessConstants  # noqa: E402
from app.pipeline.schemas import MusicPlan  # noqa: E402
from app.pipeline.sound.music import load_music_catalog, resolve_music  # noqa: E402
from app.render.ffmpeg import music_mix  # noqa: E402

EPISODE = HERE.parent
OUT = HERE / "lotes" / "episodio"


def lufs(path: Path) -> float:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def main() -> int:
    scenes, t = [], 0.0
    for s in json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]:
        length = lt.scene_length(s["id"], lt.clean(s["narration"]))
        scenes.append(SimpleNamespace(id=s["id"], narration=s["narration"], start_ms=round(t * 1000), duration_ms=round(length * 1000)))
        t += length
    plan = MusicPlan.model_validate_json((EPISODE / "music.json").read_text(encoding="utf-8"))
    catalog = load_music_catalog(ROOT / "data")
    if catalog is None:
        raise SystemExit("falta o catálogo em data/music/catalog.json")
    music = resolve_music(plan, SimpleNamespace(scenes=scenes), catalog, lambda track: f"assets/{track}.mp3")
    for m in music:
        print(f"  {m.asset_id:22s} {m.start_ms / 1000:6.1f} a {m.end_ms / 1000:6.1f} s  ganho {m.gain_db:+.0f} dB"
              f"  início da faixa {m.track_offset_ms / 1000:5.1f} s{'  (repete)' if m.loop else ''}")
    mixed_voice = OUT / "voz-sfx.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(OUT / "voz.wav"), "-i", str(OUT / "sfx.wav"),
                    "-filter_complex", "[0:a]aformat=sample_rates=48000:channel_layouts=mono[v];"
                    "[1:a]aformat=sample_rates=48000:channel_layouts=mono[e];[v][e]amix=inputs=2:normalize=0[a]",
                    "-map", "[a]", str(mixed_voice)], check=True)
    gain = LoudnessConstants.TARGET_LUFS - lufs(OUT / "voz.wav")  # o render mede só a voz, sem a trilha
    inputs, graph = music_mix(music, EPISODE, 48000, gain, voice_input=1)
    # o limiter do motor corta a −1 dBFS por amostra; depois do AAC o pico real passava de −1 dBTP (−0,7 medido):
    # na prévia, o teto desce para ~−1,5 dBFS
    graph = graph.replace("alimiter=limit=0.89:level=false[a]", "alimiter=limit=0.84:level=false[a]")
    target = OUT / "cem-reais-quadro-com-voz-sfx-trilha.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(OUT / "cem-reais-quadro-com-voz.mp4"), "-i", str(mixed_voice),
                    *inputs, "-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(target)], check=True)
    print(f"{len(music)} trechos de trilha -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
