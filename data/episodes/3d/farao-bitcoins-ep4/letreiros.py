"""Encaixa letreiros 3D no quadro visível (9:16): nenhum letreiro fica cortado pelas bordas nem sob as tarjas do alto.

Só mexe no letreiro que cruza a borda da área segura: reduz (se for mais largo que ela) e desloca no plano da tela.
Letreiro inteiro dentro da área, ou totalmente fora do quadro, não é tocado. Não altera câmera, cortes, fala nem tempo.
"""  # noqa: E501

import numpy as np


def screen_box(vp, m, w, h):
    """Caixa na tela (pixels) do quadrilátero do letreiro. m: matriz do letreiro (já com escala w, h)."""
    pts = np.array([[-0.5, 0, 0, 1], [0.5, 0, 0, 1], [0.5, 0, 1, 1], [-0.5, 0, 1, 1]], "f8")
    c = (vp.astype("f8") @ m.astype("f8") @ pts.T).T
    ndc = c[:, :2] / c[:, 3:4]
    xs = (ndc[:, 0] + 1) / 2 * w
    ys = (1 - ndc[:, 1]) / 2 * h
    return xs.min(), ys.min(), xs.max(), ys.max()


def fit(stage, safe):
    """safe = (x0, y0, x1, y1) em pixels. Devolve a lista de ajustes feitos: (texto, escala, dx, dy)."""
    x0, y0, x1, y1 = safe
    k = stage.w / stage.radius  # pixels por metro, igual nos dois eixos
    log = []
    for n, (txt, m, bg, ink) in enumerate(stage.texts):
        bx0, by0, bx1, by1 = screen_box(stage.vp, m, stage.w, stage.h)
        if bx1 <= 0 or bx0 >= stage.w or by1 <= 0 or by0 >= stage.h:
            continue  # totalmente fora do quadro: não aparece, nada a cortar
        if bx0 >= x0 and bx1 <= x1 and by0 >= y0:
            continue  # já inteiro na área segura
        s = min(1.0, (x1 - x0) / (bx1 - bx0))
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        hw, hh = (bx1 - bx0) / 2 * s, (by1 - by0) / 2 * s
        nx = min(max(cx, x0 + hw), x1 - hw)
        ny = max(cy, y0 + hh)
        dx, dy = (nx - cx) / k, -(ny - cy) / k  # metros na câmera (x para a direita, y para cima)
        # m = parent @ trans(p, (w,1,h), rot). Centro do quadrilátero = m @ (0,0,.5,1). Escala sobre o centro.
        centre = (m @ np.array([0, 0, 0.5, 1], "f4"))[:3]
        sm = m.copy()
        sm[:3, 0] *= s  # coluna da largura
        sm[:3, 2] *= s  # coluna da altura
        newc = centre + stage.cam_right * dx + stage.cam_up * dy
        sm[:3, 3] = newc - sm[:3, 2] * 0.5
        stage.texts[n] = (txt, sm, bg, ink)
        log.append((txt, round(s, 2), round(nx - cx), round(ny - cy)))
    return log
