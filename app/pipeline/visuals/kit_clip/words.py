"""As palavras da voz de uma cena com o tempo de cada uma, para a boca do personagem do kit (ADR 070).

A boca segue o texto de cada trecho de `speech`; o trecho mais curto que sincroniza bem é uma palavra. O
arquivo leva o nome do WAV: voz nova, arquivo novo, e a cena já ouvida não é ouvida de novo.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.pipeline.atomic_files import write_atomic
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.providers.alignment.base import WordAligner


def words_path(kit: Path, wav: Path) -> Path:
    return kit / Constants.WORDS_DIRECTORY / f"{wav.stem}.json"


def scene_words(
    aligner: WordAligner, language: str, scene_id: str, wav: Path, kit: Path
) -> tuple[list[Any], bool]:
    """As linhas `[texto, início, fim]` em segundos e se a cena foi ouvida agora (ou já estava gravada)."""
    target = words_path(kit, wav)
    if target.is_file():
        rows: list[Any] = json.loads(target.read_text(encoding="utf-8"))["words"]
        return rows, False
    heard = aligner.recognize_words(wav, language)
    rows = [[word.text, round(word.start_ms / 1000, 3), round(word.end_ms / 1000, 3)] for word in heard]
    data = {"scene": scene_id, "wav": wav.name, "words": rows}
    write_atomic(target, (json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode())
    return rows, True
