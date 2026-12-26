"""Estado do projeto: vídeos na grade e a última mensagem do agente: estado.py [saida.png]"""

import sys

from comum import aba_flow, conectar
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = conectar(p)
    pg = aba_flow(b)
    vids = pg.evaluate(
        "() => [...document.querySelectorAll('video')]"
        ".map(v => [v.currentSrc || v.src || (v.querySelector('source')||{})"
        ".src || '', v.videoWidth, v.videoHeight, Math.round(v.duration||0)])"
    )
    for v in vids:
        print("vídeo:", str(v[0])[:90], v[1:])
    msgs = pg.evaluate(
        "() => [...document.querySelectorAll('[class*=message], [class*=response], [class*=turn]')]"
        ".map(e => (e.innerText||'').trim()).filter(t => t.length > 20)"
    )
    print("última mensagem:", (msgs[-1] if msgs else "")[:500].replace("\n", " "))
    if len(sys.argv) > 1:
        pg.screenshot(path=sys.argv[1], timeout=90000, animations="disabled")
        print("print ok")
