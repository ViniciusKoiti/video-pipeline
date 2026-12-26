"""Um clipe no agente do Flow, com ou sem uma imagem do projeto anexada como ingrediente, custo conferido
antes de aprovar. Cópia do `pensar-demais-pt/gerar_com_ficha.py` com a ficha opcional e o rótulo do download.

Variante do `gerar_clipe.py` (que recarrega a página e perderia o anexo). Rodar pelo .venv do projeto, com a
pasta do
Flow no caminho de módulos e o projeto já aberto na aba:

    PYTHONPATH=scripts/provisorio/flow .venv/bin/python \
        data/episodes/flow/leite-no-fundo-pt/gerar_clipe.py \
        <url-do-projeto> <pedido.txt> <destino.mp4> [--ficha ficha.png] --custo 30 --telas <pasta>

Para sem gastar se o anexo não entrar na caixa ou se a confirmação do agente não citar exatamente o custo
esperado.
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
}).filter(x => x[2] > 100 && x[0] > 240 && x[0] < 1500 && x[1] > 60)"""
MSGS = (
    "() => [...document.querySelectorAll('[class*=message], [class*=response], [class*=turn]')]"
    ".map(e => (e.innerText||'').trim()).filter(t => t.length > 20)"
)
ANEXOS = """() => [...document.querySelectorAll('img')].filter(e => {
    const r = e.getBoundingClientRect(); return r.x > 1560 && r.y > 120 && r.width > 40 && r.width < 58
}).length"""


def anexar(pg, ficha: str, telas: Path) -> None:
    if pg.evaluate(ANEXOS):
        sys.exit("PARADO: já há um anexo na caixa; limpe antes")
    pg.get_by_role("button", name="Adicionar elementos à caixa de comando").click()
    pg.wait_for_timeout(3000)
    item = pg.locator(f"text={ficha} >> visible=true").first
    caixa = item.bounding_box()
    if not caixa:
        sys.exit(f"PARADO: {ficha} não aparece no seletor")
    pg.mouse.move(caixa["x"] + 20, caixa["y"] + 8)
    pg.wait_for_timeout(600)
    pg.mouse.click(caixa["x"] + 40, caixa["y"] + 10)
    pg.wait_for_timeout(2500)
    pg.screenshot(path=str(telas / "1-seletor.png"))
    incluir = pg.get_by_role("button", name="Incluir no comando")
    if not pg.evaluate(ANEXOS) and incluir.count():  # às vezes o clique na miniatura já inclui
        incluir.first.click()
        pg.wait_for_timeout(2500)
    if pg.evaluate(ANEXOS) != 1:
        sys.exit("PARADO: o anexo não entrou na caixa de comando")


def baixar(pg, rotulo: str) -> Path | None:
    antes = set(DOWNLOADS.iterdir())
    pg.get_by_role("button", name="Baixar mídia").first.click()
    pg.wait_for_timeout(2500)
    pg.locator(f"text=/{rotulo}/ >> visible=true").first.click()
    novo, t0 = None, time.time()
    while time.time() - t0 < 300 and not novo:
        prontos = [f for f in set(DOWNLOADS.iterdir()) - antes if not f.name.endswith(".crdownload")]
        novo = prontos[0] if prontos else None
        if not novo:
            time.sleep(3)
    return novo


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("pedido")
    ap.add_argument("destino")
    ap.add_argument("--ficha")
    ap.add_argument("--custo", type=int, default=30)
    ap.add_argument("--rotulo", default="720p.*[Tt]amanho original")
    ap.add_argument("--espera", type=int, default=900)
    ap.add_argument("--telas", required=True)
    ap.add_argument("--pendente", action="store_true")
    a = ap.parse_args()
    telas = Path(a.telas)
    telas.mkdir(parents=True, exist_ok=True)
    texto = Path(a.pedido).read_text(encoding="utf-8").strip()
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = conectar(p)
        cdp = b.new_browser_cdp_session()
        cdp.send(
            "Browser.setDownloadBehavior",
            {"behavior": "allow", "downloadPath": str(DOWNLOADS), "eventsEnabled": True},
        )
        pg = aba_flow(b)
        if not pg.url.startswith(a.projeto):
            pg.goto(a.projeto, wait_until="domcontentloaded", timeout=60000)
            pg.wait_for_timeout(9000)
        antes_tiles = len(pg.evaluate(TILES))
        aprovar = pg.locator("div[role=radio]:has(span.option-label:text-is('Aprovar'))")
        antes_aprovar = aprovar.count()
        if not a.pendente:  # --pendente: o pedido já foi enviado e a confirmação do agente espera na tela
            if a.ficha:
                anexar(pg, a.ficha, telas)
            caixa = pg.locator("div[contenteditable=true] >> visible=true").last
            caixa.click()
            caixa.fill(texto)
            pg.wait_for_timeout(800)
            pg.screenshot(path=str(telas / "2-pedido.png"))
            if a.ficha and pg.evaluate(ANEXOS) != 1:
                sys.exit("PARADO: o anexo sumiu ao escrever o pedido")
            pg.keyboard.press("Enter")
        # espera a resposta do agente, e não a contagem de botões: o histórico da conversa carrega aos poucos
        # e
        # fazia a contagem subir antes de o agente responder (C4, 2026-12-10: parou sem aprovar, sem gastar)
        t0, resp = time.time(), ""
        while time.time() - t0 < 360:
            pg.wait_for_timeout(5000)
            msgs = pg.evaluate(MSGS)
            resp = " ".join((msgs[-1] if msgs else "").split())
            if "créditos?" in resp and not resp.startswith(texto[:60]):
                break
        pg.wait_for_timeout(2000)
        antes_aprovar = 0
        print("agente:", resp[:700])
        pg.screenshot(path=str(telas / "3-confirmacao.png"))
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
        pg.screenshot(path=str(telas / "4-item.png"))
        novo = baixar(pg, a.rotulo)
        print("url do item:", pg.url)
        pg.goto(a.projeto, wait_until="domcontentloaded", timeout=60000)
    print("baixado:", novo)
    if novo:
        shutil.copy(novo, a.destino)
        print("->", a.destino)


if __name__ == "__main__":
    main()
