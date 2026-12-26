# ruff: noqa: E501  (trechos de JavaScript em strings)
"""Monta cena.js e tempo.json do Short da chuva de conchas. Na raiz do auto-play:

  .venv/bin/python data/episodes/3d/ilha-chuva-de-conchas-pt/short-v1/montar.py provisorio   (tempos estimados, sem voz)
  .venv/bin/python data/episodes/3d/ilha-chuva-de-conchas-pt/short-v1/montar.py final        (tempos-final.json do vp short ritmo)

A ilha, o elenco e as peças vêm de renders/serie-ilha/comum (base.js, pecas.js) e a legenda vertical de
renders/serie-ilha/shorts/vertical.js; a cena deste Short é bloco.js.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
ILHA = RAIZ / "renders/serie-ilha"
RITMO = 3.1  # palavras por segundo dos tempos provisórios
PAUSA = 0.3
RODAPE = "modelo simplificado · ilha imaginária"
# marca: (fala, palavra sem acento nem pontuação, ocorrência)
MARCAS = {
    "mil": (1, "mil", 1), "todo": (1, "todo", 1), "rico": (1, "rico", 1), "ate": (1, "ate", 1),
    "encheu": (2, "encheu", 1), "correu": (2, "correu", 1), "sapato": (2, "sapato", 1), "dez2": (2, "dez", 1),
    "tambem": (3, "tambem", 1), "cheio": (3, "cheio", 1), "porque": (3, "por", 1), "dez3": (3, "dez", 1),
    "jogadas": (3, "jogadas", 1), "areia": (3, "areia", 1),
    "pulou": (4, "pulou", 1), "quinhentas": (4, "quinhentas", 1), "aLenha": (4, "a", 1), "oitocentas": (4, "oitocentas", 1),
    "ePeixe": (4, "e", 1), "peixe4": (4, "peixe", 1), "mil4": (4, "mil", 1),
    "tinha": (5, "tinha", 1), "eOs": (5, "e", 1), "dezp": (5, "dez", 1), "ontem": (5, "ontem", 1),
    "imprimir": (5, "imprimir", 1), "nao": (5, "nao", 1), "comida": (5, "comida", 1),
    "governo": (6, "governo", 1), "dobrasse": (6, "dobrasse", 1), "voce": (6, "voce", 1), "rico6": (6, "rico", 1),
    "ou": (6, "ou", 1), "caro": (6, "caro", 1),
}


def limpa(p: str) -> str:
    s = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def provisorio(falas: list[dict]) -> dict:
    t, cenas = 0.25, []
    for n, fala in enumerate(falas, start=1):
        palavras, itens = fala["text"].split(), []
        for w in palavras:
            d = (0.75 + 0.07 * len(limpa(w))) / RITMO * 0.92
            itens.append({"text": w, "start_ms": round(t * 1000), "end_ms": round((t + d) * 1000)})
            t += d + (0.22 if w[-1] in ".?" else 0.1 if w[-1] == "," else 0)
        cenas.append({"n": n, "inicio": itens[0]["start_ms"], "fim": itens[-1]["end_ms"], "palavras": itens})
        t = itens[-1]["end_ms"] / 1000 + PAUSA
    return {"total_ms": cenas[-1]["fim"] + 300, "cenas": cenas}


def tempo(modo: str) -> dict:
    falas = json.loads((AQUI.parent / "narracao.json").read_text(encoding="utf-8"))["lines"]
    if modo == "final":
        bruto = json.loads((AQUI / "tempos-final.json").read_text(encoding="utf-8"))
    else:
        bruto = provisorio(falas)
        (AQUI / "tempos-provisorio.json").write_text(json.dumps(bruto, ensure_ascii=False), encoding="utf-8")
    dur = bruto["total_ms"] / 1000
    saida = {"fps": 30, "dur": dur, "durLongo": dur + 1, "falas": {}, "ini": {}, "marcas": {}, "boca": []}
    for c, fala in zip(bruto["cenas"], falas, strict=True):
        ident = f"f{c['n']}"
        palavras = [{"p": w["text"], "ini": w["start_ms"] / 1000, "fim": w["end_ms"] / 1000} for w in c["palavras"]]
        saida["falas"][ident] = {"ini": palavras[0]["ini"], "fim": palavras[-1]["fim"], "texto": fala["text"], "palavras": palavras}
        saida["ini"][ident] = palavras[0]["ini"]
    for nome, (n, alvo, vez) in MARCAS.items():
        achadas = [w["ini"] for w in saida["falas"][f"f{n}"]["palavras"] if limpa(w["p"]) == alvo]
        if len(achadas) < vez:
            raise SystemExit(f"marca {nome}: não achei {alvo!r} na fala {n}")
        saida["marcas"][nome] = achadas[vez - 1]
    total = sum(len(f["palavras"]) for f in saida["falas"].values())
    falado = saida["falas"]["f6"]["fim"] - saida["falas"]["f1"]["ini"]
    print(f"{modo}: {total} palavras, {dur:.1f} s, {total / falado:.2f} palavras/s")
    return saida


def trocar(s: str, velho: str, novo: str) -> str:
    if s.count(velho) != 1:
        raise SystemExit(f"esperava 1 ocorrência, achei {s.count(velho)}: {velho!r}")
    return s.replace(velho, novo)


def cena() -> str:
    s = "\n".join((ILHA / "comum" / n).read_text() for n in ("base.js", "pecas.js")) + "\n" + (AQUI / "bloco.js").read_text()
    s = trocar(s, "const L = 1280, A = 720, PX = 1.5;", "const L = 720, A = 1280, PX = 1.5;")
    for nome in ("legenda", "textoGrande", "badge", "balao", "pilulas", "etiqueta"):
        s = trocar(s, f"function {nome}(", f"function {nome}Larg{'a' if nome in ('legenda', 'etiqueta') else 'as' if nome == 'pilulas' else 'o'}(")
    vertical = (ILHA / "shorts/vertical.js").read_text().replace("história de ficção · ilha imaginária", RODAPE)
    extra = """function pilulas(lista) { for (let i = 0; i < lista.length; i += 2) { const q = 0.92; ctx.save(); ctx.translate(SX - (L / 2) * q, 236 + (i / 2) * 92 - 46 * q); ctx.scale(q, q); pilulasLargas(lista.slice(i, i + 2)); ctx.restore(); } }
function etiqueta([x, y], txt, k = 1, cor = "#fffdf6", letra = "#2b1c12", px = 28) { const w = largura(txt, `900 ${px}px sans-serif`) + px * 1.3, q = Math.min(1, 575 / w), m = (w * q) / 2; etiquetaLarga([dentro(x, 40 + m, 627 - m), dentro(y, 310, 760)], txt, k, cor, letra, px * q); }
const PULAR = [];
"""
    fim = trocar((ILHA / "comum/fim.js").read_text(), "const t = f / FPS;", "const t = f / FPS; TQ = t;")
    return s + "\n" + vertical + extra + fim


modo = sys.argv[1] if len(sys.argv) > 1 else "provisorio"
(AQUI / "tempo.json").write_text(json.dumps(tempo(modo), ensure_ascii=False), encoding="utf-8")
(AQUI / "cena.js").write_text(cena(), encoding="utf-8")
for link, alvo in (("vendor", RAIZ / "renders/teste-3d/three/node_modules"), ("pacotes", RAIZ / "data/cache/arte-3d")):
    if not (AQUI / link).exists():
        (AQUI / link).symlink_to(alvo)
print(AQUI / "cena.js")
