"""Renderiza quadros isolados do 9:16 (mesmo caminho do renderizar916.py) em tempos dados. Uso: quadros916.py saida_dir t1 t2 ..."""  # noqa: E501

import sys
from pathlib import Path

import cenas
from aeroporto import opening
from edicao import Edit
from estudio import Studio
from quadro916 import SAFE, H, W, compose


def frame(stage, ed, t):
    shot, cap = ed.when(t)
    stage.reset()
    stage.safe = SAFE if t >= 15 else None
    if t < 15:
        cenas.face_block1(stage)
        opening(stage, t)
        cenas.focus_block1(stage, t)
    else:
        cenas.draw(stage, t, shot, ed)
    return compose(stage.render(), shot["shot"], cap, t), shot["shot"]


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    stage = Studio(W, H, fit_height=False, zoom=0.8)
    ed = Edit(W, H)
    for a in sys.argv[2:]:
        t = float(a)
        im, name = frame(stage, ed, t)
        im.save(out / f"q_{t:07.2f}_{name}.png")
        print(t, name)
