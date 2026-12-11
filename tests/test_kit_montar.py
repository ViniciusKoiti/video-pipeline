"""ADR 070, etapa 2: `vp kit montar`, o motor do clipe do kit; direção de teste, sem rede e sem Node."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import pytest

from app.commands import kit_montar
from app.media import kit_inspect
from app.media.silence_spans import silence_spans_s
from app.pipeline.models.clip_plane import ClipPlane
from app.pipeline.visuals.kit_clip.cast import CastStudio
from app.pipeline.visuals.kit_clip.clock import ClipClock
from app.pipeline.visuals.kit_clip.direction import assemble
from app.pipeline.visuals.kit_clip.error import KitClipError
from app.pipeline.visuals.kit_clip.mouth import align, silence_spans, speech_for, word_spans
from app.pipeline.visuals.kit_clip.planes import clip_planes
from tests.test_kit_clip import EP, FIRST, kit_json, make, manifest, vp
from tests.test_short_pace import tone

DURATIONS = {"S01": 9000, "S02": 3000}


def clock() -> ClipClock:
    scenes = manifest().scenes
    seconds = {scene_id: ms / 1000 for scene_id, ms in DURATIONS.items()}
    return ClipClock(scenes, seconds, clip_planes(scenes, DURATIONS))


# --- relógio ---------------------------------------------------------------------------------------------


def test_the_clock_gives_video_seconds_for_a_phrase_and_a_plane() -> None:
    watch = clock()
    share = FIRST.find("O banco cobra") / len(FIRST)
    assert watch.at("S01", "O banco cobra") == pytest.approx(share * 9, abs=0.011)
    assert watch.at("S02", "No fim", 0.3) == 9.3 and watch.total == 12.0  # a S02 começa onde a S01 acaba
    second = watch.plane_of("S01-p2")
    assert watch.plane("S01-p2", 0.5) == round(second.start + 0.5, 2)
    assert watch.when(second, ("S01", "fica com o resto")) == round(
        watch.at("S01", "fica com o resto") - second.start, 2
    )
    assert (
        watch.when(second, 99) == round(second.seconds - 0.15, 2) and watch.when(second, -1) == 0
    )  # dentro do plano
    with pytest.raises(KitClipError, match="'lucro' não está na fala"):
        watch.at("S01", "lucro")
    with pytest.raises(KitClipError, match="S09-p0: não é um plano"):
        watch.plane("S09-p0")


# --- boca ------------------------------------------------------------------------------------------------


def test_script_words_take_the_heard_times_and_share_what_does_not_match() -> None:
    heard = [["Custa", 0.0, 0.4], ["10", 0.5, 0.9], ["reais.", 1.0, 1.5]]
    words = align(heard, ["Custa", "dez", "reais."])
    assert [word for word, _, _ in words] == ["Custa", "dez", "reais."]
    assert [(begin, end) for _, begin, end in words] == [(0.0, 0.4), pytest.approx((0.5, 0.9)), (1.0, 1.5)]
    split = align([["Custa", 0.0, 0.4], ["R$10", 0.5, 1.1]], ["Custa", "dez", "reais."])
    assert [word for word, _, _ in split] == ["Custa", "dez", "reais."]
    assert (
        split[1][1] == 0.5 and split[2][2] == pytest.approx(1.1) and split[1][2] == pytest.approx(split[2][1])
    )


def test_close_words_do_not_shut_the_mouth_and_the_plane_clips_the_speech() -> None:
    rows = [["—Você", 0.0, 0.4], ["paga", 0.45, 0.9], ["a", 1.3, 1.31], ["conta", 1.5, 2.0]]
    spans = word_spans("Você paga a conta", rows, 10.0)
    # "Você" estica até "paga" (0,05 s entre as duas); "a" é curta demais para abrir a boca
    assert spans == [(10.0, 10.45, "Você"), (10.45, 10.9, "paga"), (11.5, 12.0, "conta")]
    plane = ClipPlane(id="S01-p0", scene="S01", start=10.2, seconds=1.5, anchor="Você")
    assert speech_for(plane, spans) == [
        {"atSec": 0.0, "durationSec": 0.25, "text": "Você"},
        {"atSec": 0.25, "durationSec": 0.45, "text": "paga"},
        {"atSec": 1.3, "durationSec": 0.18, "text": "conta"},
    ]
    quiet = silence_spans([(0.0, 0.2), (1.0, 1.4)], 2.0, 10.0)
    assert quiet == [(10.2, 11.0, ""), (11.4, 12.0, "")] and "text" not in speech_for(plane, quiet)[0]


def test_silences_are_read_from_the_wav(tmp_path: Path) -> None:
    wav = tone(tmp_path / "fala.wav", (0.4, False), (0.6, True), (0.5, False), (0.5, True))
    found = silence_spans_s(wav, -35, 0.12)
    assert (
        len(found) == 2
        and found[0][0] == pytest.approx(0, abs=0.01)
        and found[0][1] == pytest.approx(0.4, abs=0.02)
    )
    assert found[1] == (pytest.approx(1.0, abs=0.02), pytest.approx(1.5, abs=0.02))


# --- cena do estúdio -------------------------------------------------------------------------------------


def studio() -> CastStudio:
    return CastStudio(clock(), lambda plane: [{"atSec": 0.1, "durationSec": 0.2, "text": plane.scene}])


def test_the_pose_carries_over_a_cut_between_two_medium_shots() -> None:
    cast = studio()
    first = cast.scene("S01-p0", "contas", gestures=((0.2, "point", "item-1"),), expressions=((0, "raised"),))
    (actor,) = first["actors"]
    assert actor["gestures"] == [
        {"atSec": 0.2, "gesture": "point", "aim": {"on": "quadro", "item": "item-1"}}
    ]
    assert actor["speech"][0]["text"] == "S01" and "framings" not in first and "looks" not in actor
    assert [prop["kind"] for prop in first["props"]] == ["studio-wall", "white-board"]
    assert first["props"][1]["overlay"] == {"type": "board", "id": "contas", "startAtSec": 0.0}
    second = cast.scene("S01-p2", "contas", looks=((("S01", "fica com o resto"), "right"),))
    (actor,) = second["actors"]
    assert actor["gestures"] == [{"atSec": 0, "gesture": "point"}]  # herdada do plano anterior
    assert actor["expressions"] == [{"atSec": 0, "expression": "raised"}]
    assert [cue["look"] for cue in actor["looks"]] == ["front", "right"] and actor["looks"][1]["atSec"] > 0


def test_close_shots_hide_the_character_and_cuts_change_the_framing() -> None:
    cast = studio()
    close = cast.scene("S01-p0", "contas", "C")
    assert close["actors"] == [] and close["framings"] == [{"atSec": 0, "on": "quadro", "fit": "surface"}]
    after = cast.scene("S01-p2", "contas", expressions=((0, "smile"),), cut=(1.0, "C"))
    assert after["actors"][0]["expressions"] == [
        {"atSec": 0, "expression": "smile"}
    ]  # nada herdado depois do close
    assert "gestures" not in after["actors"][0] and after["framings"][1] == {
        "atSec": 1.0, "travelSec": 0, "on": "quadro", "fit": "surface",
    }  # fmt: skip
    solo = cast.scene("S02-p0", "contas", "S", writer=True, eraser=True, facing="left")
    assert [prop["id"] for prop in solo["props"]] == ["parede"] and solo["actors"][0]["x"] == 0.5
    assert solo["actors"][0]["facing"] == "left" and solo["framings"][0]["on"] == "capivara"
    with pytest.raises(KitClipError, match="enquadramento desconhecido"):
        cast.scene("S02-p0", "contas", "X")


def test_the_writer_writes_and_rests_afterwards() -> None:
    cast = studio()
    wrote = cast.scene("S01-p0", "contas", gestures=((0, "point"),), writer=True)
    assert wrote["props"][1]["overlay"]["writer"] == "capivara"
    assert cast.scene("S01-p2", "contas")["actors"][0]["gestures"] == [{"atSec": 0, "gesture": "rest"}]


# --- o que a direção devolve -----------------------------------------------------------------------------


def test_the_scenes_must_cover_the_planes_in_video_order() -> None:
    planes = clock().planes
    scenes = [{"id": plane.id.lower(), "durationSec": plane.seconds} for plane in planes]
    content, times = assemble({"boards": [{"id": "contas"}], "scenes": scenes, "style": "editorial"}, planes)
    assert list(content) == ["version", "format", "fps", "style", "assets", "boards", "scenes"]
    assert (content["style"], content["format"], content["fps"]) == ("editorial", "landscape-hd", 30)
    assert times[1] == {
        "id": "s01-p2",
        "plano": "S01-p2",
        "start": planes[1].start,
        "durationSec": planes[1].seconds,
    }
    with pytest.raises(KitClipError, match=r"faltam \['S02-p0'\], sobram \[\]"):
        assemble({"boards": [], "scenes": scenes[:2]}, planes)
    with pytest.raises(KitClipError, match="não estão na ordem do vídeo"):
        assemble({"boards": [], "scenes": scenes[::-1]}, planes)
    with pytest.raises(KitClipError, match="lista `scenes`"):
        assemble({"boards": []}, planes)
    with pytest.raises(KitClipError, match="deve devolver um dicionário"):
        assemble(None, planes)


# --- o comando -------------------------------------------------------------------------------------------

DIRECTION = """
def montar(clip):
    quadro = {"id": "contas", "items": [{"type": "text", "id": "banco", "text": "banco",
                                         "atSec": clip.at("S01", "O banco cobra")}]}
    cenas = [
        clip.cena("S01-p0", "contas", gestures=((("S01", "a conta"), "point", "banco"),)),
        clip.cena("S01-p2", "contas", "C"),
        clip.cena("S02-p0", "contas", looks=((0, "front"),)),
    ]
    return {"boards": [quadro], "scenes": cenas}
"""


def test_montar_writes_the_clip_from_the_direction_of_the_episode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    store, context, paths = make(tmp_path)
    assert vp(context, "montar", EP, "--sem-inspect") == 1
    assert "falta a direção de arte do episódio: kit/direcao.py" in capsys.readouterr().err
    kit = store.path(EP, "kit")
    kit.mkdir()
    (kit / "direcao.py").write_text(DIRECTION, encoding="utf-8")
    assert vp(context, "palavras", EP, "S01") == 0  # a S01 fala pelas palavras; a S02, pelos silêncios
    monkeypatch.setattr(kit_montar, "silence_spans_s", lambda wav, noise, minimum: [(0.0, 0.1)])
    capsys.readouterr()
    assert vp(context, "montar", EP, "--sem-inspect") == 0
    out = capsys.readouterr().out
    assert "3 planos de mídia, 3 cenas" in out and "quadros: contas (1 itens)" in out
    assert "sem palavras do reconhecedor (boca pelos silêncios): ['S02']" in out
    content = kit_json(store, "content-clipe.json")
    assert [scene["id"] for scene in content["scenes"]] == ["s01-p0", "s01-p2", "s02-p0"]
    assert content["scenes"][0]["actors"][0]["speech"][0]["text"] == "Você"
    assert "text" not in content["scenes"][2]["actors"][0]["speech"][0]
    assert [row["plano"] for row in kit_json(store, "clipe-tempos.json")] == ["S01-p0", "S01-p2", "S02-p0"]
    assert len(kit_json(store, "planos.json")) == 3 and not (kit / "inspect.json").exists()

    seen: dict[str, Any] = {}

    def refused(project: Path, name: str, checkout: Path) -> dict[str, Any]:
        seen.update(project=project, name=name, checkout=checkout)
        problem = {"code": "BOARD_OVERLAP", "path": "boards.0", "message": "dois itens no mesmo lugar"}
        return {"success": False, "diagnostics": [problem]}

    monkeypatch.setattr(kit_montar, "inspect_content", refused)
    assert vp(context, "montar", EP, "--kit", str(tmp_path / "kit-de-teste")) == 1
    assert seen == {"project": kit, "name": "content-clipe.json", "checkout": tmp_path / "kit-de-teste"}
    out = capsys.readouterr().out
    assert "inspect: RECUSADO | 1 diagnósticos" in out and "1 × BOARD_OVERLAP (error)" in out
    assert kit_json(store, "inspect.json")["success"] is False

    (kit / "direcao.py").write_text("MONTAR = 1\n", encoding="utf-8")
    assert vp(context, "montar", EP, "--sem-inspect") == 1
    assert "precisa de uma função `montar(clip)`" in capsys.readouterr().err


def test_the_kit_inspect_runs_from_the_source_with_the_folder_as_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(kit_inspect.KitInspectError, match="não achei o kit"):
        kit_inspect.inspect_content(tmp_path, "content-clipe.json", tmp_path / "sem-kit")
    checkout = tmp_path / "motion-kit"
    (checkout / "scripts").mkdir(parents=True)
    (checkout / "scripts/video.mjs").write_text("", encoding="utf-8")
    calls: list[dict[str, Any]] = []
    answers = iter(['{"success": true, "diagnostics": []}', "Error: Unknown file extension", "[]"])

    def node(command: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        calls.append({"command": command, **options})
        return subprocess.CompletedProcess(command, 0, stdout=next(answers), stderr="falhou aqui")

    monkeypatch.setattr(subprocess, "run", node)
    assert kit_inspect.inspect_content(tmp_path, "content-clipe.json", checkout)["success"] is True
    assert calls[0]["command"][-3:] == [str(checkout / "scripts/video.mjs"), "inspect", "content-clipe.json"]
    assert calls[0]["cwd"] == tmp_path and calls[0]["env"]["MOTION_VIDEO_PROJECT"] == str(tmp_path)
    with pytest.raises(kit_inspect.KitInspectError, match="não devolveu JSON: falhou aqui"):
        kit_inspect.inspect_content(tmp_path, "content-clipe.json", checkout)
    with pytest.raises(kit_inspect.KitInspectError, match="sem `success`"):
        kit_inspect.inspect_content(tmp_path, "content-clipe.json", checkout)
