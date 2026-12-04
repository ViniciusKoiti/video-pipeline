"""Cache em Java: animações de quadradinhos em Lottie e o content.json do Short (pt e en).

Cada quadradinho azul é um grupo de 25 requisições (40 quadradinhos = 1000 requisições; ilustração, dito na
tela). Em cima, as requisições; no meio, a caixa do cache; embaixo, o banco. Os tempos de cada movimento saem
das palavras da voz gravada (`voice/palavras.json`, do `palavras.py` desta pasta). Desenho original só com
formas geométricas e texto (auxiliares da série Kafka); sem expressões.

Números de dentro do Lottie (conferidos à mão contra `data/episodes/short-cache-java-pt/medicao.json`): 0, 1 e
1000 consultas; p99 de 0, 59 e 987 ms; 39 = 40 − 1 quadradinhos esperando; 25 requisições por quadradinho; 50
conexões do banco simulado (`demo/Demo.java`).

Uso (na raiz do projeto): uv run --no-sync python renders/short-cache-java/gerar.py [pt|en] [voz]
Escreve a produção em data/episodes/short-cache-java-<idioma>/ (fora do Git) e a cópia versionável aqui
(`content.<idioma>.json`; Lottie em `lottie/<cena>.json` no pt e `lottie/<cena>.en.json` no en). Depois do
`vp short tempos`, `gerar.py <idioma> voz` ajusta o `content.voz.json` à duração de cada animação e da fala.
"""

import hashlib
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "renders/serie-kafka"))
import lottie_celular as cel  # noqa: E402
from lottie_celular import (  # noqa: E402
    BLUE,
    CARD,
    CORAL,
    EDGE,
    GOLD,
    GREEN,
    MUTED,
    WHITE,
    color_keys,
    path,
    rect,
    stroke,
)
from lottie_fluxo import fade, track  # noqa: E402

LANG = sys.argv[1] if len(sys.argv) > 1 else "pt"
VOZ = "voz" in sys.argv[2:]
EPISODE = f"short-cache-java-{LANG}"
PROD = ROOT / "data/episodes" / EPISODE

TEXTS = {
    "pt": {
        "title": "Página de produto com cache",
        "unit": "1 quadradinho = 25 requisições",
        "valid": "Cache · válido",
        "expired": "Cache · expirou",
        "db0": "Banco · 0 consultas",
        "db1": "Banco · 1 consulta",
        "db1000": "Banco · 1000 consultas",
        "conn": "banco simulado: 50 conexões",
        "p0": "p99: 0 ms",
        "p987": "p99: 987 ms",
        "p59": "p99: 59 ms",
        "wait39": "39 esperam",
        "who": "Quem recarrega na expiração?",
        "all": "todas recarregam",
        "one": "uma recarrega",
        "q1000": "1000 consultas",
        "q1": "1 consulta",
        "price": "espera: 59 ms (acerto: 0 ms)",
    },
    "en": {
        "title": "Product page with a cache",
        "unit": "1 square = 25 requests",
        "valid": "Cache · valid",
        "expired": "Cache · expired",
        "db0": "Database · 0 queries",
        "db1": "Database · 1 query",
        "db1000": "Database · 1000 queries",
        "conn": "simulated database: 50 connections",
        "p0": "p99: 0 ms",
        "p987": "p99: 987 ms",
        "p59": "p99: 59 ms",
        "wait39": "39 wait",
        "who": "Who reloads at expiry?",
        "all": "everyone reloads",
        "one": "one reloads",
        "q1000": "1000 queries",
        "q1": "1 query",
        "price": "wait: 59 ms (hit: 0 ms)",
    },
}
# Palavra (prefixo normalizado, ou alternativas como o Whisper escreve) que marca cada movimento na fala.
ANCHORS = {
    "pt": {
        "situacao": {"exp": "expir", "rec": "recebe", "con": "consulta"},
        "acerto": {"pag": "pagina", "mem": "memoria", "nen": "nenhum"},
        "expira": {"exp": "expira", "err": "erra", "rec": "recarreg", "p99": ("987", "novecent")},
        "unica": {"pri": "primeir", "out": "outra", "uma": ("uma", "1"), "p99": ("59", "cinquent")},
        "decisao": {"tod": "toda", "out": "outra", "pre": "preco"},
    },
    "en": {
        "situacao": {"exp": "expir", "rec": "got", "con": "quer"},
        "acerto": {"pag": "page", "mem": "memory", "nen": ("no", "none")},
        "expira": {"exp": "expir", "err": "miss", "rec": "reload", "p99": ("987", "nine")},
        "unica": {
            "pri": "first",
            "out": "other",
            "uma": "quer",
            "p99": ("59", "fifty"),
        },  # "one" já aparece em "first one"
        "decisao": {"tod": "every", "out": "other", "pre": "price"},
    },
}
T = TEXTS[LANG]
A = ANCHORS[LANG]

FONT = 1.25
SQ, STEP, COLS, N = 36, 46, 8, 40  # quadradinho, passo, colunas, quantidade
GX0 = 500 - (COLS - 1) * STEP / 2
GY0 = 200
CACHE_Y, CACHE_W, CACHE_H = 545, 600, 120
DB_Y, DB_W, DB_H = 820, 600, 120
P99_X, P99_Y = 790, 683


def ready(seconds):
    return max(0.5, seconds - 1.1)


def norm(word):
    plain = unicodedata.normalize("NFKD", word).encode("ascii", "ignore").decode()
    return "".join(ch for ch in plain.lower() if ch.isalnum())


class Clock:
    def __init__(self, words):
        self.words = words

    def at(self, prefix, nth=1):
        options = (prefix,) if isinstance(prefix, str) else tuple(prefix)
        count = 0
        for word, start, _end in self.words:
            if norm(word).startswith(options):
                count += 1
                if count == nth:
                    return start
        raise KeyError(f"palavra {prefix!r} não ouvida: {[w for w, _, _ in self.words]}")

    def end(self):
        return self.words[-1][2]


def grid(i):
    return [GX0 + (i % COLS) * STEP, GY0 + (i // COLS) * STEP]


def appear(layer, at, length=0.3):
    if at > 0:
        layer["ks"]["o"] = fade([(at, 0), (at + length, 100)])
    return layer


def label(s, value, x, y, size, color, at=0.0, end=None, justify=2):
    layer = s.text(value, x, y, round(size * FONT), color, 0, end or s.seconds, justify=justify)
    if end is not None and at > 0:
        layer["ks"]["o"] = fade([(at, 0), (at + 0.3, 100), (end - 0.2, 100), (end, 0)])
    elif end is not None:
        layer["ks"]["o"] = fade([(0, 100), (end - 0.2, 100), (end, 0)])
    else:
        appear(layer, at)
    return layer


def square(s, moves, colors, start=0.0, end=None, opacity=None, size=SQ):
    layer = s.shape("req", rect(size, size, 8, color_keys(colors)), start, end or s.seconds, *moves[0][1])
    if len(moves) > 1:
        layer["ks"]["p"] = track(moves)
    if opacity is not None:
        layer["ks"]["o"] = fade(opacity)
    return layer


def arrows(s):
    top = GY0 + 4 * STEP + SQ / 2 + 14
    for y1, y2 in ((top, CACHE_Y - CACHE_H / 2 - 8), (CACHE_Y + CACHE_H / 2 + 8, DB_Y - DB_H / 2 - 8)):
        s.shape("seta", [path([[0, y1], [0, y2]]), stroke(EDGE, 5)], 0, s.seconds, 500, 0)
        s.shape(
            "ponta", [path([[-14, y2 - 16], [0, y2], [14, y2 - 16]]), stroke(EDGE, 5)], 0, s.seconds, 500, 0
        )


def cache_box(s, steps):
    """steps: [(segundo, 'valid'|'expired')]; a borda e o rótulo trocam juntos."""
    colors = [(t, GREEN if state == "valid" else CORAL) for t, state in steps]
    s.shape("cache", rect(CACHE_W, CACHE_H, 26, CARD, color_keys(colors), 7), 0, s.seconds, 500, CACHE_Y)
    for n, (t, state) in enumerate(steps):
        end = steps[n + 1][0] if n + 1 < len(steps) else None
        color = GREEN if state == "valid" else CORAL
        label(s, T[state], 500, CACHE_Y, 44, color, t, end)


def db_box(s, steps, border_flash=()):
    """steps: [(segundo, chave do texto, cor)]."""
    border = color_keys([(0, EDGE)] + [step for t in border_flash for step in ((t, WHITE), (t + 0.3, EDGE))])
    s.shape("banco", rect(DB_W, DB_H, 26, CARD, border, 7), 0, s.seconds, 500, DB_Y)
    for n, (t, key, color) in enumerate(steps):
        end = steps[n + 1][0] if n + 1 < len(steps) else None
        label(s, T[key], 500, DB_Y, 42, color, t, end)


def frame_base(s, cache_steps, db_steps, flashes=(), title=True):
    if title:
        label(s, T["title"], 500, 55, 42, WHITE)
        label(s, T["unit"], 500, 125, 30, MUTED)
    arrows(s)
    cache_box(s, cache_steps)
    db_box(s, db_steps, flashes)


def to_db(i, t, hold=0.0):
    """Do lugar na grade, atravessa o cache e chega ao banco; some na chegada."""
    x, y = grid(i)
    spread = (i % COLS - (COLS - 1) / 2) * 30
    moves = [
        (0, [x, y]),
        (t, [x, y]),
        (t + 0.3, [500 + spread / 2, CACHE_Y]),
        (t + 0.3 + hold, [500 + spread / 2, CACHE_Y]),
        (t + 0.65 + hold, [500 + spread, DB_Y]),
    ]
    opacity = [(0, 100), (t + 0.5 + hold, 100), (t + 0.7 + hold, 0)]
    return moves, opacity, t + 0.7 + hold


# --- cenas -------------------------------------------------------------------------------------------------


def situacao(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "situacao")
    a = A["situacao"]
    t_exp, t_rec, t_con = (c.at(a[k]) for k in ("exp", "rec", "con"))
    frame_base(
        s, [(0, "valid"), (t_exp, "expired")], [(0, "db0", WHITE), (t_con, "db1000", CORAL)], flashes=[t_con]
    )
    gap = max(0.01, (t_con - t_rec - 0.6) / N)
    for i in range(N):
        moves, opacity, _ = to_db(i, t_rec + i * gap)
        square(s, moves, [(0, BLUE), (t_exp + 0.1, CORAL)], opacity=opacity)
    return s


def acerto(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "acerto")
    a = A["acerto"]
    t_pag, t_mem, t_nen = (c.at(a[k]) for k in ("pag", "mem", "nen"))
    frame_base(s, [(0, "valid")], [(0, "db0", WHITE), (t_nen, "db0", GREEN)], title=False)
    label(s, T["title"], 500, 55, 42, WHITE)
    gap = max(0.01, (t_mem - t_pag) / N)
    for i in range(N):
        x, y = grid(i)
        t = t_pag + i * gap
        dest = [500 + (i % COLS - 3.5) * 40, CACHE_Y - 20]
        moves = [(0, [x, y]), (t, [x, y]), (t + 0.3, dest), (t + 0.65, [x, y])]
        square(s, moves, [(0, BLUE), (t + 0.3, GREEN)])
    label(s, T["p0"], P99_X, P99_Y, 44, GREEN, t_nen)
    return s


def expira(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "expira")
    a = A["expira"]
    t_exp, t_err, t_rec, t_p99 = (c.at(a[k]) for k in ("exp", "err", "rec", "p99"))
    waves, per = 10, N // 10  # o banco atende em levas (50 conexões); 4 quadradinhos por leva, ilustração
    span = max(1.0, t_p99 - t_rec - 0.2)
    last = t_rec + (waves - 1) * span / waves + 0.7
    frame_base(
        s,
        [(0, "valid"), (t_exp, "expired")],
        [(0, "db0", WHITE), (last, "db1000", CORAL)],
        flashes=[t_rec + w * span / waves + 0.65 for w in range(waves)],
    )
    label(s, T["conn"], 500, DB_Y + 95, 30, MUTED)
    for i in range(N):
        x, y = grid(i)
        t_hit = t_err + (i % COLS) * 0.03
        wave = i // per
        t_go = t_rec + wave * span / waves
        spread = (i % per - (per - 1) / 2) * 60
        moves = [
            (0, [x, y]),
            (t_hit, [x, y]),
            (t_hit + 0.3, [500 + spread, CACHE_Y - 75]),
            (t_go, [500 + spread, CACHE_Y - 75]),
            (t_go + 0.3, [500 + spread, CACHE_Y]),
            (t_go + 0.65, [500 + spread, DB_Y]),
        ]
        opacity = [(0, 100), (t_go + 0.5, 100), (t_go + 0.7, 0)]
        square(s, moves, [(0, BLUE), (t_hit + 0.3, CORAL)], opacity=opacity)
    label(s, T["p987"], P99_X, P99_Y, 46, CORAL, t_p99)
    return s


def unica(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "unica")
    a = A["unica"]
    t_pri, t_out, t_uma, t_p99 = (c.at(a[k]) for k in ("pri", "out", "uma", "p99"))
    t_back = t_uma + 0.7
    frame_base(
        s, [(0, "expired"), (t_back, "valid")], [(0, "db0", WHITE), (t_uma, "db1", GOLD)], flashes=[t_uma]
    )
    x0, y0 = grid(0)
    moves = [
        (0, [x0, y0]),
        (t_pri, [x0, y0]),
        (t_pri + 0.3, [500, CACHE_Y]),
        (t_pri + 0.65, [500, DB_Y - DB_H / 2 - 28]),
        (t_uma, [500, DB_Y - DB_H / 2 - 28]),
        (t_uma + 0.35, [500, CACHE_Y]),
        (t_back, [x0, y0]),
    ]
    square(s, moves, [(0, BLUE), (t_pri, GOLD), (t_back, GREEN)])
    for i in range(1, N):
        x, y = grid(i)
        square(s, [(0, [x, y])], [(0, BLUE), (t_out + i * 0.01, GOLD), (t_back, GREEN)])
    label(s, T["wait39"], 830, GY0 + 2 * STEP, 34, GOLD, t_out, t_back + 0.4)
    label(s, T["p59"], P99_X, P99_Y, 46, GOLD, t_p99)
    return s


def mini_grid(s, x_center, colors_for, at, y0=250, size=26, step=33, cols=5):
    x0 = x_center - (cols - 1) * step / 2
    for i in range(N):
        x, y = x0 + (i % cols) * step, y0 + (i // cols) * step
        layer = square(s, [(0, [x, y])], [(0, colors_for(i))], start=0, size=size)
        appear(layer, at + (i // cols) * 0.04, 0.15)


def decisao(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "decisao")
    a = A["decisao"]
    t_tod, t_out, t_pre = (c.at(a[k]) for k in ("tod", "out", "pre"))
    label(s, T["who"], 500, 60, 44, WHITE)
    label(s, T["unit"], 500, 125, 30, MUTED)
    s.shape("divisa", [path([[0, 200], [0, 720]]), stroke(EDGE, 4)], 0, seconds, 500, 0)
    left, right = 260, 740
    label(s, T["all"], left, 200, 38, CORAL, t_tod)
    mini_grid(s, left, lambda i: CORAL, t_tod, y0=270)
    label(s, T["q1000"], left, 580, 40, WHITE, t_tod + 0.3)
    label(s, T["p987"], left, 650, 40, CORAL, t_tod + 0.5)
    label(s, T["one"], right, 200, 38, GREEN, t_out)
    mini_grid(s, right, lambda i: GREEN if i == 0 else GOLD, t_out, y0=270)
    label(s, T["q1"], right, 580, 40, WHITE, t_out + 0.3)
    label(s, T["p59"], right, 650, 40, GOLD, t_out + 0.5)
    s.shape("preco", rect(820, 110, 24, CARD, GOLD, 6), t_pre, seconds, 500, 830)["ks"]["o"] = fade(
        [(t_pre, 0), (t_pre + 0.3, 100)]
    )
    label(s, T["price"], 500, 830, 40, GOLD, t_pre)
    return s


SCENES = [
    ("situacao", situacao),
    ("acerto", acerto),
    ("expira", expira),
    ("unica", unica),
    ("decisao", decisao),
]


def main():
    words = json.loads((PROD / "voice/palavras.json").read_text(encoding="utf-8"))
    registry = json.loads((PROD / "narracao.voz.json").read_text(encoding="utf-8"))
    seconds = {line["scene"]: line["seconds"] for line in registry["lines"]}
    if VOZ:
        return fit_voice_times(seconds)
    current = json.loads((BASE / f"content.{LANG}.json").read_text(encoding="utf-8"))
    source = json.loads((BASE / "content.pt.json").read_text(encoding="utf-8")) if LANG != "pt" else None
    kept = {scene["id"]: scene["durationSec"] for scene in source["scenes"]} if source else {}
    fecho = next(scene for scene in current["scenes"] if scene["id"] == "fecho")
    fecho["durationSec"] = kept.get("fecho", round(seconds["fecho"] + 0.6, 1))

    (PROD / "public/lottie").mkdir(parents=True, exist_ok=True)
    (BASE / "lottie").mkdir(exist_ok=True)
    licencas_path = BASE / "licencas.json"
    licencas = json.loads(licencas_path.read_text(encoding="utf-8")) if licencas_path.exists() else {}
    suffix = "" if LANG == "pt" else f".{LANG}"
    scenes = []
    for scene_id, build in SCENES:
        duration = round(seconds[scene_id] + 0.3, 1)
        data = build(Clock(words[scene_id]["palavras"]), duration).finish()
        (PROD / "public/lottie" / f"{scene_id}.json").write_text(data, encoding="utf-8")
        (BASE / "lottie" / f"{scene_id}{suffix}.json").write_text(data, encoding="utf-8")
        licencas[f"{scene_id}{suffix}"] = {
            "license": "Original",
            "author": "projeto (gerado por renders/short-cache-java/gerar.py)",
            "sha256": hashlib.sha256(data.encode()).hexdigest(),
            "usage_notes": "Formas geométricas e texto; sem pessoas, marcas ou imagem externa.",
        }
        scenes.append(
            {
                "id": scene_id,
                "type": "animation",
                "durationSec": kept.get(scene_id, duration),
                "assetId": scene_id,
                "colors": "original",
            }
        )
    scenes.append(fecho)
    content = {key: value for key, value in current.items() if key not in ("assets", "scenes")}
    content["assets"] = {name: {"kind": "lottie", "path": f"lottie/{name}.json"} for name, _ in SCENES}
    content["scenes"] = scenes

    def dump(obj):
        return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    (PROD / "content.json").write_text(dump(content), encoding="utf-8")
    (BASE / f"content.{LANG}.json").write_text(dump(content), encoding="utf-8")
    licencas_path.write_text(dump(licencas), encoding="utf-8")
    print(f"{EPISODE}: {len(scenes)} cenas, {sum(sc['durationSec'] for sc in scenes):.1f} s")


def fit_voice_times(seconds):
    path_voz = PROD / "content.voz.json"
    content = json.loads(path_voz.read_text(encoding="utf-8"))
    for scene in content["scenes"]:
        margin = 0.6 if scene["id"] == "fecho" else 0.3
        scene["durationSec"] = round(seconds[scene["id"]] + margin, 1)
    path_voz.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{EPISODE}: content.voz.json com {sum(sc['durationSec'] for sc in content['scenes']):.1f} s")


if __name__ == "__main__":
    main()
