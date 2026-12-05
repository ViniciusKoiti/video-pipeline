"""ADR 068: vídeos por tipo em `data/episodes/`; o app acha a pasta pelo id e o Git só leva texto."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from app.pipeline.episode_folders import EpisodeFolderError, episode_folder
from app.pipeline.publishing.metrics import metrics_files, metrics_path
from app.pipeline.short.voice import ShortFolderError, production_id
from app.storage.json_files import JsonFileStore

REPO = Path(__file__).resolve().parents[1]


def test_the_id_finds_the_folder_in_the_root_or_inside_a_type(tmp_path: Path) -> None:
    (tmp_path / "ensaio").mkdir()
    (tmp_path / "3d" / "faroeste").mkdir(parents=True)
    assert episode_folder(tmp_path, "ensaio") == tmp_path / "ensaio"
    assert episode_folder(tmp_path, "faroeste") == tmp_path / "3d" / "faroeste"
    assert episode_folder(tmp_path, "novo") == tmp_path / "novo"
    assert JsonFileStore(tmp_path).path("faroeste", "review.json") == tmp_path / "3d/faroeste/review.json"


def test_an_id_in_two_places_or_named_like_a_type_is_refused(tmp_path: Path) -> None:
    (tmp_path / "repetido").mkdir()
    (tmp_path / "motion" / "repetido").mkdir(parents=True)
    with pytest.raises(EpisodeFolderError, match="motion/repetido"):
        episode_folder(tmp_path, "repetido")
    with pytest.raises(EpisodeFolderError, match="tipo de vídeo"):
        episode_folder(tmp_path, "3d")


def test_the_short_commands_accept_a_folder_inside_a_type(tmp_path: Path) -> None:
    root = tmp_path / "episodes"
    folder = root / "3d" / "faroeste"
    folder.mkdir(parents=True)
    assert production_id(JsonFileStore(root), folder) == "faroeste"
    outside = tmp_path / "renders" / "outro"
    outside.mkdir(parents=True)
    with pytest.raises(ShortFolderError, match="ADR 068"):
        production_id(JsonFileStore(root), outside)


def test_the_metrics_of_a_video_inside_a_type_are_listed(tmp_path: Path) -> None:
    folder = tmp_path / "episodes" / "flow" / "colheita"
    folder.mkdir(parents=True)
    path = metrics_path(tmp_path, "colheita")
    assert path == folder / "metrics.json"
    path.write_text("{}", encoding="utf-8")
    assert metrics_files(tmp_path) == [path]


def test_only_the_text_of_a_video_reaches_git(tmp_path: Path) -> None:
    """As regras reais do repositório, num repositório vazio e sem as variáveis do hook."""
    rules = [".gitignore", *(f"data/episodes/{kind}/.gitignore" for kind in ("3d", "motion", "flow"))]
    for name in rules:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / name, tmp_path / name)
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, env=env, check=True)

    def ignored(path: str) -> bool:
        command = ["git", "-c", "core.excludesFile=/dev/null", "check-ignore", "-q", "--no-index", path]
        return subprocess.run(command, cwd=tmp_path, env=env, check=False).returncode == 0

    video = "data/episodes/3d/faroeste"
    for name in ("storyboard.md", "short-v1/cena.js", "short-v1/index.html", "narracao.json", "pausas.json"):
        assert not ignored(f"{video}/{name}"), name
    private = (
        "voice/F1.wav", "short-v1/saida/final.mp4", "narracao.voz.json", "review.json", "manifest.json",
        "registro.jsonl", "cookies.txt", ".env", "short-v1/vendor/three.js", "node_modules/a/index.js",
        "out/production/resumo.md",
    )
    for name in private:
        assert ignored(f"{video}/{name}"), name
    assert not ignored("data/episodes/flow/colheita/geracao.txt")
    assert ignored("data/episodes/flow/colheita/clipes/1.mp4")
    assert ignored("data/episodes/ensaio-antigo/scenes.json")
    assert ignored("data/episodes/ensaio-antigo/montar.py")
