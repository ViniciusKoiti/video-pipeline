"""O `inspect` do motion-video sobre um JSON de clipe: confere sem renderizar (ADR 070)."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

from app.errors import PipelineError
from app.media.constants.kit_inspect_constants import KitInspectConstants as Constants


class KitInspectError(PipelineError, RuntimeError):
    """O `inspect` do kit não rodou ou não devolveu JSON."""


def inspect_content(project: Path, content_name: str, checkout: Path) -> dict[str, Any]:
    """Roda o `inspect` do kit com a pasta `project` como projeto e devolve o resultado (com `success` e
    `diagnostics`). Clipe recusado não é erro daqui: quem chama decide pela resposta."""
    script = checkout.expanduser() / Constants.SCRIPT
    if not script.is_file():
        raise KitInspectError(f"não achei o kit em {checkout} (falta {Constants.SCRIPT}): passe --kit")
    command = ["node", *Constants.NODE_FLAGS, str(script), "inspect", content_name]
    environment = {**os.environ, Constants.PROJECT_VARIABLE: str(project)}
    try:
        result = subprocess.run(
            command, cwd=project, env=environment, capture_output=True, text=True, check=False,
            timeout=Constants.TIMEOUT_S,
        )  # fmt: skip
    except (OSError, subprocess.TimeoutExpired) as error:
        raise KitInspectError(f"o inspect do kit não rodou: {error}") from error
    try:
        report = json.loads(result.stdout)
    except ValueError as error:
        tail = result.stderr.strip()[-300:]
        raise KitInspectError(f"o inspect do kit não devolveu JSON: {tail}") from error
    if not isinstance(report, dict) or "success" not in report:
        raise KitInspectError("o inspect do kit devolveu um JSON sem `success`")
    return report
