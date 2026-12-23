"""Arquivos do clipe do kit dentro de um episódio longo (ADR 070); sem I/O."""

from __future__ import annotations

from typing import Final


class KitClipConstants:
    FOLDER: Final = "kit"  # dentro de data/episodes/<id>/
    PLANES_FILE: Final = "planos.json"
    CONTENT_FILE: Final = "content-clipe.json"
    TIMES_FILE: Final = "clipe-tempos.json"
    WORDS_DIRECTORY: Final = "palavras"
    SHEETS_DIRECTORY: Final = "folha"
    MEDIA_KINDS: Final = ("photo", "broll")
    # o `asset_id` dos planos `broll` que tocam o clipe começa por aqui (`capivara-clipe-…`)
    ASSET_PREFIX: Final = "capivara-clipe"
    # o `review` do kit grava `<composição>-<cena>-<start|end>-f<quadro>.png` e, de cada corte,
    # `<composição>-<a>__<b>-cut.png`
    COMPOSITION: Final = "ProductionExplainer"
    FRAME_KINDS: Final = (("end", "fim"), ("start", "comeco"))
    CUTS_PREFIX: Final = "cortes"
    FRAME_SHEET: Final = (2, 3, 960, 540)  # colunas, linhas, largura e altura de cada quadro
    CUT_SHEET: Final = (1, 6, 1940, 180)
