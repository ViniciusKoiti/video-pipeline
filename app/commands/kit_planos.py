"""`vp kit planos <id>`: os planos de mídia do roteiro medidos pela voz real, em `kit/planos.json`
(ADR 070)."""

from __future__ import annotations

import argparse

from app.commands.kit_files import kit_folder, scene_voices, voice_durations, write_json
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.ports import Context
from app.pipeline.visuals.kit_clip.planes import clip_planes


def run(args: argparse.Namespace, context: Context) -> int:
    scenes, paths = scene_voices(context, args.episode_id)
    durations = voice_durations(paths)
    planes = clip_planes(scenes.scenes, durations)
    target = kit_folder(context, args.episode_id) / Constants.PLANES_FILE
    write_json(target, [plane.model_dump() for plane in planes])
    covered = sum(plane.seconds for plane in planes)
    voice = sum(durations.values()) / 1000
    count = len(scenes.scenes)
    print(f"planos: {len(planes)} de mídia em {count} cenas; {covered:.1f} s de {voice:.1f} s da voz")
    print(f"escrito {Constants.FOLDER}/{Constants.PLANES_FILE}")
    return 0
