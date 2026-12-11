"""`vp kit`: o clipe do kit que toca como B-roll de um episódio longo (ADR 070).

A direção de arte (o que entra em cada quadro e o que o personagem faz) segue num script do episódio, em
`data/episodes/<id>/kit/`; o que se repetia igual de um episódio para o outro virou verbo:

- `vp kit planos <id>`: os planos de mídia do roteiro medidos pela voz real, em `kit/planos.json`.
- `vp kit montar <id>`: o clipe a partir de `kit/direcao.py`, e o `inspect` do kit sobre ele.
- `vp kit palavras <id> [cena ...]`: o tempo de cada palavra da voz, para a boca do personagem.
- `vp kit amostra <id> <saida.json> [cena ...]`: só as cenas pedidas do clipe, para o `review` do kit.
- `vp kit folhas <id> <pasta> [<pasta> ...]`: folhas de quadros das pastas do `review`, sem render.
- `vp kit duracoes <id>`: a duração de cada cena do clipe igual aos quadros que o render conta.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from app.commands import kit_amostra, kit_duracoes, kit_folhas, kit_montar, kit_palavras, kit_planos
from app.media.constants.kit_inspect_constants import KitInspectConstants
from app.pipeline.constants.kit_clip_constants import KitClipConstants as Constants
from app.pipeline.ports import Context


def add_arguments(parser: argparse.ArgumentParser) -> None:
    verbs = parser.add_subparsers(dest="kit_command", required=True)
    planos = verbs.add_parser("planos", help="os planos de mídia do roteiro medidos pela voz real")
    planos.add_argument("episode_id", metavar="id", help="identificador do episódio")
    montar = verbs.add_parser("montar", help="o clipe a partir de kit/direcao.py, e o inspect do kit")
    montar.add_argument("episode_id", metavar="id", help="identificador do episódio")
    montar.add_argument("--sem-inspect", action="store_true", help="só grava o clipe, sem chamar o kit")
    montar.add_argument(
        "--kit", type=Path, default=KitInspectConstants.CHECKOUT, metavar="PASTA", help="checkout do kit"
    )
    palavras = verbs.add_parser("palavras", help="o tempo de cada palavra da voz, para a boca do personagem")
    palavras.add_argument("episode_id", metavar="id", help="identificador do episódio")
    palavras.add_argument("cenas", nargs="*", metavar="cena", help="ids do roteiro (S01 ...); sem ids, todas")
    amostra = verbs.add_parser("amostra", help="só as cenas pedidas do clipe, para o review do kit")
    amostra.add_argument("episode_id", metavar="id", help="identificador do episódio")
    amostra.add_argument("saida", metavar="saida.json", help="nome do arquivo, gravado em kit/")
    amostra.add_argument("cenas", nargs="*", metavar="cena", help="ids do clipe (S03-p0 ...); sem ids, todas")
    folhas = verbs.add_parser("folhas", help="folhas de quadros das pastas do review do kit, sem render")
    folhas.add_argument("episode_id", metavar="id", help="identificador do episódio")
    folhas.add_argument("pastas", nargs="+", metavar="pasta", help="da mais nova para a mais antiga, em kit/")
    folhas.add_argument(
        "--composicao", default=Constants.COMPOSITION, metavar="NOME", help="composição do kit"
    )
    duracoes = verbs.add_parser("duracoes", help="a duração de cada cena do clipe pelos quadros do render")
    duracoes.add_argument("episode_id", metavar="id", help="identificador do episódio")
    duracoes.add_argument(
        "--ativo", default=Constants.ASSET_PREFIX, metavar="PREFIXO", help="começo do asset_id"
    )


def run(args: argparse.Namespace, context: Context) -> int:
    match args.kit_command:
        case "planos":
            return kit_planos.run(args, context)
        case "montar":
            return kit_montar.run(args, context)
        case "palavras":
            return kit_palavras.run(args, context)
        case "amostra":
            return kit_amostra.run(args, context)
        case "folhas":
            return kit_folhas.run(args, context)
    return kit_duracoes.run(args, context)
