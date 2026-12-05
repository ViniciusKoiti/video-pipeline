"""O grafo de áudio da montagem final: a trilha por baixo da voz (ADR 030) e o teto de pico (ADR 067)."""

from __future__ import annotations

from pathlib import Path

from app.pipeline.schemas import EpisodeMusic
from app.render.constants.ffmpeg_constants import FfmpegConstants as Constants


def limiter(ceiling_db: float | None) -> str:
    """Sem teto declarado, o limitador do projeto (~−1 dBFS), escrito como sempre para o áudio em cache
    continuar valendo; com ele, o mesmo filtro no teto pedido. É teto de amostra: o AAC ainda pode passar
    alguns décimos, e quem mede é o `vp audio`."""
    if ceiling_db is None:
        return Constants.LIMITER
    return f"alimiter=limit={10 ** (ceiling_db / 20):.4f}:level=false"


def music_mix(
    music: list[EpisodeMusic],
    episode_dir: Path,
    sample_rate: int,
    voice_gain_db: float,
    voice_input: int = 1,
    ceiling_db: float | None = None,
) -> tuple[list[str], str]:
    """Entradas do ffmpeg (a partir da `voice_input + 1`: a voz vem antes) e o grafo que põe cada trecho da
    trilha no lugar, com fade e ganho, e mistura com a voz levada ao alvo de loudness.
    Saída no rótulo `[a]`."""
    fmt = f"aformat=sample_rates={sample_rate}:channel_layouts=stereo"
    inputs: list[str] = []
    chains = []
    for i, cue in enumerate(music):
        inputs += [*(["-stream_loop", "-1"] if cue.loop else []), "-i", str(episode_dir / cue.media)]
        length = (cue.end_ms - cue.start_ms) / 1000
        steps = [
            f"atrim=start={cue.track_offset_ms / 1000:.3f}:duration={length:.3f}",
            "asetpts=PTS-STARTPTS",
            fmt,
            f"volume={cue.gain_db:.1f}dB",
        ]
        if cue.fade_in_ms:
            steps.append(f"afade=t=in:st=0:d={cue.fade_in_ms / 1000:.3f}")
        if cue.fade_out_ms:
            fade = cue.fade_out_ms / 1000
            steps.append(f"afade=t=out:st={length - fade:.3f}:d={fade:.3f}")
        steps.append(f"adelay={cue.start_ms}:all=1")
        chains.append(f"[{voice_input + 1 + i}:a]{','.join(steps)}[m{i}]")
    labels = "".join(f"[m{i}]" for i in range(len(music)))
    bus = f"{labels}amix=inputs={len(music)}:normalize=0[bus]" if len(music) > 1 else f"{labels}anull[bus]"
    graph = [
        *chains,
        bus,
        f"[{voice_input}:a]{fmt},volume={voice_gain_db:.2f}dB,asplit=2[voice][key]",
        f"[bus][key]{Constants.DUCKING}[ducked]",
        f"[voice][ducked]amix=inputs=2:normalize=0:duration=first,{limiter(ceiling_db)}[a]",
    ]
    return inputs, ";".join(graph)
