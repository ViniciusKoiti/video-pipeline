"""`vp kit duracoes <id>`: a duração de cada cena do clipe igual ao tempo em que a mídia fica na tela no
render do explainer (ADR 070).

Passo posterior ao gate 3 do clipe: os planos `broll` do `scenes.json` já têm o `asset_id` do clipe e o
`episode.json` existe (`vp render <id> --no-render`). O template continua o B-roll do quadro em que parou
(ADR 031), então cada cena do clipe precisa ter os quadros que o render conta. Reescreve só os
`durationSec` de `kit/content-clipe.json`; se a voz mudar, gere o clipe de novo antes.
"""

from __future__ import annotations

import argparse

from app.commands.kit_files import kit_folder, read_json, write_json
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.ports import Context
from app.pipeline.schemas import EpisodeManifest
from app.pipeline.visuals.kit_clip.content import asset_frames, snap_durations
from app.pipeline.visuals.kit_clip.error import KitClipError
from app.render.base import ScenePropsEngine


def run(args: argparse.Namespace, context: Context) -> int:
    store = context.store
    if not store.exists(args.episode_id, "episode.json"):
        raise KitClipError(f"falta o episode.json: rode `vp render {args.episode_id} --no-render` antes")
    episode = store.read(args.episode_id, "episode.json", EpisodeManifest)
    engine = context.renderer(episode.format)
    if not isinstance(engine, ScenePropsEngine):
        raise KitClipError(f"o motor do formato {episode.format} não monta por quadros: não há o que contar")
    props = engine.scene_props(episode, store.path(args.episode_id, ""), preview=False)
    frames = asset_frames(props, args.ativo)
    if not frames:
        raise KitClipError(f"nenhum plano `broll` com ativo começando por {args.ativo!r} no episode.json")
    fps = int(props[0]["fps"])
    target = kit_folder(context, args.episode_id) / Constants.CONTENT_FILE
    content, largest = snap_durations(read_json(target), frames, fps)
    write_json(target, content)
    total = sum(frames)
    seconds = total / fps
    print(f"{len(frames)} cenas, {total} quadros = {seconds:.2f} s a {fps} fps; maior ajuste {largest:.3f} s")
    return 0
