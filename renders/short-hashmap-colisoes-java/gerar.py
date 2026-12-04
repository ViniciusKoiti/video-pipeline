"""HashMap e colisões em Java: animações de quadradinhos em Lottie e o content.json do Short (pt e en).

Cada chave é um quadradinho; os baldes do HashMap são colunas abertas embaixo. Os tempos de cada movimento
saem das palavras da voz gravada (`voice/palavras.json`, do `palavras.py` desta pasta), então a animação
acompanha a fala. Desenho original só com formas geométricas e texto (auxiliares da série Kafka); sem
expressões.

Os baldes e as quantidades de quadradinhos nas cenas `situacao`, `balde`, `pilha` e `decisao` são ilustração
(o JDK não expõe os baldes). Na cena `medido`, cada quadradinho vale a mediana da busca boa (287,3 ns): 1, 4 e
332 quadradinhos são as razões medidas (1; 4,2; 332,2) arredondadas como na fala (`medicao.json`). O "42" é o
`hashCode` constante de `demo/Demo.java`.

Uso (na raiz do projeto): uv run --no-sync python renders/short-hashmap-colisoes-java/gerar.py [pt|en] [voz]
Escreve a produção em data/episodes/short-hashmap-colisoes-java-<idioma>/ (fora do Git) e a cópia versionável
aqui (`content.<idioma>.json`; Lottie em `lottie/<cena>.json` no pt e `lottie/<cena>.en.json` no en). Só os
textos da tela e as palavras que marcam o tempo mudam entre os idiomas; desenho, cores e quantidades são os
mesmos. No en, o `content.json` guarda as durações do pt (o `vp traducao` confere os números do JSON contra o
original) e os Lottie seguem a voz em inglês; depois do `vp short tempos`, `gerar.py en voz` ajusta o
`content.voz.json` à duração de cada animação e da fala, sem sobra.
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
    BODY,
    CARD,
    CORAL,
    EDGE,
    GOLD,
    GREEN,
    MUTED,
    VIOLET,
    WHITE,
    color_keys,
    fixed,
    path,
    rect,
    stroke,
)
from lottie_fluxo import fade, track  # noqa: E402

LANG = sys.argv[1] if len(sys.argv) > 1 else "pt"
VOZ = "voz" in sys.argv[2:]  # depois do `vp short tempos`: encolhe as sobras do content.voz.json
EPISODE = f"short-hashmap-colisoes-java-{LANG}"
PROD = ROOT / "data/episodes" / EPISODE

TEXTS = {
    "pt": {
        "title": "Cache de sessões em memória",
        "sub": "HashMap com 20 mil chaves",
        "slow": "332× mais lenta",
        "one_check": "1 conferência por busca",
        "keys20": "20 mil chaves",
        "same_bucket": "no mesmo balde",
        "cmp10k": "~10 mil comparações",
        "per_lookup": "por busca",
        "time_title": "Tempo por busca (mediana)",
        "good": "bom: 287 ns",
        "part": "parte da chave: 4×",
        "const": "constante: 95 mil ns",
        "unit": "1 quadradinho = 287 ns",
        "comparable": "Chave Comparable",
        "slow2": "2× mais lento",
        "contract": "Contrato do hashCode",
        "same_value": "valor igual para chaves diferentes",
        "allowed": "é permitido",
        "whole": "Use o estado todo da chave",
        "user": "usuário",
        "device": "dispositivo",
    },
    "en": {
        "title": "In-memory session cache",
        "sub": "HashMap with 20,000 keys",
        "slow": "332× slower",
        "one_check": "1 check per lookup",
        "keys20": "20,000 keys",
        "same_bucket": "in the same bucket",
        "cmp10k": "~10,000 comparisons",
        "per_lookup": "per lookup",
        "time_title": "Time per lookup (median)",
        "good": "good: 287 ns",
        "part": "part of the key: 4×",
        "const": "constant: 95,000 ns",
        "unit": "1 square = 287 ns",
        "comparable": "Comparable key",
        "slow2": "2× slower",
        "contract": "The hashCode contract",
        "same_value": "same value for different keys",
        "allowed": "is allowed",
        "whole": "Use the key's whole state",
        "user": "user",
        "device": "device",
    },
}
# Palavra (ou alternativas, como o Whisper as escreve) que marca cada movimento na fala de cada cena.
ANCHORS = {
    "pt": {
        "situacao": {"332": "332", "move": "hash", "busca": "busca"},
        "balde": {"balde": "balde", "espalha": "espalh", "busca": "busca", "uma": "uma"},
        "pilha": {"todas": "todas", "20": ("20", "vinte"), "so": "so", "busca": "busca", "cerca": "cerca"},
        "medido": {"287": "287", "95": "95", "parte": "parte", "quatro": ("quatro", "4")},
        "decisao": {
            "des": ("desimp", "desemp"),
            "duas": ("duas", "2"),
            "mas": "mas",
            "cumpre": "cumpre",
            "entao": "entao",
            "use": ("use", "usa"),
            "estado": "estado",
        },
    },
    "en": {
        "situacao": {"332": ("332", "three"), "move": "hash", "busca": "lookup"},
        "balde": {"balde": "bucket", "espalha": "spread", "busca": "lookup", "uma": "just"},
        "pilha": {
            "todas": "every",
            "20": ("20", "twenty"),
            "so": "bucket",
            "busca": "lookup",
            "cerca": "about",
        },
        "medido": {"287": ("287", "two"), "95": ("95", "ninety"), "parte": "part", "quatro": ("4", "four")},
        "decisao": {
            "des": ("break", "ties"),
            "duas": ("2", "two", "twice"),
            "mas": "but",
            "cumpre": "meet",
            "entao": "so",
            "use": "use",
            "estado": ("whole", "state"),
        },
    },
}
T = TEXTS[LANG]
A = ANCHORS[LANG]

NB, BW, BGAP = 8, 100, 14  # baldes: quantidade, largura, espaço
X0 = (cel.W - (NB * BW + (NB - 1) * BGAP)) / 2
B_BOTTOM, B_HEIGHT = 930, 120
K, STEP = 60, 68  # quadradinho da chave e passo da pilha
BOX_Y = 170  # caixa do hashCode
SPAWN_Y = 40
FONT = 1.25  # letras maiores que as do Kafka: a tela do celular pede
BOX_W = 520
PILE = 2  # balde que recebe todas as chaves no hashCode constante


def ready(seconds):
    """Marcador `ready` com 1,1 s de leitura antes do fim (o kit pede ~1 s depois dele)."""
    return max(0.5, seconds - 1.1)


def cx(i):
    return X0 + BW / 2 + i * (BW + BGAP)


def slot_y(j):
    return B_BOTTOM - 8 - K / 2 - j * STEP


def norm(word):
    plain = unicodedata.normalize("NFKD", word).encode("ascii", "ignore").decode()
    return "".join(ch for ch in plain.lower() if ch.isalnum())


class Clock:
    """Início de cada palavra ouvida na fala da cena (segundos desde o começo da cena)."""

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


# --- peças -------------------------------------------------------------------------------------------------


def appear(layer, at, length=0.3):
    if at > 0:
        layer["ks"]["o"] = fade([(at, 0), (at + length, 100)])
    return layer


def txt(s, value, x, y, size, color, start, end, justify=2):
    return s.text(value, x, y, round(size * FONT), color, start, end, justify=justify)


def label(s, value, x, y, size, color, at, end=None, justify=2):
    layer = txt(s, value, x, y, size, color, 0, end or s.seconds, justify=justify)
    return appear(layer, at)


def buckets(s, start=0.0, dim_from=None, keep=None, opacity=None):
    """Colunas abertas em cima; com dim_from, todas menos `keep` esmaecem."""
    for i in range(NB):
        x, top = cx(i), B_BOTTOM - B_HEIGHT
        shape = [
            path([[-BW / 2, top - B_BOTTOM], [-BW / 2, 0], [BW / 2, 0], [BW / 2, top - B_BOTTOM]]),
            stroke(EDGE, 6),
        ]
        layer = s.shape(f"balde-{i}", shape, start, s.seconds, x, B_BOTTOM)
        if opacity is not None:
            layer["ks"]["o"] = fade(opacity)
        elif dim_from is not None and i != keep:
            layer["ks"]["o"] = fade([(dim_from, 100), (dim_from + 0.4, 35)])


def key(s, moves, colors, start=0.0, end=None, opacity=None, size=K):
    layer = s.shape("chave", rect(size, size, 12, color_keys(colors)), start, end or s.seconds, *moves[0][1])
    if len(moves) > 1:
        layer["ks"]["p"] = track(moves)
    if opacity is not None:
        layer["ks"]["o"] = fade(opacity)
    return layer


def ring(s, moves, start, end, opacity=None):
    layer = s.shape("busca", rect(K + 22, K + 22, 18, None, GOLD, 7), start, end, *moves[0][1])
    if len(moves) > 1:
        layer["ks"]["p"] = track(moves)
    layer["ks"]["o"] = fade(opacity or [(start, 0), (start + 0.2, 100)])
    return layer


def check(s, x, y, at, end=None):
    layer = s.shape(
        "check", [path([[-16, 1], [-5, 12], [17, -12]]), stroke(BODY, 9)], at, end or s.seconds, x, y
    )
    return appear(layer, at, 0.15)


def box(s, text, start=0.0, end=None, flashes=()):
    border = color_keys([(0, GOLD)] + [step for t in flashes for step in ((t, WHITE), (t + 0.25, GOLD))])
    s.shape("hash-caixa", rect(BOX_W, 110, 24, CARD, border, 6), start, end or s.seconds, 500, BOX_Y)
    txt(s, text, 500, BOX_Y, 46, GOLD, start, end or s.seconds, justify=2)


def through_box(s, t, target, colors, end=None):
    """Chave nasce em cima, entra na caixa do hashCode e cai no lugar `target` (x, y)."""
    moves = [(t, [500, SPAWN_Y]), (t + 0.25, [500, BOX_Y]), (t + 0.3, [500, BOX_Y]), (t + 0.75, target)]
    return key(s, moves, colors, start=t, end=end, opacity=[(t, 0), (t + 0.1, 100)])


# --- cenas -------------------------------------------------------------------------------------------------


def situacao(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "situacao")
    a = A["situacao"]
    t332 = c.at(a["332"])
    label(s, T["title"], 500, 60, 44, WHITE, 0)
    sub = label(s, T["sub"], 500, 150, 38, MUTED, 0, end=t332 + 0.2)
    sub["ks"]["o"] = fade([(0, 100), (t332 - 0.2, 100), (t332, 0)])
    label(s, T["slow"], 500, 150, 70, CORAL, t332)
    buckets(s)
    spread = [0, 0, 1, 2, 3, 3, 4, 5, 6, 7]  # balde de cada chave, espalhadas
    start_move, t_busca = c.at(a["move"]), c.at(a["busca"])
    scan = (c.end() - 0.2 - (t_busca + 0.3)) / (len(spread) - 1)
    height = {}
    for idx, bucket in enumerate(spread):
        j = height.get(bucket, 0)
        height[bucket] = j + 1
        here = [cx(bucket), slot_y(j)]
        pile = [cx(PILE), slot_y(idx)]
        t = start_move + idx * 0.07
        visit = t_busca + 0.3 + idx * scan
        colors = [(0, BLUE)]
        if bucket == 6:  # a busca boa acha esta de primeira
            colors += [(1.25, GREEN), (1.9, BLUE)]
        colors += [(t + 0.5, CORAL), (visit, GOLD), (visit + 0.3, CORAL)]
        key(s, [(0, here), (t, here), (t + 0.5, pile)], colors)
    ring(
        s,
        [(0.6, [cx(6), 560]), (1.2, [cx(6), slot_y(0)])],
        0.6,
        1.9,
        [(0.6, 0), (0.8, 100), (1.7, 100), (1.9, 0)],
    )
    moves = [(t_busca + 0.3 + j * scan, [cx(PILE), slot_y(j)]) for j in range(len(spread))]
    ring(s, [(t_busca, moves[0][1])] + moves, t_busca, seconds)
    return s


def balde(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "balde")
    buckets(s)
    a = A["balde"]
    t_balde, t_espalha, t_busca, t_uma = (c.at(a[k]) for k in ("balde", "espalha", "busca", "uma"))
    first = t_balde - 0.75
    through_box(s, first, [cx(5), slot_y(0)], [(0, BLUE)])
    order = [1, 6, 3, 0, 4, 7, 2]
    for n, bucket in enumerate(order):
        t = t_espalha - 0.4 + n * 0.16
        colors = [(0, BLUE)] + ([(t_uma + 0.05, GREEN)] if bucket == 3 else [])
        through_box(s, t, [cx(bucket), slot_y(0)], colors)
    flashes = [first + 0.25] + [t_espalha - 0.15 + n * 0.16 for n in range(len(order))]
    box(s, "hashCode()", flashes=flashes)
    ring(s, [(t_busca, [500, BOX_Y]), (t_uma, [cx(3), slot_y(0)])], t_busca, seconds)
    check(s, cx(3), slot_y(0), t_uma + 0.05)
    label(s, T["one_check"], 500, 560, 50, GREEN, t_uma + 0.1)
    return s


def pilha(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "pilha")
    a = A["pilha"]
    t_todas, t_20, t_so, t_busca, t_cerca = (c.at(a[k]) for k in ("todas", "20", "so", "busca", "cerca"))
    buckets(s, dim_from=t_todas, keep=PILE)
    n_keys = 10
    gap = (t_so - 0.6) / n_keys
    scan = (c.end() - 0.15 - (t_busca + 0.2)) / (n_keys - 1)
    for j in range(n_keys):
        t = 0.2 + j * gap
        visit = t_busca + 0.2 + j * scan
        colors = [(0, BLUE), (t_so, CORAL), (visit, GOLD), (visit + 0.25, CORAL)]
        through_box(s, t, [cx(PILE), slot_y(j)], colors)
    box(s, "hashCode() = 42", flashes=[0.2 + j * gap + 0.25 for j in range(n_keys)])
    moves = [(t_busca + 0.2 + j * scan, [cx(PILE), slot_y(j)]) for j in range(n_keys)]
    ring(s, [(t_busca, moves[0][1])] + moves, t_busca, seconds)
    x, size, line = (720, 48, 60) if LANG == "pt" else (680, 44, 58)  # "in the same bucket" é mais largo
    label(s, T["keys20"], x, 420, size, WHITE, t_20)
    label(s, T["same_bucket"], x, 420 + line, size, WHITE, t_20 + 0.2)
    label(s, T["cmp10k"], 690 if LANG == "pt" else 685, 610, 46, CORAL, t_cerca)
    label(s, T["per_lookup"], 690 if LANG == "pt" else 685, 668, 40, MUTED, t_cerca + 0.15)
    return s


def squares(s, name, color, cells, size, at, row_gap=0.06):
    """Quadradinhos em linhas; cada linha é uma camada e aparece em seguida da anterior."""
    rows = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    for n, (y, xs) in enumerate(sorted(rows.items())):
        shapes = [
            {"ty": "rc", "d": 1, "s": fixed([size, size]), "p": fixed([x, 0]), "r": fixed(4)} for x in xs
        ]
        shapes.append({"ty": "fl", "c": fixed(cel.rgb(color)), "o": fixed(100), "r": 1})
        layer = s.shape(f"{name}-{n}", shapes, 0, s.seconds, 0, y)
        appear(layer, at + n * row_gap, 0.15)


def medido(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "medido")
    a = A["medido"]
    t_287, t_95, t_parte, t_quatro = (c.at(a[k]) for k in ("287", "95", "parte", "quatro"))
    size, step, left = 26, 31, 60
    label(s, T["time_title"], 500, 50, 42, MUTED, 0)
    label(s, T["good"], left, 150, 40, WHITE, t_287, justify=0)
    squares(s, "bom", GREEN, [(620, 150)], size, t_287)
    label(s, T["part"], left, 240, 40, WHITE, t_parte, justify=0)
    for n in range(4):
        squares(s, f"fraco-{n}", GOLD, [(620 + n * step, 240)], size, t_quatro + n * 0.08)
    label(s, T["const"], left, 340, 40, CORAL, t_95, justify=0)
    cols = 26
    x_first = (cel.W - (cols - 1) * step) / 2
    cells = [(x_first + (n % cols) * step, 410 + (n // cols) * step) for n in range(332)]
    squares(s, "constante", CORAL, cells, size, t_95 + 0.05)
    label(s, T["unit"], 500, 880, 38, MUTED, t_287 + 0.5)
    return s


TREE = [
    (500, 330),
    (330, 470),
    (670, 470),
    (230, 610),
    (430, 610),
    (570, 610),
    (770, 610),
    (180, 750),
    (280, 750),
    (380, 750),
]
PARENT = [None, 0, 0, 1, 1, 2, 2, 3, 3, 4]


def decisao(c, seconds):
    s = cel.Scene(seconds, ready(seconds), "decisao")
    a = A["decisao"]
    t_des, t_duas, t_mas = (c.at(a[k]) for k in ("des", "duas", "mas"))
    t_cumpre, t_entao, t_use, t_estado = (c.at(a[k]) for k in ("cumpre", "entao", "use", "estado"))
    out_a = [(0, 100), (t_mas, 100), (t_mas + 0.3, 0)]
    # parte A: a pilha vira árvore (chave Comparable) e a busca desce poucos níveis
    label(s, T["comparable"], 500, 60, 46, VIOLET, 0, end=t_mas + 0.3)
    buckets(s, opacity=[(0, 100), (t_des, 100), (t_des + 0.4, 0)])
    for child, parent in enumerate(PARENT):
        if parent is None:
            continue
        (x1, y1), (x2, y2) = TREE[parent], TREE[child]
        edge = s.shape("aresta", [path([[x1, y1], [x2, y2]]), stroke(EDGE, 5)], t_des + 0.4, t_mas + 0.3)
        edge["ks"]["o"] = fade([(t_des + 0.4, 0), (t_des + 0.7, 100), (t_mas, 100), (t_mas + 0.3, 0)])
    path_nodes = [0, 1, 4, 9]
    hop = 0.22
    found = t_des + 0.9 + hop * (len(path_nodes) - 1)
    for j, (x, y) in enumerate(TREE):
        pile = [cx(PILE), slot_y(j)]
        colors = [(0, CORAL), (t_des, VIOLET)] + ([(found + 0.05, GREEN)] if j == 9 else [])
        key(s, [(0, pile), (t_des, pile), (t_des + 0.5, [x, y])], colors, end=t_mas + 0.3, opacity=out_a)
    moves = [(t_des + 0.9 + n * hop, list(TREE[node])) for n, node in enumerate(path_nodes)]
    ring(
        s,
        moves,
        t_des + 0.8,
        t_mas + 0.3,
        [(t_des + 0.8, 0), (t_des + 1.0, 100), (t_mas, 100), (t_mas + 0.3, 0)],
    )
    label(s, T["slow2"], 500, 170, 50, GOLD, t_duas, end=t_mas + 0.3)["ks"]["o"] = fade(
        [(t_duas, 0), (t_duas + 0.3, 100), (t_mas, 100), (t_mas + 0.3, 0)]
    )
    # parte B: o contrato do Java aceita o hashCode constante
    out_b = [(t_mas + 0.2, 0), (t_mas + 0.5, 100), (t_entao, 100), (t_entao + 0.25, 0)]
    for layer in (
        s.shape("contrato", rect(900, 320, 28, CARD, EDGE, 5), t_mas, t_entao + 0.3, 500, 480),
        txt(s, T["contract"], 500, 395, 48, WHITE, t_mas, t_entao + 0.3, justify=2),
        txt(s, T["same_value"], 500, 470, 36, MUTED, t_mas, t_entao + 0.3, justify=2),
    ):
        layer["ks"]["o"] = fade(out_b)
    ok_in = [(t_cumpre, 0), (t_cumpre + 0.2, 100), (t_entao, 100), (t_entao + 0.25, 0)]
    badge = s.shape(
        "ok",
        [
            {"ty": "el", "s": fixed([62, 62]), "p": fixed([0, 0])},
            {"ty": "fl", "c": fixed(cel.rgb(GREEN)), "o": fixed(100), "r": 1},
        ],
        t_cumpre,
        t_entao + 0.3,
        320,
        555,
    )
    tick = s.shape(
        "ok-check",
        [path([[-14, 1], [-4, 11], [15, -10]]), stroke(BODY, 8)],
        t_cumpre,
        t_entao + 0.3,
        320,
        555,
    )
    note = txt(s, T["allowed"], 560, 555, 46, GREEN, t_cumpre, t_entao + 0.3, justify=2)
    for layer in (badge, tick, note):
        layer["ks"]["o"] = fade(ok_in)
    # parte C: o estado todo da chave espalha as chaves de novo
    label(s, T["whole"], 500, 60, 48, GREEN, t_entao + 0.2)
    buckets(s, opacity=[(t_entao + 0.1, 0), (t_entao + 0.4, 100)])
    halves = [(T["user"], 345, BLUE), (T["device"], 655, VIOLET)]
    merge = t_estado + 0.1
    for text, x, color in halves:
        part = s.shape("metade", rect(290, 84, 18, color), t_use, merge + 0.4, x, BOX_Y - 30)
        word = txt(s, text, x, BOX_Y - 30, 36, BODY, t_use, merge + 0.4, justify=2)
        for layer in (part, word):
            layer["ks"]["p"] = track(
                [(t_use, [x, BOX_Y - 30]), (merge, [x, BOX_Y - 30]), (merge + 0.35, [500, BOX_Y + 150])]
            )
            layer["ks"]["o"] = fade([(t_use, 0), (t_use + 0.2, 100), (merge + 0.2, 100), (merge + 0.4, 0)])
    hash_y = BOX_Y + 150
    hb = s.shape("hash-caixa", rect(BOX_W, 110, 24, CARD, GOLD, 6), t_estado, seconds, 500, hash_y)
    ht = txt(s, "hashCode()", 500, hash_y, 46, GOLD, t_estado, seconds, justify=2)
    for layer in (hb, ht):
        appear(layer, t_estado, 0.2)
    for n, bucket in enumerate([4, 1, 6, 0, 3, 7, 2, 5]):
        t = merge + 0.45 + n * 0.11
        moves = [(t, [500, hash_y]), (t + 0.4, [cx(bucket), slot_y(0)])]
        key(s, moves, [(0, GREEN)], start=t, opacity=[(t, 0), (t + 0.1, 100)])
    return s


SCENES = [
    ("situacao", situacao),
    ("balde", balde),
    ("pilha", pilha),
    ("medido", medido),
    ("decisao", decisao),
]


def main():
    words = json.loads((PROD / "voice/palavras.json").read_text(encoding="utf-8"))
    registry = json.loads((PROD / "narracao.voz.json").read_text(encoding="utf-8"))
    seconds = {line["scene"]: line["seconds"] for line in registry["lines"]}
    current = json.loads((BASE / f"content.{LANG}.json").read_text(encoding="utf-8"))
    if VOZ:
        return fit_voice_times(seconds)
    source = json.loads((BASE / "content.pt.json").read_text(encoding="utf-8")) if LANG != "pt" else None
    kept = {scene["id"]: scene["durationSec"] for scene in source["scenes"]} if source else {}
    fecho = next(scene for scene in current["scenes"] if scene["id"] == "fecho")
    fecho["durationSec"] = kept.get("fecho", round(seconds["fecho"] + 0.6, 1))

    (PROD / "public/lottie").mkdir(parents=True, exist_ok=True)
    (BASE / "lottie").mkdir(exist_ok=True)
    scenes = []
    licencas_path = BASE / "licencas.json"
    licencas = json.loads(licencas_path.read_text(encoding="utf-8")) if licencas_path.exists() else {}
    suffix = "" if LANG == "pt" else f".{LANG}"
    for scene_id, build in SCENES:
        duration = round(seconds[scene_id] + 0.3, 1)
        data = build(Clock(words[scene_id]["palavras"]), duration).finish()
        (PROD / "public/lottie" / f"{scene_id}.json").write_text(data, encoding="utf-8")
        (BASE / "lottie" / f"{scene_id}{suffix}.json").write_text(data, encoding="utf-8")
        licencas[f"{scene_id}{suffix}"] = {
            "license": "Original",
            "author": "projeto (gerado por renders/short-hashmap-colisoes-java/gerar.py)",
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
    total = sum(scene["durationSec"] for scene in scenes)
    print(f"{EPISODE}: {len(scenes)} cenas, {total:.1f} s")


def fit_voice_times(seconds):
    """Cada cena do content.voz.json fica com a duração da animação (fala + 0,3 s); o cartão final,
    fala + 0,6 s."""
    path_voz = PROD / "content.voz.json"
    content = json.loads(path_voz.read_text(encoding="utf-8"))
    for scene in content["scenes"]:
        margin = 0.6 if scene["id"] == "fecho" else 0.3
        scene["durationSec"] = round(seconds[scene["id"]] + margin, 1)
    path_voz.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(scene["durationSec"] for scene in content["scenes"])
    print(f"{EPISODE}: content.voz.json com {total:.1f} s")


if __name__ == "__main__":
    main()
