"""Procura trancos sem desenhar: lê saida/medidas.json (render_gpu.py medir saida/medidas.json).

Dentro de cada plano, acusa cabeça que gira mais de 9° por quadro, ponto do corpo com salto de aceleração
acima de 2,5 cm/quadro², mão abaixo do tampo e mão perto do peito. Uso: python3 conferir_movimento.py
"""

import json
import math
from pathlib import Path

AQUI = Path(__file__).resolve().parent
q = json.loads((AQUI / "saida/medidas.json").read_text())
FPS, TAMPO = 30, -9
achados: dict[tuple, list] = {}
for f in range(2, len(q)):
    a, b, c = q[f - 2], q[f - 1], q[f]
    if not a["plano"] == b["plano"] == c["plano"]:
        continue
    for k in c:
        if k in ("plano", "camera") or k.endswith(".boca") or k not in a or k not in b:
            continue
        if k.endswith(".cabeca"):
            giro = max(abs((y - x + 180) % 360 - 180) for x, y in zip(b[k], c[k], strict=True))
            if giro > 9:
                achados.setdefault((c["plano"], k, "graus/quadro"), []).append((round(f / FPS, 2), giro))
            continue
        ac = math.dist([z - y for y, z in zip(b[k], c[k])], [y - x for x, y in zip(a[k], b[k])])  # noqa: B905
        if ac > 0.025:
            achados.setdefault((c["plano"], k, "m/quadro2"), []).append((round(f / FPS, 2), round(ac, 3)))
for f, x in enumerate(q):
    for quem in ("atendente", "cliente"):
        for lado in ("Left", "Right"):
            dedo, mao = x.get(f"{quem}.{lado}HandMiddle3"), x.get(f"{quem}.{lado}Hand")
            if not dedo:
                continue
            if abs(dedo[2]) < 0.35 and dedo[1] < TAMPO + 0.005:
                achados.setdefault((x["plano"], f"{quem}.{lado}", "dedo no tampo"), []).append(
                    (round(f / FPS, 2), round(dedo[1] - TAMPO, 3))
                )
            frente = 1 if quem == "atendente" else -1
            peito = [x[f"{quem}.Spine2"][0] - 0.12 * frente, x[f"{quem}.Spine2"][1], x[f"{quem}.Spine2"][2]]
            if math.dist(mao, peito) < 0.17:
                achados.setdefault((x["plano"], f"{quem}.{lado}", "mão no peito"), []).append(
                    (round(f / FPS, 2), 0)
                )
print(len(q), "quadros;", sum(map(len, achados.values())), "avisos")
for (plano, quem, tipo), avisos in sorted(achados.items()):
    print(
        f"plano {plano + 1:2d} {quem:28s} {tipo:14s} {len(avisos)}x "
        f"{avisos[0][0]}-{avisos[-1][0]} s, pior {max(avisos, key=lambda z: abs(z[1]))}"
    )
