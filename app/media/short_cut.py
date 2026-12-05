"""O ffmpeg do Short cortado de um longo (ADR 066): o trecho em vertical e a junção com o personagem na
abertura e no fecho, a legenda queimada e, na tela dividida, o vídeo satisfatório mudo embaixo."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from app.errors import PipelineError
from app.media.constants.short_cut_constants import ShortCutConstants as Constants
from app.media.models.short_cut_spec import ShortCutSpec


class ShortCutError(PipelineError, RuntimeError):
    pass


def body_graph(spec: ShortCutSpec) -> str:
    if spec.satisfying is not None:
        return Constants.SPLIT_BODY
    band = Constants.WHOLE_BAND if spec.whole_width else Constants.WIDENED_BAND
    if spec.bottom_crop:
        band = f"crop=iw:ih*{1 - spec.bottom_crop:.2f}:0:0,{band}"
    return Constants.FULL_BODY.replace("{band}", band)


def body_command(spec: ShortCutSpec, out: Path) -> list[str]:
    fade_out = f"afade=t=out:st={spec.body_s - Constants.FADE_OUT_S:.2f}:d={Constants.FADE_OUT_S}"
    return [
        *Constants.FFMPEG, "-ss", str(spec.start_s), "-t", f"{spec.body_s:.2f}", "-i", str(spec.source),
        "-filter_complex", body_graph(spec), "-map", "[v]", "-map", "0:a",
        "-af", f"afade=t=in:d={Constants.FADE_IN_S},{fade_out}",
        *Constants.VIDEO, "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out),
    ]


def join_graph(spec: ShortCutSpec, ass_name: str) -> str:
    """Personagem (abertura), trecho do longo, personagem (fecho); depois o satisfatório e a legenda."""
    split = spec.satisfying is not None
    cast = Constants.NORM + (Constants.SPLIT_CHARACTER if split else "")
    norm, sound, opening = Constants.NORM, Constants.SOUND, spec.opening_s
    graph = (
        f"[0:v]trim=0:{opening},setpts=PTS-STARTPTS,{cast}[v0];"
        f"[0:a]atrim=0:{opening},asetpts=PTS-STARTPTS,{sound}[a0];"
        f"[1:v]{norm}[v1];[1:a]{sound}[a1];"
        f"[0:v]trim=start={opening},setpts=PTS-STARTPTS,{cast}[v2];"
        f"[0:a]atrim=start={opening},asetpts=PTS-STARTPTS,{sound}[a2];"
        "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[topo][a];"
    )
    if split:
        graph += (
            f"[2:v]{norm},{Constants.SPLIT_SATISFYING},trim=0:{spec.total_s:.3f},setpts=PTS-STARTPTS[baixo];"
            "[topo][baixo]vstack[tela];"
        )
    else:
        graph += "[topo]null[tela];"
    return graph + f"[tela]subtitles={ass_name}:fontsdir={Constants.FONTS_DIR}[vs]"


def join_command(spec: ShortCutSpec, body: Path, ass_name: str, out: Path) -> list[str]:
    inputs = ["-i", str(spec.character), "-i", str(body)]
    if spec.satisfying is not None:  # em laço: o clipe pode ser mais curto que o Short
        inputs += ["-stream_loop", "-1", "-i", spec.satisfying]
    return [
        *Constants.FFMPEG, *inputs, "-filter_complex", join_graph(spec, ass_name),
        "-map", "[vs]", "-map", "[a]", "-t", f"{spec.total_s:.3f}", *Constants.VIDEO,
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", str(out),
    ]


def render_cut(spec: ShortCutSpec, ass_text: str, out: Path) -> Path:
    """Monta em pasta temporária ao lado do destino e só então move: falha não deixa MP4 pela metade.
    A legenda fica ao lado, com o nome do vídeo, e é lida a partir da pasta do Short."""
    ass = out.with_suffix(".ass")
    ass.write_text(ass_text, encoding="utf-8")
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".corte-") as work:
        body, partial = Path(work) / "corpo-vertical.mp4", Path(work) / out.name
        _run(body_command(spec, body), out.parent)
        _run(join_command(spec, body, ass.name, partial), out.parent)
        partial.replace(out)
    return ass


def _run(command: list[str], folder: Path) -> None:
    result = subprocess.run(command, cwd=folder, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise ShortCutError(f"ffmpeg falhou no corte: {result.stderr.strip()[-600:]}")
