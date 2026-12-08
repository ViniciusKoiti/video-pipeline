"""Emenda os lotes renderizados do inferior-aos-outros num vídeo só, com a voz do Caio (Azure) e a trilha (`music.json`).

1. Lê `renders.txt` (do `renderizar_lotes.sh`: "<lote> <mp4>", na ordem do vídeo) e emenda os MP4 mudos sem
   recodificar.
2. Junta a voz das 33 cenas na ordem do `scenes.json`, pelos mesmos WAVs que deram o tempo dos lotes (`voice/paced/`
   se houver, senão `voice/`), e confere que a soma bate com a imagem.
3. Mistura a trilha como o render do pipeline: trechos do `resolve_music` (âncoras sobre a duração real de cada cena)
   e mistura do `music_mix` (ganho, fades, ducking pela voz e limiter), com a voz levada ao alvo de loudness.

Rodar da raiz do repositório, depois do render dos lotes:

    uv run --no-sync python data/episodes/inferior-aos-outros/kit/emendar.py

Saída: `lotes/episodio/inferior-aos-outros-previa.mp4` (mais `voz.wav` e `lista.txt`). A cauda da tela final
(`end_tail_ms` do `music.json`, PR #244) entra como silêncio na voz e trilha sozinha na imagem do último lote.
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

from app.media.constants.loudness_constants import LoudnessConstants  # noqa: E402
from app.pipeline.schemas import MusicPlan  # noqa: E402
from app.pipeline.sound.music import load_music_catalog, resolve_music  # noqa: E402
from app.render.ffmpeg import music_mix  # noqa: E402

EPISODE = HERE.parent
OUT = HERE / "lotes" / "episodio"
ORDEM = ["abertura", "bloco1", "bloco2", "bloco3", "bloco4", "fecho"]


def duracao(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout)


def lufs(path: Path) -> float:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def voz_da_cena(sid: str) -> Path:
    """O mesmo WAV que deu o tempo do lote no montar_lotes.py: `voice/paced/` se houver, senão `voice/`; o mais recente."""
    for pasta in (EPISODE / "voice" / "paced", EPISODE / "voice"):
        wavs = sorted(pasta.glob(f"{sid}-*.wav"), key=lambda p: p.stat().st_mtime) if pasta.is_dir() else []
        if wavs:
            return wavs[-1]
    raise SystemExit(f"falta o WAV da cena {sid}")


def main() -> int:
    renders = dict(line.split(" ", 1) for line in (HERE / "renders.txt").read_text().splitlines()
                   if line and not line.startswith("kit "))
    faltam = [lote for lote in ORDEM if lote not in renders]
    if faltam:
        raise SystemExit(f"faltam os renders de {faltam} em renders.txt")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "lista.txt").write_text("".join(f"file '{renders[lote]}'\n" for lote in ORDEM), encoding="utf-8")
    cenas = json.loads((EPISODE / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    wavs = [voz_da_cena(s["id"]) for s in cenas]
    (OUT / "voz-lista.txt").write_text("".join(f"file '{w}'\n" for w in wavs), encoding="utf-8")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "voz-lista.txt"),
                    "-ar", "48000", "-ac", "1", str(OUT / "voz.wav")], check=True)
    imagem = sum(duracao(Path(renders[lote])) for lote in ORDEM)
    voz = duracao(OUT / "voz.wav")
    plano = MusicPlan.model_validate_json((EPISODE / "music.json").read_text(encoding="utf-8"))
    cauda = plano.end_tail_ms / 1000  # a tela final só com a trilha (emenda de 2026-11-23 da ADR 030)
    print(f"imagem {imagem:.2f} s, voz {voz:.2f} s + cauda {cauda:.1f} s (diferença {imagem - voz - cauda:+.2f} s)")
    if abs(imagem - voz - cauda) > 0.5:
        raise SystemExit("imagem e voz + cauda não batem (mais de 0,5 s): conferir os lotes contra a voz")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(OUT / "voz.wav"), "-af", f"apad=pad_dur={cauda}",
                    str(OUT / "voz-com-cauda.wav")], check=True)

    roteiro, t = [], 0.0
    for s, w in zip(cenas, wavs, strict=True):
        d = duracao(w)
        roteiro.append(SimpleNamespace(id=s["id"], narration=s["narration"], start_ms=round(t * 1000), duration_ms=round(d * 1000)))
        t += d
    catalogo = load_music_catalog(ROOT / "data")
    if catalogo is None:
        raise SystemExit("falta o catálogo em data/music/catalog.json")
    trilha = resolve_music(plano, SimpleNamespace(scenes=roteiro), catalogo, lambda faixa: f"assets/{faixa}.mp3")
    for m in trilha:
        print(f"  {m.asset_id:28s} {m.start_ms / 1000:6.1f} a {m.end_ms / 1000:6.1f} s  ganho {m.gain_db:+.0f} dB"
              f"  início da faixa {m.track_offset_ms / 1000:5.1f} s{'  (repete)' if m.loop else ''}")
    ganho = LoudnessConstants.TARGET_LUFS - lufs(OUT / "voz.wav")  # o render mede só a voz, sem a trilha
    entradas, grafo = music_mix(trilha, EPISODE, 48000, ganho, voice_input=1)
    grafo = grafo.replace("alimiter=limit=0.89:level=false[a]", "alimiter=limit=0.84:level=false[a]")  # ~−1,5 dBTP depois do AAC
    alvo = OUT / "inferior-aos-outros-previa.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "lista.txt"),
                    "-i", str(OUT / "voz-com-cauda.wav"), *entradas, "-filter_complex", grafo, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(alvo)],
                   check=True)
    print(f"{len(cenas)} cenas, {len(ORDEM)} lotes, {len(trilha)} trechos de trilha -> {alvo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
