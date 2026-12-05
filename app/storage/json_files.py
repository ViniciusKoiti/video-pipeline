"""`ManifestStore` em arquivos JSON: `data/episodes/<id>/<nome>` (§3, §11: banco só se virar obstáculo)."""

from __future__ import annotations

import fcntl
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from app.pipeline.episode_folders import episode_folder
from app.pipeline.ports import (
    EpisodeLocked,
    ImmutableManifest,
    ManifestInvalid,
    ManifestNotFound,
    is_approved_json,
)
from app.pipeline.schemas import ReviewEntry, ReviewLog
from app.storage.constants.json_files_constants import JsonFilesConstants

M = TypeVar("M", bound=BaseModel)


def _details(error: ValidationError, limit: int = 5) -> str:
    """Os primeiros campos com problema, `campo: motivo`, separados por ponto e vírgula."""
    return "; ".join(
        f"{'.'.join(str(part) for part in item['loc']) or '(arquivo)'}: {item['msg']}"
        for item in error.errors()[:limit]
    )


class JsonFileStore:
    def __init__(self, root: Path) -> None:
        self._root = root

    def path(self, episode_id: str, name: str) -> Path:
        return episode_folder(self._root, episode_id) / name

    def exists(self, episode_id: str, name: str) -> bool:
        return self.path(episode_id, name).is_file()

    def read(self, episode_id: str, name: str, model: type[M]) -> M:
        try:
            return model.model_validate_json(self.path(episode_id, name).read_text())
        except FileNotFoundError:
            raise ManifestNotFound(f"{episode_id}/{name}") from None
        except ValidationError as error:
            raise ManifestInvalid(f"{episode_id}/{name}", _details(error)) from error

    def write(self, episode_id: str, name: str, manifest: BaseModel) -> None:
        path = self.path(episode_id, name)
        if path.is_file() and is_approved_json(path.read_text()):
            raise ImmutableManifest(f"{episode_id}/{name} está aprovado; o código não o sobrescreve (§2.6)")
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f".{path.name}.tmp")
        tmp.write_text(manifest.model_dump_json(indent=2) + "\n")
        tmp.replace(path)  # atômico: um manifesto nunca fica pela metade

    @contextmanager
    def lock(self, episode_id: str) -> Iterator[None]:
        path = self.path(episode_id, ".lock")
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise EpisodeLocked(f"{episode_id} já está em uso por outra execução") from None
            try:
                yield
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


class JsonReviewGate:
    """`ReviewGate` em `data/episodes/<id>/review.json`: só acrescenta entradas (§5, ADR 007)."""

    NAME = JsonFilesConstants.REVIEW_FILE

    def __init__(self, store: JsonFileStore) -> None:
        self._store = store

    def log(self, episode_id: str) -> ReviewLog:
        try:
            return self._store.read(episode_id, self.NAME, ReviewLog)
        except ManifestNotFound:
            return ReviewLog(episode_id=episode_id)

    def record(self, episode_id: str, entry: ReviewEntry) -> None:
        log = self.log(episode_id)
        self._store.write(episode_id, self.NAME, log.model_copy(update={"entries": [*log.entries, entry]}))
