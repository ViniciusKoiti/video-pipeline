"""A boca do personagem: um trecho de `speech` por palavra, com o tempo que o reconhecedor ouviu (ADR 070).

Sem o arquivo de palavras da cena, a boca cai nos trechos entre os silêncios do WAV, sem texto. Sem I/O.
"""

from __future__ import annotations

import difflib
import re
import unicodedata
from collections.abc import Sequence
from typing import Any

from app.media.narration import strip_pauses
from app.pipeline.constants.kit_studio_constants import KitStudioConstants as Studio
from app.pipeline.models.clip_plane import ClipPlane

Span = tuple[float, float, str]  # início e fim em segundos do vídeo, e o texto (vazio entre silêncios)


def _norm(word: str) -> str:
    return re.sub(
        r"[^a-z0-9]", "", unicodedata.normalize("NFD", word.lower()).encode("ascii", "ignore").decode()
    )


def _spread(script: Sequence[str], begin: float, end: float) -> list[tuple[str, float, float]]:
    """As palavras do roteiro dividem o trecho pelo tamanho de cada uma."""
    sizes = [max(len(_norm(word)), 1) for word in script]
    out, cursor = [], begin
    for word, size in zip(script, sizes, strict=True):
        step = (end - begin) * size / sum(sizes)
        out.append((word, cursor, cursor + step))
        cursor += step
    return out


def align(heard: Sequence[Sequence[Any]], script: Sequence[str]) -> list[tuple[str, float, float]]:
    """As palavras do roteiro com o tempo das ouvidas; onde as listas não batem (número em algarismo, nome
    errado), as palavras do roteiro dividem o trecho ouvido pelo tamanho."""
    out: list[tuple[str, float, float]] = []
    matcher = difflib.SequenceMatcher(
        None, [_norm(w[0]) for w in heard], [_norm(w) for w in script], autojunk=False
    )
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if j1 == j2:
            continue
        if tag == "equal":
            out += [(script[j1 + k], heard[i1 + k][1], heard[i1 + k][2]) for k in range(i2 - i1)]
            continue
        begin = heard[i1][1] if i1 < i2 else (heard[i1 - 1][2] if i1 else 0.0)
        end = heard[i2 - 1][2] if i1 < i2 else (heard[i1][1] if i1 < len(heard) else begin)
        out += _spread(script[j1:j2], begin, end)
    return out


def word_spans(narration: str, rows: Sequence[Sequence[Any]], offset: float) -> list[Span]:
    """Um trecho por palavra do roteiro, em segundos do vídeo (`offset`: onde a cena começa). Palavras
    coladas (intervalo menor que `GLUE_S`) não fecham a boca entre elas."""
    heard = [[re.sub(r"^[^\wÀ-ú]+", "", str(text)), begin, end] for text, begin, end in rows]
    heard = [word for word in heard if _norm(word[0])]
    words: list[Any] = [
        [begin, end, text] for text, begin, end in align(heard, strip_pauses(narration).split())
    ]
    for current, following in zip(words, words[1:], strict=False):
        if following[0] - current[1] < Studio.GLUE_S:
            current[1] = following[0]
    spans: list[Span] = []
    for begin, end, text in words:
        if end - begin > Studio.MIN_WORD_S:
            spans.append((offset + begin, offset + end, text))
    return spans


def silence_spans(silences: Sequence[tuple[float, float]], seconds: float, offset: float) -> list[Span]:
    """Os trechos de fala entre os silêncios do WAV, sem texto."""
    spans, cursor = [], 0.0
    for begin, end in silences:
        if begin - cursor > Studio.MIN_SPEECH_S:
            spans.append((cursor, begin))
        cursor = end
    if seconds - cursor > Studio.MIN_SPEECH_S:
        spans.append((cursor, seconds))
    return [(offset + a, offset + b, "") for a, b in spans]


def speech_for(plane: ClipPlane, spans: Sequence[Span]) -> list[dict[str, Any]]:
    """Os trechos de `speech` do plano, em segundos do plano."""
    start, end = plane.start, plane.start + plane.seconds
    out: list[dict[str, Any]] = []
    for a, b, text in spans:
        a, b = max(a, start), min(b, end - Studio.MIN_WORD_S)
        if b - a > Studio.MIN_SPEECH_S:
            piece = {"atSec": round(a - start, 2), "durationSec": round(b - a, 2)}
            out.append({**piece, **({"text": text} if text else {})})
    return sorted(out, key=lambda piece: piece["atSec"])
