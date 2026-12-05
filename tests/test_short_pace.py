"""ADR 069: `vp short palavras` e `vp short ritmo`; WAVs sintéticos, reconhecedor falso, sem rede."""

from __future__ import annotations

import array
import json
import math
import wave
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.cli import HANDLERS, build_parser
from app.commands.errors import run as handled
from app.media import voice_gain
from app.media.probe import duration_ms
from app.media.short_pace import after_silence, moved, pause_edits
from app.media.voice_edges import VoiceEdgesError, trim_edges
from app.media.voice_level import VoiceLevelError
from app.pipeline.models.short_pace import ShortPace
from app.pipeline.short.pace import pace_notes
from app.providers.alignment.base import TimedWord
from app.providers.base import ProviderInfo
from app.storage.json_files import JsonFileStore

RATE = 48000
TEXTS = ["O forno custa caro.", "Antes de pagar, pergunte."]


def tone(path: Path, *parts: tuple[float, bool]) -> Path:
    """WAV mono de 16 bits: cada parte é (segundos, com som)."""
    samples = array.array("h")
    for seconds, loud in parts:
        count = int(seconds * RATE)
        samples.extend(int(8000 * math.sin(i * 0.06)) if loud else 0 for i in range(count))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as writer:
        writer.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        writer.writeframes(samples.tobytes())
    return path


def test_the_edges_are_trimmed_with_a_short_margin(tmp_path: Path) -> None:
    source = tone(tmp_path / "a.wav", (0.5, False), (1.0, True), (0.5, False))
    assert duration_ms(trim_edges(source, tmp_path / "b.wav")) == pytest.approx(1120, abs=5)
    assert duration_ms(source) == pytest.approx(2000, abs=5)
    with pytest.raises(VoiceEdgesError, match="não há fala"):
        trim_edges(tone(tmp_path / "mudo.wav", (0.3, False)), tmp_path / "c.wav")


def test_a_line_the_leveler_refuses_gets_a_direct_gain_and_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(source: Path) -> Path:
        raise VoiceLevelError("volume nivelado fora do alvo")

    monkeypatch.setattr(voice_gain, "level_voice", refuse)
    source = tone(tmp_path / "curta.wav", (1.0, True))
    out, note = voice_gain.level_or_gain(source)
    assert out == tmp_path / "gain" / "curta-gain.wav" and out.is_file()
    assert note is not None and "ganho direto de" in note and "fora do alvo" in note
    with pytest.raises(VoiceLevelError):  # sem nada para medir, vale a recusa do nivelador
        voice_gain.level_or_gain(tone(tmp_path / "muda.wav", (1.0, False)))


def test_pauses_are_shortened_stretched_only_on_request_and_words_follow() -> None:
    found = [(1000, 1600), (2000, 2100)]
    edits = pause_edits(found, 170, {1: 300})
    assert edits == [(1085, 1515, 0), (2050, 2050, 200)]
    assert moved(500, edits, 450, 1.0) == 950
    assert moved(1800, edits, 0, 1.0) == 1800 - 430
    assert moved(2200, edits, 0, 1.10) == int((2200 - 430 + 200) / 1.10)
    assert pause_edits([(2000, 2100)], 170, {}) == []
    assert after_silence(1100, found) == 1600 and after_silence(1030, found) == 1030


@pytest.mark.parametrize(
    "plan",
    [
        {"velocidade": 2.0},
        {"pausa": 100},
        {"pausas": [{"fala": 1, "ordem": 0, "ms": 10}, {"fala": 1, "ordem": 0, "ms": 20}]},
        {"depois_ms": {"0": 100}},
    ],
)
def test_the_pace_file_refuses_what_it_cannot_honour(plan: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        ShortPace.model_validate_json(json.dumps(plan))


def test_the_form_rule_warns_about_slow_speech_and_a_long_tail() -> None:
    words = [{"text": "a", "start_ms": 0, "end_ms": 400}, {"text": "b", "start_ms": 600, "end_ms": 1000}]
    notes = pace_notes([{"palavras": words}], 1900)
    assert "2.00 palavras/s" in notes[0] and "900 ms depois" in notes[1]


# --- os comandos, pelo caminho real -------------------------------------------------------------------------


class Ears:
    info = ProviderInfo(name="ouvido-falso", remote=False, usd_per_call=0)

    def __init__(self) -> None:
        self.heard: list[str] = []

    def recognize_words(self, audio: Path, language: str, prompt: str = "") -> list[TimedWord]:
        self.heard.append(prompt)
        words = prompt.split()
        step = duration_ms(audio) // len(words)
        return [TimedWord(text=w, start_ms=i * step, end_ms=(i + 1) * step) for i, w in enumerate(words)]


def make(tmp_path: Path) -> tuple[Path, Path, SimpleNamespace]:
    root = tmp_path / "episodes"
    folder = root / "faroeste"
    lines = []
    for number, text in enumerate(TEXTS, 1):
        # em voice/leveled/, como a voz clonada: o teste não depende do nivelador
        name = f"voice/leveled/f{number}.wav"
        tone(folder / name, (0.2, False), (0.5, True), (0.6, False), (0.5, True), (0.2, False))
        lines.append({"scene": f"f{number}", "text": text, "wav": name})
    narration = folder / "narracao.json"
    spoken = [{"scene": f"f{n}", "text": text} for n, text in enumerate(TEXTS, 1)]
    narration.write_text(json.dumps({"language": "pt-BR", "lines": spoken}), encoding="utf-8")
    (folder / "narracao.voz.json").write_text(json.dumps({"lines": lines}), encoding="utf-8")
    return folder, narration, SimpleNamespace(store=JsonFileStore(root), speech_checker=Ears())


def verb(context: SimpleNamespace, name: str, folder: Path, narration: Path, *extra: str) -> int:
    args = build_parser().parse_args(["short", name, str(folder), str(narration), *extra])
    return handled("vp short", lambda: HANDLERS["short"](args, context))  # type: ignore[arg-type]


def pausas(folder: Path, **plan: object) -> None:
    (folder / "pausas.json").write_text(json.dumps(plan), encoding="utf-8")


def test_the_words_are_heard_once_and_the_pace_writes_what_the_scene_reads(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder, narration, context = make(tmp_path)
    assert verb(context, "palavras", folder, narration) == 0
    assert verb(context, "palavras", folder, narration) == 0
    assert context.speech_checker.heard == TEXTS  # a segunda volta usa o que está guardado
    pausas(folder, velocidade=1.1, abertura_ms=450, depois_ms={"2": 1600},
           pausas=[{"fala": 1, "ordem": 0, "ms": 900}, {"fala": 2, "ordem": 5, "ms": 100}])
    out = folder / "short-v1"
    assert verb(context, "ritmo", folder, narration, "--saida", str(out)) == 0
    times = json.loads((out / "tempos-final.json").read_text())
    first, second = times["cenas"]
    assert first["inicio"] == 450 and second["inicio"] == first["fim"] + 170
    assert times["total_ms"] == second["fim"] + 1600
    assert duration_ms(out / "narracao-final.wav") == pytest.approx(times["total_ms"], abs=5)
    assert [w["text"] for w in first["palavras"]] == TEXTS[0].split()
    assert (first["fim"] - first["inicio"]) > (second["fim"] - second["inicio"])  # a pausa pedida na 1ª
    printed = capsys.readouterr().out
    assert "a fala 2 tem 1 silêncio(s): a pausa de ordem 5 não existe" in printed
    assert not [p for p in out.iterdir() if p.name.startswith(".ritmo-")]


@pytest.mark.parametrize(
    ("plan", "message"),
    [
        ({"depois_ms": {"3": 100}}, "fala que não existe"),
        ({"comecos": [{"fala": 1, "palavra": "pote", "ms": 10}]}, "não tem a palavra"),
    ],
)
def test_the_pace_refuses_what_points_nowhere(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], plan: dict[str, object], message: str
) -> None:
    folder, narration, context = make(tmp_path)
    assert verb(context, "palavras", folder, narration) == 0
    pausas(folder, **plan)
    assert verb(context, "ritmo", folder, narration) == 1
    assert message in capsys.readouterr().err
    assert not (folder / "narracao-final.wav").exists()


def test_the_pace_refuses_words_older_than_the_voice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder, narration, context = make(tmp_path)
    pausas(folder)
    assert verb(context, "ritmo", folder, narration) == 1
    assert "rode `vp short palavras`" in capsys.readouterr().err
    assert verb(context, "palavras", folder, narration) == 0
    tone(folder / "voice" / "aparadas" / "f1.wav", (0.4, True))
    assert verb(context, "ritmo", folder, narration) == 1
    assert "o áudio mudou" in capsys.readouterr().err
