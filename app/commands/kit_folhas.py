"""`vp kit folhas <id> <pasta> [<pasta> ...]`: folhas de quadros em `kit/folha/`, das pastas do `review` do
kit, sem render de vídeo (ADR 070).

As pastas vão da mais nova para a mais antiga (relativas a `kit/`): a cena revista depois de um ajuste
substitui a da conferência completa. A ordem é a do vídeo (`clipe-tempos.json`). Saem `fim-NN.jpg` (último
quadro de cada cena), `comeco-NN.jpg` (primeiro) e `cortes-NN.jpg` (três quadros antes e três depois de
cada corte). As folhas antigas de mesmo nome são trocadas.
"""

from __future__ import annotations

import argparse

from app.commands.kit_files import kit_folder, read_json
from app.media.frame_sheet import build_frame_sheets
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.ports import Context
from app.pipeline.visuals.kit_clip.error import KitClipError
from app.pipeline.visuals.kit_clip.review_frames import cut_strips, scene_frames


def run(args: argparse.Namespace, context: Context) -> int:
    kit = kit_folder(context, args.episode_id)
    folders = [kit / folder for folder in args.pastas]
    missing = [str(folder) for folder in folders if not folder.is_dir()]
    if missing:
        raise KitClipError(f"pasta do review que não existe: {', '.join(missing)}")
    order = [str(row["id"]) for row in read_json(kit / Constants.TIMES_FILE)]
    sheets = kit / Constants.SHEETS_DIRECTORY
    redone: set[str] = set()
    for kind, prefix in Constants.FRAME_KINDS:
        files, again = scene_frames(folders, order, kind, args.composicao)
        redone |= again
        pages = build_frame_sheets(files, sheets, prefix, Constants.FRAME_SHEET)
        print(f"{prefix}: {len(pages)} folhas, {len(files)} cenas")
    strips = cut_strips(folders, order, redone, args.composicao)
    pages = build_frame_sheets(strips, sheets, Constants.CUTS_PREFIX, Constants.CUT_SHEET)
    print(
        f"cortes: {len(pages)} folhas, {len(strips)} de {max(len(order) - 1, 0)} cortes; "
        f"cenas revistas depois do ajuste: {sorted(redone, key=order.index)}"
    )
    return 0
