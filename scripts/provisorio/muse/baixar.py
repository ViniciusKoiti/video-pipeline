"""Baixa uma mídia da aba pelo src (blob ou https): baixar.py <src> <destino>"""

import base64
import sys
from pathlib import Path

from comum import aba
from playwright.sync_api import sync_playwright

src, dest = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b, pg = aba(p)
    data = pg.evaluate(
        """async (u) => { const r = await fetch(u); const b = new Uint8Array(await r.arrayBuffer());
        let s = '';
        for (let i = 0; i < b.length; i += 0x8000)
            s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000));
        return btoa(s); }""",
        src,
    )
    Path(dest).write_bytes(base64.b64decode(data))
    print(src, "->", dest)
