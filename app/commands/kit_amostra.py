"""`vp kit amostra <id> <saida.json> [cena ...]`: só as cenas pedidas do clipe, para o `review` do kit
(quadros, sem render de vídeo). Sem cenas, entram todas. A saída fica em `kit/` (ADR 070)."""

from __future__ import annotations

import argparse

from app.commands.kit_files import kit_folder, read_json, write_json
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.ports import Context
from app.pipeline.visuals.kit_clip.content import sample, scene_ids
from app.pipeline.visuals.kit_clip.error import KitClipError


def run(args: argparse.Namespace, context: Context) -> int:
    kit = kit_folder(context, args.episode_id)
    if args.saida in (Constants.CONTENT_FILE, Constants.PLANES_FILE, Constants.TIMES_FILE):
        raise KitClipError(f"{args.saida} é arquivo do clipe: dê outro nome à amostra")
    picked = sample(read_json(kit / Constants.CONTENT_FILE), args.cenas)
    write_json(kit / args.saida, picked)
    print(f"{Constants.FOLDER}/{args.saida}: {len(scene_ids(picked))} cenas")
    return 0
