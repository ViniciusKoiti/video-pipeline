"""Manda uma mensagem ao agente do Flow e mostra a resposta e os botões: agente.py <mensagem.txt> <saida.png>
[espera_s]"""

import sys
from pathlib import Path

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

texto, shot = Path(sys.argv[1]).read_text(encoding="utf-8").strip(), sys.argv[2]
espera = int(sys.argv[3]) if len(sys.argv) > 3 else 45
with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b)
    caixa = pg.locator(
        "[contenteditable=true][aria-label*='criar'], div[contenteditable=true] >> visible=true"
    ).last
    caixa.click()
    caixa.fill(texto)
    pg.wait_for_timeout(800)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(espera * 1000)
    pg.screenshot(path=shot)
    botoes = pg.evaluate("""() => [...document.querySelectorAll('button')].map(e => {
        const r = e.getBoundingClientRect();
        return [Math.round(r.x), Math.round(r.y), (e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,50)]
    }).filter(x => x[0] > 1540 && x[2])""")
    print("botões do painel:", botoes)
