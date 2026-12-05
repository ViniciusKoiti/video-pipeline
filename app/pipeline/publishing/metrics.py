"""Métricas de publicação (§12): onde fica o `metrics.json`, o que o registro do Postiz já sabe de cada
agendamento, o que está vencido e a tabela consolidada. Os números entram à mão: sem API do YouTube nesta
fase. Contrato em `PublicationMetrics` (schemas.py)."""

from __future__ import annotations

import csv
import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from app.errors import PipelineError
from app.pipeline.constants.metrics_constants import MetricsConstants
from app.pipeline.constants.schemas_constants import SchemasConstants
from app.pipeline.episode_folders import episode_folder, episode_roots
from app.pipeline.models.scheduled_post import ScheduledPost as ScheduledPost
from app.pipeline.schemas import MetricsReading, PublicationMetrics


class MetricsError(PipelineError, ValueError):
    """Leitura recusada ou arquivo de métricas que não pode ser criado; a mensagem diz o motivo."""


def registry_path(data_dir: Path) -> Path:
    return data_dir / MetricsConstants.PUBLICATIONS_DIR / MetricsConstants.REGISTRY_FILE


def scheduled_posts(registry: Path) -> list[ScheduledPost]:
    """Lê `registro.jsonl` (ADR 025) e devolve um item por post agendado, na ordem do registro."""
    if not registry.is_file():
        return []
    rows = [json.loads(line) for line in registry.read_text(encoding="utf-8").splitlines() if line.strip()]
    packages: dict[str, dict[str, Any]] = {}  # payload -> último pacote com esse conteúdo
    result: list[ScheduledPost] = []
    for row in rows:
        if row.get("event") == "pacote":
            packages[row.get("payload", "")] = row
        elif row.get("event") == "agendado":
            package = packages.get(row.get("payload", ""))
            if package is None:
                continue
            scheduled = row.get("posts") or []
            episode_id = (package.get("evidencia") or {}).get("episodio")
            for post in (package.get("o_que") or {}).get("posts", []):
                integration = post.get("canal_id", "")
                post_id = next(
                    (p.get("postId") for p in scheduled if p.get("integration") == integration), None
                )
                media = [m.get("arquivo") for m in post.get("midia", []) if m.get("arquivo")]
                result.append(
                    ScheduledPost(
                        episode_id=episode_id,
                        channel=post.get("canal", ""),
                        integration_id=integration,
                        scheduled_at=datetime.fromisoformat(row["data"]),
                        post_id=post_id,
                        media=media[0] if media else None,
                    )
                )
    return result


def metrics_path(data_dir: Path, publication_id: str) -> Path:
    """Na pasta do episódio quando ela existe; senão em `data/publicacoes/metricas/<id>.json`."""
    episode_dir = episode_folder(data_dir / MetricsConstants.EPISODES_DIR, publication_id)
    if episode_dir.is_dir():
        return episode_dir / SchemasConstants.METRICS_FILE
    return (
        data_dir / MetricsConstants.PUBLICATIONS_DIR / MetricsConstants.METRICS_DIR / f"{publication_id}.json"
    )


def load_metrics(path: Path) -> PublicationMetrics:
    return PublicationMetrics.model_validate_json(path.read_text(encoding="utf-8"))


def save_metrics(path: Path, metrics: PublicationMetrics) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(metrics.model_dump_json(indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)  # atômico: o arquivo nunca fica pela metade


def metrics_files(data_dir: Path) -> list[Path]:
    """Todos os arquivos de métricas: dos episódios e das publicações sem episódio."""
    paths = [
        path
        for root in episode_roots(data_dir / MetricsConstants.EPISODES_DIR)
        for path in root.glob(f"*/{SchemasConstants.METRICS_FILE}")
    ]
    paths += list(
        (data_dir / MetricsConstants.PUBLICATIONS_DIR / MetricsConstants.METRICS_DIR).glob("*.json")
    )
    return paths


def all_metrics(data_dir: Path) -> list[tuple[Path, PublicationMetrics]]:
    """Os arquivos de métricas dentro do contrato, por id. Um arquivo fora do contrato não esconde os outros:
    ele aparece em `invalid_metrics` (e no `vp check` do episódio), nunca derruba a listagem inteira."""
    items: list[tuple[Path, PublicationMetrics]] = []
    for path in metrics_files(data_dir):
        try:
            items.append((path, load_metrics(path)))
        except ValidationError:
            continue
    return sorted(items, key=lambda item: item[1].id)


def invalid_metrics(data_dir: Path) -> list[tuple[Path, str]]:
    """Arquivos de métricas fora do contrato, cada um com o primeiro motivo em uma linha."""
    problems: list[tuple[Path, str]] = []
    for path in metrics_files(data_dir):
        try:
            load_metrics(path)
        except ValidationError as error:
            first = error.errors()[0]
            where = ".".join(str(part) for part in first["loc"]) or "arquivo"
            problems.append((path, f"{where}: {first['msg']}"))
    return sorted(problems)


def publication_id(path: Path) -> str:
    """O id da publicação a partir do caminho: a pasta do episódio ou o nome do arquivo avulso."""
    return path.parent.name if path.name == SchemasConstants.METRICS_FILE else path.stem


def record_reading(
    metrics: PublicationMetrics, window: str, reading: MetricsReading, *, replace: bool = False
) -> PublicationMetrics:
    """Uma janela é lida uma vez; `replace` refaz uma leitura errada. Valida de novo o arquivo inteiro."""
    if window in metrics.readings and not replace:
        done = metrics.readings[window].read_at
        raise MetricsError(f"{window} já lida em {done:%Y-%m-%d}; use --refazer para substituir")
    data = metrics.model_dump(mode="json")
    data["readings"] = {**data["readings"], window: reading.model_dump(mode="json")}
    return PublicationMetrics.model_validate(data)


def pending_lines(metrics: PublicationMetrics, today: date) -> list[str]:
    """Para as pendências do `vp status`: janelas fechadas e não lidas."""
    return [f"métricas {w} (venceu {metrics.due_date(w):%Y-%m-%d})" for w in metrics.pending(today)]


def summary_line(metrics: PublicationMetrics, today: date) -> str:
    parts = [f"publicado {metrics.published_at:%Y-%m-%d} ({metrics.platform}, {metrics.channel})"]
    for window in SchemasConstants.WINDOW_DAYS:
        due = metrics.due_date(window)
        if window in metrics.readings:
            parts.append(f"{window} lida {metrics.readings[window].read_at:%Y-%m-%d}")
        elif today >= due:
            parts.append(f"{window} VENCIDA {due:%Y-%m-%d}")
        else:
            parts.append(f"{window} vence {due:%Y-%m-%d}")
    return "; ".join(parts)


def table_rows(items: list[PublicationMetrics]) -> list[dict[str, Any]]:
    """Uma linha por janela (lida ou não), para comparar iguais com iguais (AP-10). Ausência fica vazia."""
    rows: list[dict[str, Any]] = []
    for metrics in items:
        base = {
            "id": metrics.id, "platform": metrics.platform, "channel": metrics.channel,
            "format": metrics.format, "series": metrics.series or "",
            "published_at": metrics.published_at.isoformat(), "duration_s": metrics.duration_s,
            "hypothesis": metrics.hypothesis or "", "url": metrics.url or "",
            "post_id": metrics.post_id or "",
            "requests": "; ".join(f"{r.kind}: {r.summary}" for r in metrics.requests),
        }
        for window in SchemasConstants.WINDOW_DAYS:
            row = {**base, "window": window, "due": metrics.due_date(window).isoformat()}
            reading = metrics.readings.get(window)
            if reading is not None:
                row["read_at"] = reading.read_at.isoformat()
                row.update({name: getattr(reading, name) for name in SchemasConstants.READING_NUMBERS})
                sources = reading.traffic_sources
                row["traffic_sources"] = "; ".join(f"{s.name} {s.percent:g}%" for s in sources)
                row["notes"] = reading.notes
            rows.append(row)
    return rows


def write_table(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MetricsConstants.CSV_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    key: ("" if row.get(key) is None else row.get(key, ""))
                    for key in MetricsConstants.CSV_COLUMNS
                }
            )
