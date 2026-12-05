"""A narração do Short montada no ritmo do `pausas.json` (ADR 069): `narracao-final.wav` e
`tempos-final.json`, que a cena lê. Parte das falas preparadas por `vp short palavras`."""

from __future__ import annotations

import json
import tempfile
import wave
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from app.errors import PipelineError
from app.media.short_pace import after_silence, frames_of, moved, pause_edits, retimed, silences_ms
from app.pipeline.constants.short_pace_rules_constants import ShortPaceRulesConstants as Rules
from app.pipeline.file_hash import sha256_file
from app.pipeline.models.short_pace import ShortPace
from app.pipeline.short.words import Entry, read_entries, words_path


class ShortPaceInputError(PipelineError, ValueError):
    """Falta o tempo das palavras, ele envelheceu, ou o `pausas.json` aponta para o que não existe."""


def load_pace(path: Path) -> ShortPace:
    try:
        return ShortPace.model_validate_json(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise ShortPaceInputError(f"{path.name}: não foi possível ler ({error})") from error
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(map(str, first["loc"])) or "arquivo"
        raise ShortPaceInputError(f"{path.name}: {where}: {first['msg']}") from error


def prepared_lines(folder: Path, stem: str, spoken: Sequence[tuple[str, str]]) -> list[Entry]:
    """As falas de `vp short palavras`, conferidas contra a narração atual e o áudio na pasta."""
    entries = read_entries(words_path(folder, stem))
    if [entry.get("text") for entry in entries] != [text for _, text in spoken]:
        raise ShortPaceInputError("o tempo das palavras não bate com a narração: rode `vp short palavras`")
    for entry in entries:
        wav = folder / entry["wav"]
        if not wav.is_file() or sha256_file(wav) != entry["sha256"]:
            raise ShortPaceInputError(f"{entry['id']}: o áudio mudou: rode `vp short palavras` de novo")
    return entries


def check_references(plan: ShortPace, entries: Sequence[Entry]) -> None:
    unknown = sorted({n for n in plan.depois_ms if n > len(entries)}
                     | {p.fala for p in plan.pausas if p.fala > len(entries)}
                     | {c.fala for c in plan.comecos if c.fala > len(entries)})
    if unknown:
        raise ShortPaceInputError(f"pausas.json cita fala que não existe: {unknown} (são {len(entries)})")
    for fix in plan.comecos:
        if fix.palavra not in [word["text"] for word in entries[fix.fala - 1]["words"]]:
            raise ShortPaceInputError(f"pausas.json: a fala {fix.fala} não tem a palavra {fix.palavra!r}")


def _line(
    entry: Entry, folder: Path, plan: ShortPace, offset: int, scratch: Path
) -> tuple[bytes, dict[str, Any], list[str]]:
    number, wav = entry["n"], folder / entry["wav"]
    wanted = {p.ordem: p.ms for p in plan.pausas if p.fala == number}
    found = silences_ms(wav)
    notes = [f"a fala {number} tem {len(found)} silêncio(s): a pausa de ordem {order} não existe"
             for order in sorted(wanted) if order >= len(found)]
    edits = pause_edits(found, plan.pausa_ms, wanted)
    frames, length = retimed(wav, edits, plan.velocidade, scratch)
    starts = {c.palavra: c.ms for c in plan.comecos if c.fala == number}
    words = []
    for word in entry["words"]:
        begin = after_silence(starts.get(word["text"], word["start_ms"]), found)
        end = max(begin, word["end_ms"])
        words.append({"text": word["text"], "start_ms": moved(begin, edits, offset, plan.velocidade),
                      "end_ms": moved(end, edits, offset, plan.velocidade)})
    return frames, {"n": number, "inicio": offset, "fim": offset + length, "palavras": words}, notes


def pace_notes(scenes: Sequence[Mapping[str, Any]], total_ms: int) -> list[str]:
    """O que a regra de forma do Short pede e o resultado não cumpre."""
    words = [word for scene in scenes for word in scene["palavras"]]
    if not words:
        return []
    spoken_ms = words[-1]["end_ms"] - words[0]["start_ms"]
    notes = []
    if spoken_ms > 0:
        rate = len(words) * 1000 / spoken_ms
        if not Rules.MIN_WORDS_PER_S <= rate <= Rules.MAX_WORDS_PER_S:
            notes.append(f"ritmo de {rate:.2f} palavras/s, fora da faixa de {Rules.MIN_WORDS_PER_S} a "
                         f"{Rules.MAX_WORDS_PER_S}")
    tail = total_ms - words[-1]["end_ms"]
    if tail > Rules.MAX_TAIL_MS:
        notes.append(f"{tail} ms depois da última palavra (a regra é até {Rules.MAX_TAIL_MS})")
    return notes


def pace_narration(
    folder: Path, entries: Sequence[Entry], plan: ShortPace, out_dir: Path
) -> tuple[int, list[dict[str, Any]], list[str]]:
    """Grava o áudio e os tempos em `out_dir` e devolve a duração, as falas e os avisos."""
    check_references(plan, entries)
    formats = set()
    for entry in entries:
        with wave.open(str(folder / entry["wav"]), "rb") as reader:
            params = reader.getparams()
            formats.add((params.nchannels, params.sampwidth, params.framerate))
    if len(formats) != 1:
        raise ShortPaceInputError("as falas têm formatos de áudio diferentes: rode `vp short voz` de novo")
    channels, width, rate = formats.pop()

    def silence(ms: int) -> bytes:
        return bytes(frames_of(ms, rate, channels * width))

    out_dir.mkdir(parents=True, exist_ok=True)
    blocks, scenes, notes, offset = [silence(plan.abertura_ms)], [], [], plan.abertura_ms
    with tempfile.TemporaryDirectory(dir=out_dir, prefix=".ritmo-") as scratch:
        for entry in entries:
            frames, scene, found = _line(entry, folder, plan, offset, Path(scratch))
            after = plan.depois_ms.get(entry["n"], plan.pausa_ms)
            blocks.append(frames + silence(after))
            scenes.append(scene)
            notes += found
            offset = scene["fim"] + after
        audio = Path(scratch) / Rules.AUDIO_FILE
        with wave.open(str(audio), "wb") as writer:
            writer.setnchannels(channels)
            writer.setsampwidth(width)
            writer.setframerate(rate)
            writer.writeframes(b"".join(blocks))
        times = Path(scratch) / Rules.TIMES_FILE
        times.write_text(json.dumps({"total_ms": offset, "cenas": scenes}, ensure_ascii=False, indent=1))
        audio.replace(out_dir / Rules.AUDIO_FILE)
        times.replace(out_dir / Rules.TIMES_FILE)
    return offset, scenes, [*notes, *pace_notes(scenes, offset)]
