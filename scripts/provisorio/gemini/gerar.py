"""Gera uma imagem ou um vídeo numa conversa nova do Gemini e baixa no tamanho original.

Uso (pelo .venv/bin/python do projeto, sem -I, de dentro desta pasta):
    gerar.py <imagem|video> <prompt.txt> <destino> [--anexo arquivo] [--print saida.png] [--conversa URL]
        [--sem-ferramenta]

Abre uma conversa nova, liga a ferramenta ("Criar imagem" ou "Criar vídeo") pelo menu "+", anexa o arquivo (se
houver),
manda o pedido, espera a mídia e baixa pelo botão de download do Gemini numa pasta da home (o Chromium do snap
não grava
fora dela). Imprime a URL da conversa para conferir depois.
"""

import argparse
import shutil
import time
from pathlib import Path

from comum import DOWNLOADS, conectar
from playwright.sync_api import sync_playwright

FERRAMENTA = {"imagem": "Criar imagem", "video": "Criar vídeo"}
SELETOR = {"imagem": "model-response img", "video": "model-response video"}


def contar(pg, tipo: str) -> int:
    if tipo == "imagem":
        return pg.evaluate(
            "() => [...document.querySelectorAll('model-response img')].filter(i => i.naturalWidth >= 500)"
            ".length"
        )
    return pg.evaluate(
        "() => [...document.querySelectorAll('model-response video')]"
        ".filter(v => (v.currentSrc || v.src) && v.duration > 1).length"
    )


def pronta(pg, tipo: str, base: int = 0) -> bool:
    return contar(pg, tipo) > base


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=FERRAMENTA)
    ap.add_argument("prompt")
    ap.add_argument("destino")
    ap.add_argument("--anexo")
    ap.add_argument("--print", dest="shot")
    ap.add_argument("--espera", type=int, default=420)
    ap.add_argument("--conversa", help="URL de uma conversa existente: o pedido vai como continuação dela")
    ap.add_argument(
        "--sem-ferramenta", action="store_true", help="manda no chat comum, sem ligar Criar imagem/vídeo"
    )
    a = ap.parse_args()
    texto = Path(a.prompt).read_text(encoding="utf-8").strip()
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    antes = set(DOWNLOADS.iterdir())
    with sync_playwright() as p:
        b = conectar(p)
        cdp = b.new_browser_cdp_session()
        cdp.send(
            "Browser.setDownloadBehavior",
            {"behavior": "allow", "downloadPath": str(DOWNLOADS), "eventsEnabled": True},
        )
        pg = b.contexts[0].new_page()
        pg.goto(a.conversa or "https://gemini.google.com/app", wait_until="domcontentloaded", timeout=45000)
        pg.wait_for_timeout(20000 if a.conversa else 6000)
        base = contar(pg, a.tipo)
        if not a.sem_ferramenta:
            pg.get_by_role("button", name="Envio e ferramentas").click()
            pg.wait_for_timeout(1200)
            pg.locator(f"text={FERRAMENTA[a.tipo]} >> visible=true").first.click()
            pg.wait_for_timeout(1500)
        if a.anexo:
            pg.get_by_role("button", name="Envio e ferramentas").click()
            pg.wait_for_timeout(1200)
            with pg.expect_file_chooser() as fc:
                pg.locator("text=Enviar arquivos >> visible=true").first.click()
            fc.value.set_files(a.anexo)
            pg.wait_for_timeout(6000)
        caixa = pg.locator(
            "rich-textarea div[contenteditable='true'], div.ql-editor[contenteditable='true']"
        ).first
        caixa.click()
        caixa.fill(texto)
        pg.wait_for_timeout(800)
        pg.keyboard.press("Enter")
        t0 = time.time()
        while time.time() - t0 < a.espera and not pronta(pg, a.tipo, base):
            pg.wait_for_timeout(5000)
        ok = pronta(pg, a.tipo, base)
        pg.wait_for_timeout(4000)
        resp = pg.inner_text("model-response") if pg.locator("model-response").count() else ""
        print(a.tipo, "pronto:", ok, "após", int(time.time() - t0), "s | url:", pg.url)
        print("resposta:", " ".join(resp.split())[:300])
        if a.shot:
            pg.screenshot(path=a.shot)
        if not ok:
            return
        midia = pg.locator(SELETOR[a.tipo]).last
        midia.hover()
        pg.wait_for_timeout(1500)
        botao = pg.locator("button[aria-label*='aixar'], button[aria-label*='ownload']").last
        botao.click()
        novo, t1 = None, time.time()
        while time.time() - t1 < 180 and not novo:
            prontos = [f for f in set(DOWNLOADS.iterdir()) - antes if not f.name.endswith(".crdownload")]
            novo = prontos[0] if prontos else None
            if not novo:
                time.sleep(2)
        pg.close()
    print("baixado:", novo)
    if novo:
        shutil.copy(novo, a.destino)
        print("->", a.destino)


if __name__ == "__main__":
    main()
