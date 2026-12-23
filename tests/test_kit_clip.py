"""ADR 070: `vp kit`, o clipe do kit como B-roll de um longo; voz e reconhecedor falsos, sem rede."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from app.cli import HANDLERS, build_parser
from app.commands.errors import run as handled
from app.media import frame_sheet
from app.media.probe import duration_ms
from app.pipeline.production.voice import produce_voice
from app.pipeline.schemas import EpisodeManifest, ScenesManifest
from app.pipeline.shots import shot_bounds
from app.pipeline.visuals.kit_clip.content import asset_frames, sample, snap_durations
from app.pipeline.visuals.kit_clip.error import KitClipError
from app.pipeline.visuals.kit_clip.planes import clip_planes
from app.pipeline.visuals.kit_clip.review_frames import cut_strips, scene_frames
from app.providers.alignment.base import TimedWord
from app.providers.base import ProviderInfo
from app.render.remotion import RemotionEngine, _media_frames
from app.storage.json_files import JsonFileStore
from tests.fakes import FakeBatchTTS
from tests.test_shots import CLAIM, v2_episode

EP = "ep-kit"
FIRST = "Você paga a conta no caixa. O banco cobra dez por cento disso. E o governo fica com o resto."


def broll(anchor: str) -> dict[str, Any]:
    return {"kind": "broll", "anchor": anchor, "visual_need": "contextual_stock", "search_query": anchor}


def manifest() -> ScenesManifest:
    stamp = {"kind": "stamp", "anchor": "O banco cobra", "date": "2026", "place": "Brasil", "claims": [CLAIM]}
    scenes = [
        {"id": "S01", "narration": FIRST, "shots": [broll("Você paga"), stamp, broll("E o governo")]},
        {"id": "S02", "narration": "No fim, quem paga é você.", "shots": [broll("No fim")]},
    ]
    return ScenesManifest.model_validate({"episode_id": EP, "language": "pt-BR", "scenes": scenes})


class Ears:
    info = ProviderInfo(name="ouvido-falso", remote=False, usd_per_call=0)

    def __init__(self) -> None:
        self.heard: list[str] = []

    def recognize_words(self, audio: Path, language: str, prompt: str = "") -> list[TimedWord]:
        self.heard.append(audio.name)
        return [
            TimedWord(text="Você", start_ms=0, end_ms=412),
            TimedWord(text="paga", start_ms=500, end_ms=900),
        ]


def make(tmp_path: Path) -> tuple[JsonFileStore, SimpleNamespace, dict[str, Path]]:
    store = JsonFileStore(tmp_path / "episodes")
    store.write(EP, "scenes.json", manifest())
    paths = produce_voice(FakeBatchTTS(), manifest(), store, EP)
    return store, SimpleNamespace(store=store, speech_checker=Ears()), paths


def vp(context: SimpleNamespace, *argv: str) -> int:
    args = build_parser().parse_args(["kit", *argv])
    return handled("vp kit", lambda: HANDLERS["kit"](args, context))  # type: ignore[arg-type]


def kit_json(store: JsonFileStore, name: str) -> Any:
    return json.loads(store.path(EP, f"kit/{name}").read_text(encoding="utf-8"))


# --- planos ----------------------------------------------------------------------------------------------


def test_planes_follow_the_voice_and_stay_until_the_next_media(tmp_path: Path) -> None:
    _, _, paths = make(tmp_path)
    durations = {scene_id: duration_ms(path) for scene_id, path in paths.items()}
    planes = clip_planes(manifest().scenes, durations)
    assert [plane.id for plane in planes] == ["S01-p0", "S01-p2", "S02-p0"]
    bounds = shot_bounds(FIRST, manifest().scenes[0].shots, durations["S01"])
    # o painel de carimbo (p1) não tira a mídia de baixo: p0 fica na tela até a próxima mídia
    assert planes[0].seconds == pytest.approx(bounds[2][0] / 1000) and planes[0].start == 0
    assert planes[1].start == pytest.approx(bounds[2][0] / 1000)
    assert planes[2].start == pytest.approx(durations["S01"] / 1000) and planes[2].anchor == "No fim"
    assert sum(plane.seconds for plane in planes) == pytest.approx(sum(durations.values()) / 1000)
    with pytest.raises(KitClipError, match="S02: sem a duração"):
        clip_planes(manifest().scenes, {"S01": 1000})


def test_the_planos_verb_writes_the_file_from_the_registered_voice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store, context, _ = make(tmp_path)
    assert vp(context, "planos", EP) == 0
    rows = kit_json(store, "planos.json")
    assert [row["id"] for row in rows] == ["S01-p0", "S01-p2", "S02-p0"]
    assert (
        set(rows[0]) == {"id", "scene", "start", "seconds", "anchor", "query"}
        and rows[0]["query"] == "Você paga"
    )
    assert "planos: 3 de mídia em 2 cenas" in capsys.readouterr().out


def test_without_voice_the_verbs_say_to_run_the_voice_first(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store = JsonFileStore(tmp_path / "episodes")
    store.write(EP, "scenes.json", manifest())
    context = SimpleNamespace(store=store, speech_checker=Ears())
    assert vp(context, "planos", EP) == 1 and vp(context, "palavras", EP) == 1
    assert capsys.readouterr().err.count("rode o `vp voice` antes") == 2


# --- palavras --------------------------------------------------------------------------------------------


def test_words_are_heard_once_per_wav_and_named_after_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store, context, paths = make(tmp_path)
    assert vp(context, "palavras", EP, "S01") == 0
    data = kit_json(store, f"palavras/{paths['S01'].stem}.json")
    assert data == {
        "scene": "S01",
        "wav": paths["S01"].name,
        "words": [["Você", 0.0, 0.412], ["paga", 0.5, 0.9]],
    }
    assert vp(context, "palavras", EP) == 0  # sem cenas: todas; a S01 já ouvida não volta ao reconhecedor
    assert context.speech_checker.heard == [paths["S01"].name, paths["S02"].name]
    out = capsys.readouterr().out
    assert "S01: 2 palavras" in out and "S01: já ouvida" in out
    assert vp(context, "palavras", EP, "S09") == 1
    assert "cenas que não existem no roteiro: S09" in capsys.readouterr().err


# --- amostra e durações ----------------------------------------------------------------------------------

CONTENT = {
    "version": 2,
    "fps": 30,
    "boards": [{"id": "quadro"}],
    "scenes": [{"id": "s01-p0", "durationSec": 2.31}, {"id": "s01-p2", "durationSec": 3.0}, {"id": "s02-p0"}],
}


def test_the_sample_keeps_the_rest_of_the_clip_and_the_video_order() -> None:
    picked = sample(CONTENT, ["S02-p0", "S01-p0"])
    assert [scene["id"] for scene in picked["scenes"]] == ["s01-p0", "s02-p0"] and picked[
        "boards"
    ] == CONTENT["boards"]
    assert sample(CONTENT, []) == CONTENT
    with pytest.raises(KitClipError, match="não existem no clipe: s77-p0"):
        sample(CONTENT, ["S77-p0"])


def test_the_amostra_verb_never_writes_over_the_clip(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store, context, _ = make(tmp_path)
    assert vp(context, "amostra", EP, "conferencia.json") == 1
    assert "falta content-clipe.json" in capsys.readouterr().err
    store.path(EP, "kit").mkdir()
    store.path(EP, "kit/content-clipe.json").write_text(json.dumps(CONTENT), encoding="utf-8")
    assert vp(context, "amostra", EP, "conferencia.json", "S01-p2") == 0
    assert [scene["id"] for scene in kit_json(store, "conferencia.json")["scenes"]] == ["s01-p2"]
    assert vp(context, "amostra", EP, "content-clipe.json", "S01-p2") == 1
    assert (
        "dê outro nome" in capsys.readouterr().err
        and len(kit_json(store, "content-clipe.json")["scenes"]) == 3
    )


def shot(kind: str, start: int, asset: str | None = None) -> dict[str, Any]:
    return {"from": start, "spec": {"kind": kind, **({"asset_id": asset} if asset else {})}}


PROPS = [
    {
        "fps": 30,
        "frames": 200,
        "shots": [
            shot("broll", 0, "capivara-clipe-01"),
            shot("number", 70),
            shot("broll", 91, "capivara-clipe-02"),
        ],
    },
    {
        "fps": 30,
        "frames": 100,
        "shots": [shot("broll", 0, "outro-video"), shot("broll", 40, "capivara-clipe-03")],
    },
]


def test_durations_take_the_frames_the_render_counts() -> None:
    frames = asset_frames(PROPS, "capivara-clipe")
    assert frames == [91, 109, 60]  # o painel de número não encerra a mídia; o outro vídeo não é do clipe
    engine = [  # a mesma conta do motor, plano a plano
        _media_frames(scene["shots"], index, scene["frames"])
        for scene in PROPS
        for index, shot in enumerate(scene["shots"])
        if str(shot["spec"].get("asset_id", "")).startswith("capivara-clipe")
    ]
    assert frames == engine
    content, largest = snap_durations(CONTENT, frames, 30)
    assert [scene["durationSec"] for scene in content["scenes"]] == [3.033333, 3.633333, 2.0]
    assert largest == pytest.approx(2.0) and CONTENT["scenes"][0]["durationSec"] == 2.31  # a entrada não muda
    with pytest.raises(KitClipError, match="2 planos do clipe no episódio, 3 cenas"):
        snap_durations(CONTENT, frames[:2], 30)
    with pytest.raises(KitClipError, match="fps do render"):
        snap_durations(CONTENT, frames, 25)


class Engine(RemotionEngine):
    def scene_props(
        self, episode: EpisodeManifest, episode_dir: Path, *, preview: bool
    ) -> list[dict[str, Any]]:
        return PROPS


def test_the_duracoes_verb_rewrites_only_the_durations(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store, context, _ = make(tmp_path)
    context.renderer = lambda episode_format: Engine()
    assert vp(context, "duracoes", EP) == 1
    assert f"rode `vp render {EP} --no-render` antes" in capsys.readouterr().err
    store.write(EP, "episode.json", EpisodeManifest.model_validate(v2_episode()))
    store.path(EP, "kit").mkdir()
    store.path(EP, "kit/content-clipe.json").write_text(json.dumps(CONTENT), encoding="utf-8")
    assert vp(context, "duracoes", EP) == 0
    assert "3 cenas, 260 quadros = 8.67 s a 30 fps" in capsys.readouterr().out
    after = kit_json(store, "content-clipe.json")
    assert [scene["durationSec"] for scene in after["scenes"]] == [3.033333, 3.633333, 2.0]
    assert after["boards"] == CONTENT["boards"]
    assert vp(context, "duracoes", EP, "--ativo", "nao-existe") == 1
    assert "nenhum plano `broll`" in capsys.readouterr().err
    context.renderer = lambda episode_format: object()  # motor que não monta por quadros
    assert vp(context, "duracoes", EP) == 1
    assert "não monta por quadros" in capsys.readouterr().err


# --- folhas ----------------------------------------------------------------------------------------------

ORDER = ["s01-p0", "s01-p2", "s02-p0"]


def review(folder: Path, scenes: list[str], cuts: list[tuple[str, str]]) -> Path:
    folder.mkdir(parents=True)
    for scene in scenes:
        for kind in ("start", "end"):
            (folder / f"ProductionExplainer-{scene}-{kind}-f0.png").write_bytes(b"png")
    for before, after in cuts:
        (folder / f"ProductionExplainer-{before}__{after}-cut.png").write_bytes(b"png")
    return folder


def test_a_scene_reviewed_again_replaces_the_old_frame_and_drops_the_old_cut_strip(tmp_path: Path) -> None:
    full = review(tmp_path / "completa", ORDER, [("s01-p0", "s01-p2"), ("s01-p2", "s02-p0")])
    fix = review(tmp_path / "ajuste", ["s02-p0"], [])
    files, redone = scene_frames([fix, full], ORDER, "end")
    assert [(label, path.parent.name) for label, path in files] == [
        ("s01-p0", "completa"),
        ("s01-p2", "completa"),
        ("s02-p0", "ajuste"),
    ]
    assert redone == {"s02-p0"}
    # a tira antiga de s01-p2 > s02-p0 mostraria a cena de antes do ajuste
    assert [label for label, _ in cut_strips([fix, full], ORDER, redone)] == ["s01-p0 > s01-p2"]
    with pytest.raises(KitClipError, match="sem quadro end de s03-p0"):
        scene_frames([fix, full], [*ORDER, "s03-p0"], "end")


def test_the_folhas_verb_builds_the_three_sets_of_sheets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    store, context, _ = make(tmp_path)
    kit = store.path(EP, "kit")
    review(kit / "out/completa", ORDER, [("s01-p0", "s01-p2")])
    (kit / "clipe-tempos.json").write_text(json.dumps([{"id": scene} for scene in ORDER]), encoding="utf-8")
    (kit / "folha").mkdir()
    (kit / "folha/fim-09.jpg").write_bytes(b"velha")
    calls: list[list[str]] = []

    def ffmpeg(arguments: list[str]) -> None:
        calls.append(list(arguments))
        if "-framerate" in arguments:  # a montagem da grade: uma página basta para o teste
            Path(arguments[-1].replace("%02d", "01")).write_bytes(b"jpg")

    monkeypatch.setattr(frame_sheet, "_ffmpeg", ffmpeg)
    assert vp(context, "folhas", EP, "out/completa") == 0
    assert sorted(path.name for path in (kit / "folha").iterdir()) == [
        "comeco-01.jpg",
        "cortes-01.jpg",
        "fim-01.jpg",
    ]
    assert sum("-framerate" in call for call in calls) == 3 and len(calls) == 3 + 3 + 1 + 3
    assert "tile=2x3:padding=6:color=white" in calls[3] and "tile=1x6:padding=6:color=white" in calls[-1]
    out = capsys.readouterr().out
    assert "fim: 1 folhas, 3 cenas" in out and "cortes: 1 folhas, 1 de 2 cortes" in out
    assert vp(context, "folhas", EP, "out/nao-existe") == 1
    assert "pasta do review que não existe" in capsys.readouterr().err


def test_the_label_is_safe_inside_the_ffmpeg_filter() -> None:
    assert "text='s01-p0 > s01-p2'" in frame_sheet.label_filter("s01-p0 > s01-p2", 1940, 180)
    assert r"text='a\: b'" in frame_sheet.label_filter("a: 'b'", 10, 10)
