"""Procura trancos e atravessamentos sem desenhar: pede à página as posições dos 859 quadros e mede saltos.

Uso, na raiz: ~/projetos/auto-play/.venv/bin/python data/episodes/3d/rodizio-adulto-
pt/short-v1/conferir_movimento.py
"""

from __future__ import annotations

import functools
import http.server
import math
import threading

from playwright.sync_api import sync_playwright
from render import AQUI, FPS, SHELL

TAMPO = 0.75


GIRO_CABECA = 9.0  # graus por quadro (270°/s): acima disso ninguém vira a cabeça
GIRO_OLHAR = 20.0  # o olho é mais rápido que a cabeça; uma sacada grande leva uns 2 quadros
FOLGA_MIN = 0.03  # m entre a carne (ou a ponta) e a pele do rosto
FOLGA_TELA = 12  # px entre as duas silhuetas, no quadro de 1080x1920


def tempo(f: int) -> str:
    return f"{f / FPS:.2f}"


def conferir_rotacao(q: list[dict], cortes: set[int]) -> None:
    """Giro da cabeça e do olhar de um quadro para o outro, dentro do mesmo plano.

    Tranco é o giro que muda de passo de repente (a cabeça estava parada e salta); virada rápida passa do
    limite, mas acelera e freia.
    """
    print(f"rotação por quadro dentro do plano (cabeça > {GIRO_CABECA:.0f}°, olhar > {GIRO_OLHAR:.0f}°):")
    for quem in ("garcom", "cliente"):
        for parte, limite in (("cabeca", GIRO_CABECA), ("olhar", GIRO_OLHAR)):
            chave, trancos, rapidas, maior = f"{quem}.{parte}", [], [], (0.0, 0)

            def passo(f: int, chave: str = chave) -> list[float] | None:
                if not 0 < f < len(q) or f in cortes or chave not in q[f] or chave not in q[f - 1]:
                    return None
                return [(b - a + 180) % 360 - 180 for a, b in zip(q[f - 1][chave], q[f][chave], strict=True)]

            for f in range(1, len(q)):
                aqui = passo(f)
                if aqui is None:
                    continue
                giro = max(map(abs, aqui))
                maior = max(maior, (round(giro, 1), f))
                if giro <= limite:
                    continue
                perto = [p for p in (passo(f - 1), passo(f + 1)) if p]
                muda = max(
                    (max(abs(a - b) for a, b in zip(aqui, p, strict=True)) for p in perto), default=giro
                )
                destino = trancos if muda > limite else rapidas
                destino.append(f"{tempo(f)} s q/{f + 1:04d} {giro:.0f}°")
            print(f"  {chave}: maior {maior[0]}° em {tempo(maior[1])} s")
            print("    TRANCO:", ", ".join(trancos) or "nenhum")
            print("    virada rápida, sem salto:", ", ".join(rapidas) or "nenhuma")


def conferir_folga(q: list[dict], cortes: list[int]) -> None:
    """Menor distância, no espaço e na tela, da carne e da ponta do espeto até a pele do rosto, por plano."""
    print(f"carne e ponta do espeto até o rosto (mínimo {FOLGA_MIN * 100:.0f} cm e {FOLGA_TELA} px):")
    limites = [0, *cortes, len(q)]
    for ini, fim in zip(limites, limites[1:], strict=False):
        for quem in ("garcom", "cliente"):
            for parte in ("carne", "ponta"):
                chave = f"folga.{quem}.{parte}"
                fs = [f for f in range(ini, fim) if chave in q[f]]
                if not fs:
                    continue
                perto, junto = min((q[f][chave][0], f) for f in fs), min((q[f][chave][1], f) for f in fs)
                sobre = [f for f in fs if q[f][chave][1] < FOLGA_TELA]
                aviso = "" if perto[0] >= FOLGA_MIN else " ENCOSTA"
                aviso += (
                    f" NA FRENTE em {len(sobre)} quadros ({tempo(sobre[0])} a {tempo(sobre[-1])} s)"
                    if sobre
                    else ""
                )
                print(
                    f"  {tempo(ini)}-{tempo(fim)} s {quem}/{parte}:"
                    f" {perto[0] * 100:.1f} cm ({tempo(perto[1])} s),"
                    f" {junto[0]} px ({tempo(junto[1])} s){aviso}"
                )


def main() -> None:
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a, **k: None  # type: ignore[method-assign]
    srv = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(AQUI))
    )
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        nav = p.chromium.launch(
            executable_path=str(SHELL[-1]),
            ignore_default_args=["--disable-dev-shm-usage"],
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        pg = nav.new_page()
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html?escala=0.1")
        pg.wait_for_function("window.pronto || window.erro", timeout=300000)
        total = pg.evaluate("window.total")
        q = pg.evaluate(f"Array.from({{length:{total}}},(_,f)=>window.medir(f, true))")
        nav.close()
    srv.shutdown()
    cortes = {f for f in range(1, total) if math.dist(q[f]["camera"], q[f - 1]["camera"]) > 0.12}
    print("cortes (s):", [round(f / FPS, 2) for f in sorted(cortes)])
    print("trancos: aceleração acima de 0,025 m/quadro² fora dos cortes")
    pontos = {k for x in q for k in x if not k.startswith("folga.") and not k.endswith((".cabeca", ".olhar"))}
    for chave in sorted(pontos - {"camera"}):
        ruins = []
        for f in range(2, total):
            if {f, f - 1} & cortes or any(chave not in q[i] for i in (f, f - 1, f - 2)):
                continue
            a, b, c = (q[i][chave] for i in (f - 2, f - 1, f))
            ac = math.dist([c[i] - b[i] for i in range(3)], [b[i] - a[i] for i in range(3)])
            if ac > 0.025:
                ruins.append((round(f / FPS, 2), round(ac, 3)))
        if ruins:
            print(" ", chave, ruins[:14])
    conferir_rotacao(q, cortes)
    conferir_folga(q, sorted(cortes))
    print("mãos abaixo do tampo, ou perto do peito de qualquer um:")
    # a ponta do dedo fica ~2,5 cm depois da última junta: a junta precisa passar de 1 cm acima do tampo
    for chave in sorted(k for k in q[10] if k.startswith("cliente.") and k.endswith("3")):
        alturas = [
            (round(x[chave][1] - TAMPO, 3), round(f / FPS, 2))
            for f, x in enumerate(q)
            if chave in x and not 9.9 < f / FPS < 12.05  # na vista de cima as mãos estão no colo
        ]
        print("  dedo", chave, "menor altura sobre o tampo:", min(alturas))
    for chave in ("garcom.LeftHand", "garcom.RightHand", "cliente.LeftHand", "cliente.RightHand"):
        baixo = [
            round(f / FPS, 2)
            for f, x in enumerate(q)
            if chave in x
            and abs(x[chave][0]) < 0.6
            and -0.32 < x[chave][2] < 0.5
            and x[chave][1] < TAMPO + 0.005
        ]
        quem = chave.split(".")[0]
        peito = [
            round(f / FPS, 2)
            for f, x in enumerate(q)
            if chave in x
            and math.dist(
                x[chave], [x[f"{quem}.Hips"][0], x[f"{quem}.Hips"][1] + 0.40, x[f"{quem}.Hips"][2] + 0.12]
            )
            < 0.17
        ]
        print(" ", chave, "tampo:", baixo[:6], "peito:", peito[:6], len(peito))
    solta = max(
        (math.dist(x["cabo"], x["garcom.LeftHand"]) for x in q if "cabo" in x and "garcom.LeftHand" in x),
        default=0,
    )
    print("maior distância entre o punho e o cabo do espeto:", round(solta, 3), "m (a palma fica a ~0,09)")
    pes = [
        (
            round(f / FPS, 2),
            lado,
            round(math.dist(q[f][k][:1] + q[f][k][2:], q[f - 1][k][:1] + q[f - 1][k][2:]) * FPS, 2),
        )
        for lado, k in (("E", "garcom.LeftFoot"), ("D", "garcom.RightFoot"))
        for f in range(1, total)
        if k in q[f]
        and k in q[f - 1]
        and f not in cortes
        and q[f][k][1] < 0.098
        and q[f - 1][k][1] < 0.098
        and math.dist(q[f][k][:1] + q[f][k][2:], q[f - 1][k][:1] + q[f - 1][k][2:]) * FPS > 0.35
    ]
    print("pé no chão andando a mais de 0,35 m/s:", len(pes), pes[:12])


main()
