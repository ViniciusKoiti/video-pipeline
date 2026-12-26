"""Aba do muse.ai no Chromium do perfil do dono (CDP 9223). Use pelo .venv/bin/python do projeto."""

CDP = "http://localhost:9223"


def aba(p):
    b = p.chromium.connect_over_cdp(CDP)
    pg = [x for x in b.contexts[0].pages if "muse.ai" in x.url][0]
    return b, pg
