"""`vp short cortar <pasta>`: o Short cortado de um longo, pelo `corte.json` da pasta (ADR 066).

Entradas na pasta do Short: `corte.json`, `personagem.mp4` e `content.voz.json` (cenas `abertura` e `fecho`,
feitos com `vp short voz`, `tempos` e `juntar`). O longo é só leitura. Escreve o MP4 de `saida` e a legenda
`.ass` de mesmo nome; recusa sobrescrever.
"""

from __future__ import annotations

import argparse

from app.media.loudness import integrated_lufs, loudness_problem
from app.media.probe import duration_ms
from app.media.short_cut import render_cut
from app.pipeline.constants.short_cut_constants import ShortCutInputConstants as Constants
from app.pipeline.models.short_cut import ShortCut
from app.pipeline.ports import Context
from app.pipeline.schemas import EpisodeManifest
from app.pipeline.short.cut import cut_spec, short_id
from app.pipeline.short.cut_captions import cut_ass, long_cues
from app.pipeline.short.cut_error import ShortCutInputError


def run(args: argparse.Namespace, context: Context) -> int:
    store = context.store
    episode_id = short_id(store, args.folder)
    with store.lock(episode_id):
        cut = store.read(episode_id, Constants.FILE, ShortCut)
        out = store.path(episode_id, cut.saida).resolve()
        if out.exists():
            raise ShortCutInputError(f"{out.name} já existe; mude `saida` no {Constants.FILE}")
        episode = store.read(cut.longo, "episode.json", EpisodeManifest)
        srt = store.path(cut.longo, "captions.srt")
        if not srt.is_file():
            raise ShortCutInputError(f"{cut.longo}: falta captions.srt")
        spec = cut_spec(store, context.review, episode_id, cut, episode)
        ass = render_cut(spec, cut_ass(cut, long_cues(srt.read_text(encoding="utf-8")), spec), out)
    if cut.motivo_da_previa:
        print(f"atenção: cortado da prévia do longo ({cut.motivo_da_previa})")
    lufs = integrated_lufs(out)
    problem = loudness_problem(lufs)
    print(
        f"cortar: {out} ({duration_ms(out) / 1000:.1f} s), cenas {cut.cenas} de {cut.longo}; "
        f"volume {lufs:.1f} LUFS",
        f"— alerta: {problem}" if problem else "ok",
    )
    print(f"legenda: {ass}")
    print(f"depois de assistir: vp short gate {out} <post.json> --episodio {episode_id}")
    return 0
