"""O tempo de cada palavra das falas do Short (ADR 069): cada fala é nivelada, perde o silêncio das pontas e
passa pelo reconhecedor local. `voice/palavras-<narração>.json` guarda o resultado; a fala só é reconhecida
de novo quando o áudio ou o texto mudam, e o arquivo é gravado a cada fala."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from dataclasses import asdict
from pathlib import Path
from typing import Any

from app.media.constants.short_pace_constants import ShortPaceConstants
from app.media.constants.voice_level_constants import VoiceLevelConstants
from app.media.narration import strip_pauses
from app.media.probe import duration_ms
from app.media.voice_edges import trim_edges
from app.media.voice_gain import level_or_gain
from app.media.word_captions import match_words, script_words
from app.pipeline.constants.short_pace_rules_constants import ShortPaceRulesConstants as Rules
from app.pipeline.file_hash import sha256_file
from app.pipeline.voice.speech_review import Heard
from app.providers.alignment.base import TimedWord, WordAligner

Entry = dict[str, Any]


def words_path(folder: Path, stem: str) -> Path:
    return folder / "voice" / Rules.WORDS_FILE.format(stem=stem)


def read_entries(path: Path) -> list[Entry]:
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    lines = data.get("lines") if isinstance(data, dict) else None
    return lines if isinstance(lines, list) else []


def _write(path: Path, entries: Sequence[Entry]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(f".{path.name}.tmp")
    partial.write_text(json.dumps({"lines": list(entries)}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    partial.replace(path)


def prepare_line(wav: Path, folder: Path) -> tuple[Path, str | None]:
    """A cópia nivelada e sem pontas, em `voice/aparadas/`; a voz que já vem nivelada não é nivelada outra
    vez. A nota avisa o ganho direto."""
    note = None
    if wav.parent.name != VoiceLevelConstants.DIRECTORY:
        wav, note = level_or_gain(wav)
    trimmed = folder / "voice" / ShortPaceConstants.TRIMMED_DIRECTORY / wav.name
    return trim_edges(wav, trimmed), note


def line_words(
    aligner: WordAligner, language: str, lines: Sequence[Heard], folder: Path, stem: str,
    report: Callable[[Entry, str | None], None],
) -> list[Entry]:
    """Uma entrada por fala, na ordem, com o que o reconhecedor ouviu e o tempo das palavras da narração."""
    path = words_path(folder, stem)
    before = read_entries(path)
    known = {(e.get("sha256"), e.get("text")): e["recognized"] for e in before}
    entries: list[Entry] = []
    for number, (line_id, text, wav) in enumerate(lines, start=1):
        trimmed, note = prepare_line(wav, folder)
        digest, length = sha256_file(trimmed), duration_ms(trimmed)
        recognized = known.get((digest, text))
        if recognized is None:
            heard = aligner.recognize_words(trimmed, language, prompt=strip_pauses(text))
            recognized = [asdict(word) for word in heard]
        words = match_words(script_words(text), [TimedWord(**w) for w in recognized], length)
        entry = {
            "n": number, "id": line_id, "text": text, "wav": trimmed.relative_to(folder).as_posix(),
            "sha256": digest, "dur_ms": length, "aligner": aligner.info.name, "recognized": recognized,
            "words": [asdict(word) for word in words],
        }
        entries.append(entry)
        _write(path, [*entries, *before[number:]])  # uma queda no meio não perde o que já foi ouvido
        report(entry, note)
    return entries
