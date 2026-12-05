"""A legenda queimada do Short cortado (ADR 066): a pergunta na abertura, as frases do `captions.srt` do
longo no trecho e a chamada no fecho."""

from __future__ import annotations

from collections.abc import Sequence

from app.media.ass import ass_document, colored
from app.media.captions import parse_srt
from app.media.constants.short_cut_constants import ShortCutConstants
from app.media.models.ass_line import AssLine
from app.media.models.cue import Cue
from app.media.models.short_cut_spec import ShortCutSpec
from app.pipeline.constants.short_cut_constants import ShortCutInputConstants as Constants
from app.pipeline.models.short_cut import ShortCut
from app.pipeline.short.cut_error import ShortCutInputError


def long_cues(srt: str) -> list[Cue]:
    cues, problems = parse_srt(srt)
    if problems:
        raise ShortCutInputError("captions.srt do longo: " + "; ".join(problems[:3]))
    return cues


def window_lines(cues: Sequence[Cue], spec: ShortCutSpec) -> list[AssLine]:
    """Os blocos do trecho, no tempo do Short (a fala começa depois da abertura)."""
    lines = []
    for cue in cues:
        start, end = cue.start_ms / 1000, cue.end_ms / 1000
        if end > spec.start_s + Constants.EDGE_S and start < spec.end_s - Constants.EDGE_S:
            shift = spec.opening_s - spec.start_s
            lines.append(
                AssLine(max(start, spec.start_s) + shift, min(end, spec.end_s) + shift, "Fala", cue.text)
            )
    return readable(lines)


def readable(lines: Sequence[AssLine]) -> list[AssLine]:
    """Bloco curto demais para ler entra no seguinte; se for o último, no anterior."""
    joined: list[AssLine] = []
    pending: AssLine | None = None
    for line in lines:
        if pending is not None:
            line = _merged(pending, line)
            pending = None
        if line.end_s - line.start_s < Constants.MIN_CAPTION_S:
            pending = line
        else:
            joined.append(line)
    if pending is not None:
        joined = [*joined[:-1], _merged(joined[-1], pending)] if joined else [pending]
    return joined


def cut_ass(cut: ShortCut, cues: Sequence[Cue], spec: ShortCutSpec) -> str:
    question = _screen(cut.pergunta_tela, cut.cor_destaque)
    closing = _screen(cut.fecho_tela, cut.cor_destaque)
    body_end = spec.opening_s + spec.body_s
    lines = [
        AssLine(0.0, spec.opening_s - Constants.QUESTION_GAP_S, "Pergunta", question),
        *window_lines(cues, spec),
        AssLine(body_end + Constants.QUESTION_GAP_S, spec.total_s, "Pergunta", closing),
    ]
    styles = ShortCutConstants.SPLIT_STYLES if spec.satisfying else ShortCutConstants.FULL_STYLES
    return ass_document(styles, lines)


def _screen(text: str, accent: str) -> str:
    return colored(text.replace("\n", r"\N"), accent)


def _merged(first: AssLine, second: AssLine) -> AssLine:
    return AssLine(first.start_s, second.end_s, first.style, f"{first.text} {second.text}")
