"""`vp short ritmo <pasta> <narracao.json> [--pausas JSON] [--saida DIR]`: pausas e velocidade (ADR 069).

Lê o `pausas.json` da pasta e as falas do `vp short palavras` e grava `narracao-final.wav` e
`tempos-final.json` (o que a cena lê) em `--saida`, por padrão a própria pasta. Pode ser repetido à vontade:
não gera voz nem ouve de novo. Fora da faixa de palavras por segundo, ou com sobra depois da última palavra,
sai como `atenção`.
"""

from __future__ import annotations

import argparse

from app.pipeline.constants.short_pace_rules_constants import ShortPaceRulesConstants as Rules
from app.pipeline.motion_inputs import load_narration
from app.pipeline.ports import Context
from app.pipeline.short.pace import load_pace, pace_narration, prepared_lines
from app.pipeline.short.speech import spoken_lines
from app.pipeline.short.voice import production_id


def run(args: argparse.Namespace, context: Context) -> int:
    narration = load_narration(args.narration)
    folder = context.store.path(production_id(context.store, args.folder), "")
    plan = load_pace(args.pausas or folder / Rules.PLAN_FILE)
    entries = prepared_lines(folder, args.narration.stem, spoken_lines(narration))
    out_dir = args.saida or folder
    total, scenes, notes = pace_narration(folder, entries, plan, out_dir)
    for scene in scenes:
        words = " ".join(f"{word['text']}@{word['start_ms']}" for word in scene["palavras"])
        print(f"{scene['n']:2d} {scene['inicio']:6d}–{scene['fim']:6d}  {words}")
    for note in notes:
        print(f"atenção {note}")
    print(f"ritmo: {total / 1000:.2f} s; {out_dir / Rules.AUDIO_FILE} e {Rules.TIMES_FILE}")
    return 0
