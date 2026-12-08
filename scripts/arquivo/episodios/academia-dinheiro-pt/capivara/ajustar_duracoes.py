"""Ajusta a duração de cada cena do `content.json` ao tempo em que a mídia fica na tela no render do
explainer.

No template, o fundo (foto ou B-roll) continua na tela por baixo dos painéis de número, palavra e gráfico
até a próxima mídia da cena (ADR 011); o B-roll continua do quadro em que parou (ADR 031). Por isso o clipe
da capivara precisa ter, para cada tomada, os mesmos quadros que o render conta (`_media_frames`), na ordem
do vídeo.

Lê o `episode.json` (gerado por `vp render <id> --no-render --voz azure_speech`) e reescreve só os
`durationSec` do `content.json`, na ordem dos planos `broll` do clipe. Rodar da raiz do repositório:

    uv run python data/episodes/academia-dinheiro-pt/capivara/ajustar_duracoes.py
"""

from __future__ import annotations

import json
from pathlib import Path

from app.pipeline.schemas import EpisodeManifest
from app.render.remotion import RemotionEngine, _media_frames

EPISODIO = Path("data/episodes/academia-dinheiro-pt")
CONTENT = EPISODIO / "capivara" / "content.json"
CLIPE = "capivara-clipe"


def main() -> int:
    episode = EpisodeManifest.model_validate_json((EPISODIO / "episode.json").read_text())
    props = RemotionEngine().scene_props(episode, EPISODIO, preview=False)
    fps = props[0]["fps"]
    quadros: list[int] = []
    for scene in props:
        for j, shot in enumerate(scene["shots"]):
            if shot["spec"]["kind"] == "broll" and str(shot["spec"].get("asset_id", "")).startswith(CLIPE):
                quadros.append(_media_frames(scene["shots"], j, scene["frames"]))
    content = json.loads(CONTENT.read_text())
    if len(quadros) != len(content["scenes"]):
        n = len(content["scenes"])
        raise SystemExit(f"{len(quadros)} planos do clipe no episódio, {n} cenas no content.json")
    if content["fps"] != fps:
        raise SystemExit(f"fps do render final ({fps}) diferente do content.json ({content['fps']})")
    for cena, q in zip(content["scenes"], quadros, strict=True):
        cena["durationSec"] = round(q / fps, 6)
    CONTENT.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(quadros)} cenas, {sum(quadros)} quadros = {sum(quadros) / fps:.2f} s a {fps} fps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
