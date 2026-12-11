"""`vp kit palavras <id> [cena ...]`: o tempo de cada palavra da voz, para a boca do personagem (ADR 070).

O reconhecedor local (`speech_check` no `providers.toml`) ouve o WAV que vai ao vídeo e grava
`kit/palavras/<wav>.json`. Sem cenas, ouve todas; a que já tem arquivo não é ouvida de novo.
"""

from __future__ import annotations

import argparse
import os

from app.commands.kit_files import kit_folder, scene_voices
from app.pipeline.ports import Context
from app.pipeline.visuals.kit_clip.error import KitClipError
from app.pipeline.visuals.kit_clip.words import scene_words, words_path


def run(args: argparse.Namespace, context: Context) -> int:
    os.environ.setdefault("HF_HUB_OFFLINE", "1")  # o modelo vem do cache; nada é baixado
    scenes, paths = scene_voices(context, args.episode_id)
    wanted = args.cenas or [scene.id for scene in scenes.scenes]
    unknown = [scene_id for scene_id in wanted if scene_id not in paths]
    if unknown:
        raise KitClipError(f"cenas que não existem no roteiro: {', '.join(unknown)}")
    kit = kit_folder(context, args.episode_id)
    for scene_id in wanted:
        rows, heard_now = scene_words(context.speech_checker, scenes.language, scene_id, paths[scene_id], kit)
        name = words_path(kit, paths[scene_id]).name
        if heard_now:
            print(f"{scene_id}: {len(rows)} palavras -> {name}: {' '.join(str(row[0]) for row in rows)}")
        else:
            print(f"{scene_id}: já ouvida ({name})")
    return 0
