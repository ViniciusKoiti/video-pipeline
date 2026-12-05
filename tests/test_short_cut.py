"""ADR 066: `vp short cortar`; clipes sintéticos de poucos segundos, sem rede."""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from pydantic import ValidationError

from app.cli import HANDLERS, build_parser
from app.commands import short_cortar
from app.commands.errors import run as handled
from app.media.ass import ass_time, colored
from app.media.constants.short_cut_constants import ShortCutConstants
from app.media.models.ass_line import AssLine
from app.media.models.cue import Cue
from app.media.models.short_cut_spec import ShortCutSpec
from app.media.probe import dimensions, duration_ms
from app.media.short_cut import body_graph, join_graph
from app.pipeline.governance.gate_stamps import gate_hash
from app.pipeline.models.short_cut import ShortCut
from app.pipeline.schemas import Decision, ReviewEntry, Step
from app.pipeline.short.cut_captions import cut_ass, readable, window_lines
from app.storage.json_files import JsonFileStore, JsonReviewGate

LONG, SHORT = "longo-teste", "longo-teste-short"
SRT = """1
00:00:00,000 --> 00:00:01,000
Antes do trecho.

2
00:00:01,000 --> 00:00:02,000
Primeira frase do corte.

3
00:00:02,000 --> 00:00:02,600
Segunda frase.

4
00:00:03,100 --> 00:00:04,000
Depois do trecho.
"""
CUT: dict[str, Any] = {
    "longo": LONG,
    "cenas": "S02–S03",
    "pergunta_tela": "Como era\nem {A}Roma{B}?",
    "fecho_tela": "O resto está no {A}canal{B}",
    "saida": "short-teste-pt.mp4",
}


def spec(**changes: Any) -> ShortCutSpec:
    base: dict[str, Any] = {
        "source": Path("longo.mp4"), "start_s": 1.0, "end_s": 3.0, "character": Path("personagem.mp4"),
        "opening_s": 0.6, "closing_s": 0.6,
    }
    return ShortCutSpec(**{**base, **changes})


def test_the_screen_time_never_shows_sixty_seconds() -> None:
    assert ass_time(0) == "0:00:00.00" and ass_time(75.5) == "0:01:15.50"
    assert ass_time(59.999) == "0:01:00.00" and ass_time(3661.25) == "1:01:01.25"
    assert ass_time(-0.1) == "0:00:00.00"


def test_the_accent_colour_goes_to_the_screen_in_bgr() -> None:
    assert colored("em {A}Roma{B}?", "#d9a441") == r"em {\c&H41A4D9&}Roma{\c&HFFFFFF&}?"


@pytest.mark.parametrize(
    "change",
    [
        {"fonte": "previa"},
        {"motivo_da_previa": "sem motivo para usar"},
        {"satisfatorio": "assets/torno.mp4", "enquadramento": "inteiro"},
        {"satisfatorio": "../fora.mp4"},
        {"saida": "com espaço.mp4"},
        {"cenas": "212,3-279"},
        {"inicio": 212.3},
    ],
)
def test_the_cut_file_refuses_what_it_cannot_honour(change: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        ShortCut.model_validate({**CUT, **change})


def test_the_captions_of_the_window_move_to_the_time_of_the_short() -> None:
    cues = [Cue(0, 1000, "Antes."), Cue(900, 2000, "Entra no corte."), Cue(2000, 3500, "Sai no fim.")]
    lines = window_lines(cues, spec())
    assert [(line.text, round(line.start_s, 2), round(line.end_s, 2)) for line in lines] == [
        ("Entra no corte.", 0.6, 1.6),
        ("Sai no fim.", 1.6, 2.6),
    ]


def test_a_block_too_short_to_read_joins_a_neighbour_even_at_the_end() -> None:
    def line(start: float, end: float, text: str) -> AssLine:
        return AssLine(start, end, "Fala", text)

    joined = readable([line(0, 0.2, "Ei."), line(0.2, 2, "Olha isso."), line(2, 2.3, "Já.")])
    assert joined == [line(0, 2.3, "Ei. Olha isso. Já.")]
    assert readable([line(0, 0.2, "Só.")]) == [line(0, 0.2, "Só.")]


def test_the_full_screen_caption_grows_up_from_the_safe_area() -> None:
    full = cut_ass(ShortCut.model_validate(CUT), [Cue(1000, 2000, "Fala.")], spec())
    fala = next(row for row in full.splitlines() if row.startswith("Style: Fala,")).split(",")
    assert fala[-5:] == ["2", "90", "140", "500", "1"]  # base-centro: termina em y=1420, 140 à direita
    assert r"Como era\Nem {\c&H41A4D9&}Roma" in full
    split = cut_ass(ShortCut.model_validate(CUT), [], spec(satisfying="assets/torno.mp4"))
    fala = next(row for row in split.splitlines() if row.startswith("Style: Fala,"))
    assert fala.endswith(",8,90,90,800,1")


def test_the_graphs_change_with_the_framing_and_the_split_screen() -> None:
    assert "scale=-2:810,crop=1080:810" in body_graph(spec())
    whole = body_graph(spec(whole_width=True, bottom_crop=0.14))
    assert "[b]crop=iw:ih*0.86:0:0,scale=1080:-2[faixa]" in whole
    split = spec(satisfying="assets/torno.mp4")
    assert "overlay=0:176" in body_graph(split)
    assert "vstack[tela]" in join_graph(split, "a.ass") and "vstack" not in join_graph(spec(), "a.ass")


# --- o comando, pelo caminho real ---------------------------------------------------------------------------


def clip(path: Path, size: str, seconds: float, tone: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    audio = ["-f", "lavfi", "-i", f"sine=frequency=440:duration={seconds}"] if tone else []
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s={size}:r=30:d={seconds}",
         *audio, "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-shortest" if tone else "-an", str(path)],
        check=True,
    )


def make(tmp_path: Path, cut: dict[str, Any]) -> tuple[Path, SimpleNamespace]:
    root = tmp_path / "episodes"
    long, folder = root / LONG, root / SHORT
    clip(long / "renders" / "final.mp4", "640x360", 4.0)
    (long / "captions.srt").write_text(SRT, encoding="utf-8")
    scenes = [
        {"id": f"S0{n}", "start_ms": (n - 1) * 1000, "duration_ms": 1000, "narration": "Frase.",
         "audio": f"voice/S0{n}.wav", "asset_id": "mapa", "image": "assets/mapa.png"}
        for n in range(1, 5)
    ]
    (long / "episode.json").write_text(
        json.dumps({"episode_id": LONG, "title": "Longo", "language": "pt-BR", "scenes": scenes,
                    "captions": "captions.srt"}),
        encoding="utf-8",
    )
    clip(folder / "personagem.mp4", "1080x1920", 1.2)
    parts = [{"id": name, "type": "cast", "durationSec": 0.6} for name in ("abertura", "fecho")]
    (folder / "content.voz.json").write_text(json.dumps({"scenes": parts}), encoding="utf-8")
    (folder / "corte.json").write_text(json.dumps(cut), encoding="utf-8")
    store = JsonFileStore(root)
    return folder, SimpleNamespace(store=store, review=JsonReviewGate(store))


def approve(context: SimpleNamespace, episode: str, step: Step, asset: str | None = None) -> None:
    context.review.record(
        episode,
        ReviewEntry(
            step=step, asset_id=asset, decision=Decision.APPROVED, reviewer="dono",
            at=datetime(2026, 12, 5, tzinfo=UTC), input_hash=gate_hash(context.store, episode, step, asset),
        ),
    )


@pytest.fixture(autouse=True)
def fast_encoding(monkeypatch: pytest.MonkeyPatch) -> None:
    """Os grafos são os de verdade; só o preset do codificador muda, para o teste não pesar na suíte."""
    monkeypatch.setattr(ShortCutConstants, "VIDEO", ("-c:v", "libx264", "-preset", "ultrafast"))


def cortar(context: SimpleNamespace, folder: Path) -> int:
    args = build_parser().parse_args(["short", "cortar", str(folder)])
    return handled("vp short", lambda: HANDLERS["short"](args, context))  # type: ignore[arg-type]


def test_the_cut_needs_the_fourth_gate_of_the_long_video(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder, context = make(tmp_path, CUT)
    assert cortar(context, folder) == 1
    assert "gate 4 do longo" in capsys.readouterr().err
    assert not (folder / CUT["saida"]).exists()


def test_the_cut_joins_the_character_and_the_window_and_never_overwrites(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder, context = make(tmp_path, CUT)
    approve(context, LONG, Step.PREVIEW)
    assert cortar(context, folder) == 0
    out = folder / CUT["saida"]
    assert dimensions(out) == (1080, 1920)
    assert duration_ms(out) / 1000 == pytest.approx(0.6 + 2.0 + 0.6, abs=0.15)  # S02 e S03
    captions = out.with_suffix(".ass").read_text(encoding="utf-8")
    assert "Primeira frase do corte." in captions and "Antes do trecho." not in captions
    assert sorted(p.name for p in folder.iterdir() if p.name.startswith(".corte-")) == []
    before = out.read_bytes()
    capsys.readouterr()
    assert cortar(context, folder) == 1
    assert "já existe" in capsys.readouterr().err and out.read_bytes() == before


def test_the_split_screen_needs_the_satisfying_video_approved(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder, context = make(tmp_path, {**CUT, "satisfatorio": "assets/torno.mp4"})
    approve(context, LONG, Step.PREVIEW)
    media = folder / "assets" / "torno.mp4"
    clip(media, "1080x1920", 1.0, tone=False)  # mais curto que o Short: entra em laço
    record = {
        "id": "torno", "provider": "pexels", "provider_id": "1", "license_id": "Pexels",
        "retrieved_at": "2026-12-05T00:00:00Z", "sha256": hashlib.sha256(media.read_bytes()).hexdigest(),
    }
    (folder / "assets" / "torno.json").write_text(json.dumps(record), encoding="utf-8")
    assert cortar(context, folder) == 1
    assert "gate 3" in capsys.readouterr().err
    approve(context, SHORT, Step.ASSETS, "torno")
    assert cortar(context, folder) == 0
    assert dimensions(folder / CUT["saida"]) == (1080, 1920)


def test_cutting_from_the_preview_is_said_out_loud(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    folder, context = make(tmp_path, {**CUT, "fonte": "previa", "motivo_da_previa": "final espera o gate 3"})
    long = context.store.path(LONG, "renders")
    (long / "final.mp4").rename(long / "preview.mp4")
    used: list[ShortCutSpec] = []

    def fake_render(spec: ShortCutSpec, ass: str, out: Path) -> Path:
        used.append(spec)
        out.write_bytes(spec.character.read_bytes())
        return out.with_suffix(".ass")

    monkeypatch.setattr(short_cortar, "render_cut", fake_render)
    assert cortar(context, folder) == 0
    assert used[0].source.name == "preview.mp4" and (used[0].start_s, used[0].end_s) == (1.0, 3.0)
    assert "atenção: cortado da prévia do longo (final espera o gate 3)" in capsys.readouterr().out
