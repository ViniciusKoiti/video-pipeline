"""`vp short palavras <pasta> <narracao.json>`: o tempo de cada palavra das falas do Short (ADR 069).

Parte do registro do `vp short voz`: nivela cada fala (a curta demais para o nivelador recebe ganho direto,
com aviso), tira o silêncio das pontas para `voice/aparadas/` e ouve cada uma com o reconhecedor local
(`speech_check` no `providers.toml`). Grava `voice/palavras-<narração>.json`. Confira o que foi ouvido:
palavra errada pede nova tomada com `vp short voz ... --refazer <falas>`.
"""

from __future__ import annotations

import argparse
import os

from app.pipeline.motion_inputs import load_narration
from app.pipeline.ports import Context
from app.pipeline.short.speech import record_path, voiced_lines
from app.pipeline.short.voice import production_id
from app.pipeline.short.words import Entry, line_words, words_path


def _show(entry: Entry, note: str | None) -> None:
    heard = " ".join(word["text"].strip() for word in entry["recognized"])
    print(f"{entry['id']:16s} {entry['dur_ms']:5d} ms  ouvido: {heard}")
    print("    " + " ".join(f"{word['text']}@{word['start_ms']}" for word in entry["words"]))
    if note:
        print(f"  atenção {entry['id']}: {note}")


def run(args: argparse.Namespace, context: Context) -> int:
    os.environ.setdefault("HF_HUB_OFFLINE", "1")  # o modelo vem do cache; nada é baixado
    narration = load_narration(args.narration)
    folder = context.store.path(production_id(context.store, args.folder), "")
    stem = args.narration.stem
    lines = voiced_lines(folder, narration, record_path(args.folder, args.narration))
    entries = line_words(context.speech_checker, narration.language, lines, folder, stem, _show)
    total = sum(entry["dur_ms"] for entry in entries)
    where = words_path(folder, stem).relative_to(folder)
    print(f"palavras: {len(entries)} fala(s), {total / 1000:.1f} s sem as pontas; registro em {where}")
    return 0
