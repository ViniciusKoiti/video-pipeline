"""Ciclo completo de um clipe no agente do Flow: pede, confere o custo, aprova só este, espera e baixa.

Uso (pelo .venv/bin/python do projeto, sem -I, de dentro desta pasta):
    clipe.py <url-do-projeto> <pedido.txt> <destino.mp4> [--custo 30] [--espera 900]

Para sem gastar se a confirmação do agente não citar exatamente o custo esperado. Baixa "720p Tamanho
original".
"""

import argparse
import re
import shutil
import sys
import time
from pathlib import Path

from comum import DOWNLOADS, aba_flow, conectar
from playwright.sync_api import sync_playwright

TILES = """() => [...document.querySelectorAll('img, video')].map(e => {
    const r = e.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width)]
}).filter(x => x[2] > 150 && x[0] > 240 && x[0] < 1500 && x[1] > 60)"""


def ultima_resposta(pg) -> str:
    msgs = pg.evaluate(
        "() => [...document.querySelectorAll('[class*=message], [class*=response], [class*=turn]')]"
        ".map(e => (e.innerText||'').trim()).filter(t => t.length > 20)"
    )
    return msgs[-1] if msgs else ""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("pedido")
    ap.add_argument("destino")
    ap.add_argument("--custo", type=int, default=30)
    ap.add_argument("--espera", type=int, default=900)
    a = ap.parse_args()
    texto = Path(a.pedido).read_text(encoding="utf-8").strip()
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = conectar(p)
        cdp = b.new_browser_cdp_session()
        cdp.send(
            "Browser.setDownloadBehavior",
            {"behavior": "allow", "downloadPath": str(DOWNLOADS), "eventsEnabled": True},
        )
        pg = aba_flow(b, a.projeto)
        pg.wait_for_timeout(9000)
        antes_tiles = len(pg.evaluate(TILES))
        aprovar = pg.locator("div[role=radio]:has(span.option-label:text-is('Aprovar'))")
        antes_aprovar = aprovar.count()  # confirmações antigas continuam na tela: espera uma nova
        caixa = pg.locator("div[contenteditable=true] >> visible=true").last
        caixa.click()
        caixa.fill(texto)
        pg.wait_for_timeout(800)
        pg.keyboard.press("Enter")
        t0 = time.time()
        while time.time() - t0 < 360 and aprovar.count() <= antes_aprovar:
            pg.wait_for_timeout(5000)
        pg.wait_for_timeout(2000)
        resp = " ".join(ultima_resposta(pg).split())
        print("agente:", resp[:400])
        custos = [int(x) for x in re.findall(r"custa\s+(\d+)\s+créditos", resp)]
        if aprovar.count() <= antes_aprovar or custos != [a.custo]:
            sys.exit(f"PARADO sem aprovar: confirmação ausente ou custo diferente de {a.custo} ({custos})")
        aprovar.last.click()
        print("aprovado:", a.custo, "créditos")
        t1 = time.time()
        while time.time() - t1 < a.espera:
            pg.wait_for_timeout(30000)
            pg.goto(a.projeto, wait_until="domcontentloaded", timeout=60000)
            pg.wait_for_timeout(9000)
            if len(pg.evaluate(TILES)) > antes_tiles:
                break
        tiles = sorted(pg.evaluate(TILES), key=lambda t: (t[1], t[0]))
        if len(tiles) <= antes_tiles:
            sys.exit(
                "PARADO: o clipe não apareceu na grade a tempo (créditos já gastos; conferir no projeto)"
            )
        x, y, w = tiles[0]
        print("pronto após", int(time.time() - t1), "s; abrindo o item mais novo")
        pg.mouse.click(x + w / 2, y + 60)
        pg.wait_for_timeout(9000)
        antes = set(DOWNLOADS.iterdir())
        pg.get_by_role("button", name="Baixar mídia").first.click()
        pg.wait_for_timeout(2500)
        pg.locator("text=720p Tamanho original >> visible=true").first.click()
        novo, t2 = None, time.time()
        while time.time() - t2 < 240 and not novo:
            prontos = [f for f in set(DOWNLOADS.iterdir()) - antes if not f.name.endswith(".crdownload")]
            novo = prontos[0] if prontos else None
            if not novo:
                time.sleep(3)
        print("título do item:", pg.title(), "| url:", pg.url)
        pg.goto(a.projeto, wait_until="domcontentloaded", timeout=60000)
    print("baixado:", novo)
    if novo:
        shutil.copy(novo, a.destino)
        print("->", a.destino)


if __name__ == "__main__":
    main()
