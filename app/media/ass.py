"""Legenda ASS queimada no vídeo vertical (ADR 066): tempo, cores do texto de tela e o documento."""

from __future__ import annotations

from collections.abc import Sequence

from app.media.constants.ass_constants import AssConstants
from app.media.models.ass_line import AssLine
from app.media.models.ass_style import AssStyle


def ass_time(seconds: float) -> str:
    """`h:mm:ss.cc`; arredonda antes de dividir, para nunca sair `0:00:60.00`."""
    hours, rest = divmod(round(max(seconds, 0.0), 2), 3600)
    minutes, rest = divmod(rest, 60)
    return f"{int(hours)}:{int(minutes):02d}:{rest:05.2f}"


def colored(text: str, accent: str) -> str:
    """`{A}` passa à cor de destaque (`#rrggbb`) e `{B}` volta ao branco; o ASS escreve a cor em BGR."""
    bgr = (accent[5:7] + accent[3:5] + accent[1:3]).upper()
    code = rf"{{\c&H{bgr}&}}"
    return text.replace(AssConstants.ACCENT_MARK, code).replace(AssConstants.WHITE_MARK, AssConstants.WHITE)


def ass_document(styles: Sequence[AssStyle], lines: Sequence[AssLine]) -> str:
    declared = "".join(_style_line(style) for style in styles)
    events = "\n".join(
        f"Dialogue: 0,{ass_time(line.start_s)},{ass_time(line.end_s)},{line.style},,0,0,0,,{line.text}"
        for line in lines
    )
    return f"{AssConstants.HEADER}{declared}{AssConstants.EVENTS}{events}\n"


def _style_line(style: AssStyle) -> str:
    anchor = AssConstants.BOTTOM_CENTER if style.from_bottom else AssConstants.TOP_CENTER
    return (
        f"Style: {style.name},{style.font},{style.size},{AssConstants.COLOURS},{style.outline},1,{anchor},"
        f"{style.margin_left},{style.margin_right},{style.margin_v},1\n"
    )
