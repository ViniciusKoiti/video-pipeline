"""Planos do kit (motion-video 0.9.0 / motion-kit 0.16.0) do banco-digital-dinheiro-pt.

Mede todos os planos `broll` do `scenes.json` pela voz real (WAVs de `voice/paced`, `shot_bounds`) e grava
`planos.json`: id `<cena>-p<índice>`, cenário (E, S, P, T), início no vídeo e tempo em que a mídia fica na
tela (até a próxima mídia da cena, como `_media_frames` do render). Depois escreve o `content.json` do
motion-video só com os planos que não dependem da boca da capivara (decisão do dono de 2026-11-17: ela narra
em quadro, e o kit ainda não a faz falar): a tela do celular (T) e a Ana na sala (S).

Cada grupo de planos seguidos vira uma cena `cast`; o tempo de cada movimento sai da posição da palavra na
fala, na mesma proporção que o render usa para os planos. Valores do app são de exemplo e a tela diz isso;
número com fato fica no painel do template, fora do celular (outline, decisão 8). Sem nome, logo ou cor de
banco no app (revisão de risco).

Rodar da raiz do repositório:
    uv run --no-sync python data/episodes/banco-digital-dinheiro-pt/kit/gerar_planos.py
"""

from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from app.media.narration import strip_pauses, timeline_length, timeline_position  # noqa: E402
from app.pipeline.schemas import ScenesManifest  # noqa: E402
from app.pipeline.shots import shot_bounds  # noqa: E402

EPISODE = ROOT / "data/episodes/banco-digital-dinheiro-pt"
HERE = Path(__file__).resolve().parent
FPS = 30
NOTE = "valores de exemplo"

MANIFEST = ScenesManifest.model_validate_json((EPISODE / "scenes.json").read_text())
SCENES = {scene.id: scene for scene in MANIFEST.scenes}


def wav_seconds(scene_id: str) -> float:
    wavs = sorted((EPISODE / "voice/paced").glob(f"{scene_id}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)
    if not wavs:
        raise SystemExit(f"{scene_id}: sem WAV em voice/paced")
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wavs[-1])])
    return float(out)


SECONDS = {scene.id: wav_seconds(scene.id) for scene in MANIFEST.scenes}
SCENE_START: dict[str, float] = {}
_t = 0.0
for _scene in MANIFEST.scenes:
    SCENE_START[_scene.id] = _t
    _t += SECONDS[_scene.id]


def planes() -> list[dict]:
    """Todos os planos broll, na ordem do vídeo, com início e tempo na tela."""
    out = []
    for scene in MANIFEST.scenes:
        total_ms = round(SECONDS[scene.id] * 1000)
        bounds = shot_bounds(scene.narration, scene.shots, total_ms)
        media = [i for i, shot in enumerate(scene.shots) if shot.kind in ("photo", "broll")]
        for k, i in enumerate(media):
            shot = scene.shots[i]
            end = bounds[media[k + 1]][0] if k + 1 < len(media) else total_ms
            letter = re.match(r"Cenário ([A-Z])", shot.search_query or "")
            out.append({
                "id": f"{scene.id}-p{i}", "scene": scene.id, "letter": letter.group(1) if letter else "?",
                "start": round(SCENE_START[scene.id] + bounds[i][0] / 1000, 3),
                "seconds": round((end - bounds[i][0]) / 1000, 3),
                "anchor": shot.anchor, "query": shot.search_query,
            })
    return out


PLANES = planes()
BY_ID = {plane["id"]: plane for plane in PLANES}


def word_at(scene_id: str, phrase: str) -> float:
    """Segundo do vídeo em que a frase começa, na proporção que o render usa para as âncoras."""
    scene = SCENES[scene_id]
    spoken = strip_pauses(scene.narration)
    pos = spoken.find(phrase)
    if pos < 0:
        raise SystemExit(f"{scene_id}: {phrase!r} não está na fala")
    return SCENE_START[scene_id] + timeline_position(scene.narration, pos) / timeline_length(scene.narration) * SECONDS[scene_id]


class Group:
    """Planos seguidos que viram uma cena cast; `at` dá o tempo relativo ao começo da cena."""

    def __init__(self, ids: list[str]) -> None:
        self.ids = ids
        self.start = BY_ID[ids[0]]["start"]
        self.duration = round(sum(BY_ID[i]["seconds"] for i in ids), 3)
        for a, b in zip(ids, ids[1:]):
            if abs(BY_ID[a]["start"] + BY_ID[a]["seconds"] - BY_ID[b]["start"]) > 0.01:
                raise SystemExit(f"{a} e {b} não são planos seguidos")

    def at(self, scene_id: str, phrase: str, shift: float = 0.0) -> float:
        return round(min(max(word_at(scene_id, phrase) - self.start + shift, 0.0), self.duration - 0.1), 2)

    def plane(self, plane_id: str, shift: float = 0.0) -> float:
        return round(BY_ID[plane_id]["start"] - self.start + shift, 2)


# ---------- peças comuns ----------

def living(night: bool) -> dict:
    scene = {
        "floorY": 0.9167, "camera": {"horizon": 0.4028}, "floor": {"fill": "#c79a6b", "guides": 0},
        "light": {"tint": "#22407a", "strength": 0.45, "dim": 0.22, "shadow": 0.18, "direction": -0.6} if night
        else {"shadow": 0.2, "direction": -0.3},
        "props": [
            {"id": "parede", "kind": "living-wall", "x": 0.5, "z": 1.5, "height": 1.389},
            {"id": "quadro", "kind": "living-art", "x": 0.4375, "z": 1.49, "height": 1.389},
            {"id": "janela", "kind": "living-window-night" if night else "living-window", "x": 0.8281, "z": 1.49, "height": 1.389},
            {"id": "porta", "kind": "living-door", "x": 1.1719, "z": 1.49, "height": 1.389},
            {"id": "planta", "kind": "living-plant", "x": -0.0469, "z": 1.4, "height": 0.6111},
            {"id": "sofa", "kind": "living-sofa", "x": 0.4375, "z": 1.3, "height": 0.4167},
            {"id": "mesinha", "kind": "living-table", "x": 0.1328, "z": 1.28, "height": 0.5833},
        ],
        "actions": [{"actor": "ana", "type": "sit", "target": "sofa", "atSec": 0, "durationSec": 0}],
    }
    return scene


def ana(gestures: list, expressions: list, looks: list | None = None) -> dict:
    actor = {"id": "ana", "character": "ana", "x": 0.4375, "z": 1.3, "size": 0.611, "extras": [],
             "gestures": gestures, "expressions": expressions}
    if looks:
        actor["looks"] = looks
    return actor


def phone_scene(sid: str, group: Group, screen: dict, framings: list | None = None, **app: object) -> dict:
    overlay = {"type": "app", "screen": screen, **app}
    scene = {
        "id": sid, "type": "cast", "durationSec": group.duration, "floorY": 0.9583,
        "floor": {"fill": "#e4dcc6", "guides": 0}, "shadows": False,
        "props": [{"id": "celular", "kind": "phone", "x": 0.5, "z": 1, "height": 0.9167, "overlay": overlay}],
        "actors": [],
    }
    if framings:
        scene["framings"] = framings
    return scene


def fatura(lights: dict[str, float] | None = None, detalhes: bool = False, rotativo: bool = False, primary: bool = True) -> dict:
    """A fatura do cartão (valores de exemplo), com os três botões; `lights` acende botões por id."""
    lights = lights or {}

    def button(bid: str, label: str, primary: bool = False) -> dict:
        b = {"type": "button", "id": bid, "label": label}
        if primary:
            b["primary"] = True
        if bid in lights:
            b["lightAtSec"] = lights[bid]
        return b

    elements = [
        {"type": "header", "title": "Fatura do cartão", "back": True},
        {"type": "bill", "id": "fatura", "label": "Fatura atual · exemplo", "value": "R$ 1.200,00", "due": "Vence dia 20"},
        button("tudo", "Pagar tudo", primary=primary), button("outro", "Pagar outro valor"), button("parcelar", "Parcelar"),
    ]
    if detalhes:
        elements += [
            {"type": "section", "title": "Detalhes da fatura"},
            {"type": "line", "id": "original", "label": "Valor original da dívida", "value": "›"},
            {"type": "line", "id": "juros", "label": "Juros e encargos", "value": "›"},
        ]
    if rotativo:
        elements += [{"type": "section", "title": "Crédito"},
                     {"type": "line", "id": "rotativo", "label": "Crédito rotativo", "value": "›"}]
    return {"note": NOTE, "elements": elements}


INICIO = {  # a tela do celular da capivara na S01 e na S50 (espelho)
    "note": NOTE,
    "elements": [
        {"type": "header", "title": "Olá!"},
        {"type": "balance", "id": "saldo", "label": "Saldo disponível", "value": 1550, "caption": "valores de exemplo"},
        {"type": "section", "title": "Sua conta"},
        {"type": "line", "id": "tarifa", "label": "Tarifa mensal", "value": "R$ 0,00"},
        {"type": "line", "id": "pix", "label": "Pix", "tag": "grátis"},
        {"type": "row", "id": "padaria", "icon": "card", "label": "Padaria", "sub": "cartão", "value": "− R$ 100,00", "tone": "out"},
        {"type": "line", "id": "fatura", "label": "Fatura do cartão", "value": "R$ 1.200,00"},
    ],
}


# ---------- cenas ----------

def s04() -> dict:
    g = Group(["S04-p0", "S04-p1", "S04-p2"])
    advance = 1.0
    advance_at = max(g.plane("S04-p1") - advance, 0.8)
    inside = advance_at + advance - 1 / 3
    back_at = g.plane("S04-p2", -0.3)
    scene = {"id": "s04-sala-salario", "type": "cast", "durationSec": g.duration, **living(night=False)}
    scene["actors"] = [ana(
        gestures=[{"atSec": 0, "gesture": "phone"}, {"atSec": 0.3, "gesture": "phoneBuzz"}, {"atSec": 1.2, "gesture": "phone"}],
        expressions=[{"atSec": 0.5, "expression": "surprised"}, {"atSec": round(back_at, 2), "expression": "laugh"}],
    )]
    scene["dive"] = {
        "on": "ana", "advanceAtSec": round(advance_at, 2), "advanceSec": advance,
        "backAtSec": round(back_at, 2), "backSec": 0.8,
        "from": {"on": "ana", "part": 0.5, "width": 0.5}, "to": {"on": "ana", "part": 0.22, "width": 0.28},
        "screen": {
            "note": NOTE,
            "elements": [
                {"type": "header", "title": "Olá!"},
                {"type": "balance", "id": "saldo", "label": "Saldo disponível", "value": 3120, "from": 120,
                 "countAtSec": round(max(g.at("S04", "o saldo sobe") - inside, 0.2), 2), "countSec": 1.0, "caption": "valores de exemplo"},
                {"type": "section", "title": "Últimas movimentações"},
                {"type": "row", "id": "salario", "icon": "in", "label": "Salário", "sub": "hoje", "value": "+ R$ 3.000,00", "tone": "in", "atSec": 0.1},
            ],
            "overlays": [{"type": "notice", "icon": "bell", "title": "Salário recebido", "text": "+ R$ 3.000,00", "atSec": 0}],
        },
    }
    return scene


def s09() -> dict:
    g = Group(["S09-p0"])
    screen = {"note": "valor de exemplo", "elements": [
        {"type": "header", "title": "Pix", "back": True},
        {"type": "hero", "id": "enviado", "icon": "check", "title": "Pix enviado", "text": "valor de exemplo", "value": "R$ 50,00"},
        {"type": "line", "id": "tarifa", "label": "Tarifa", "value": "R$ 0,00"},
    ]}
    framings = [{"atSec": 0, "x": 0.5, "y": 0.5, "width": 1},
                {"atSec": g.at("S09", "tarifa zero"), "travelSec": 0.6, "on": "celular", "element": "tarifa", "width": 0.42}]
    return phone_scene("s09-tela-pix", g, screen, framings)


def s11() -> dict:
    g = Group(["S11-p0"])
    screen = {"elements": [
        {"type": "header", "title": "Saque", "back": True},
        {"type": "hero", "id": "saque", "icon": "atm", "title": "Saque em rede parceira", "text": "Tarifa por saque"},
        {"type": "button", "id": "sacar", "label": "Sacar", "primary": True, "lightAtSec": g.at("S11", "sacar nas redes")},
    ]}
    return phone_scene("s11-tela-saque", g, screen)


def s19() -> dict:
    g = Group(["S19-p0"])
    scene = {"id": "s19-sala-noite", "type": "cast", "durationSec": g.duration, **living(night=True)}
    scene["actors"] = [ana(gestures=[{"atSec": 0, "gesture": "phone"}],
                           expressions=[{"atSec": 0, "expression": "neutral"},
                                        {"atSec": g.at("S19", "Será que"), "expression": "raised"}])]
    scene["framings"] = [{"atSec": 0, "on": "ana", "part": 0.42, "width": 0.62},
                         {"atSec": g.duration - 0.2, "travelSec": g.duration - 0.4, "on": "ana", "part": 0.4, "width": 0.5}]
    return scene


def s20() -> dict:
    g = Group(["S20-p0", "S20-p2"])
    screen = {"elements": [
        {"type": "header", "title": "Sua conta", "back": True},
        {"type": "balance", "id": "saldo", "label": "Saldo", "value": 0, "hidden": True},
        {"type": "line", "id": "rende", "label": "Rendimento", "value": "100% do CDI"},
        {"type": "chart", "id": "grafico", "label": "Rendimento do mês", "days": ["dia 1", "dia 30", "dia 31"],
         "jumpAtSec": g.at("S20", "chega de uma vez"), "jumpLabel": "chega de uma vez"},
    ]}
    framings = [{"atSec": 0, "on": "celular", "element": "rende", "width": 0.42},
                {"atSec": g.plane("S20-p2"), "travelSec": 0.7, "on": "celular", "element": "grafico", "width": 0.42}]
    return phone_scene("s20-tela-saldo", g, screen, framings)


def s24_s25() -> list[dict]:
    g = Group(["S24-p0", "S24-p1", "S25-p0", "S25-p1"])
    advance = 1.0
    advance_at = g.plane("S24-p1") - advance
    inside = advance_at + advance - 1 / 3
    back_at = g.plane("S25-p1", -0.2)

    def rel(scene_id: str, phrase: str) -> float:
        return round(max(g.at(scene_id, phrase) - inside, 0.1), 2)

    screen = fatura()
    scene = {"id": "s24-sala-fatura", "type": "cast", "durationSec": g.duration, **living(night=False)}
    scene["actors"] = [ana(
        gestures=[{"atSec": 0, "gesture": "phone"}, {"atSec": 0.3, "gesture": "phoneBuzz"}, {"atSec": 1.2, "gesture": "phone"},
                  {"atSec": round(back_at + 3.0, 2), "gesture": "think"}],
        expressions=[{"atSec": 0.6, "expression": "furrow"}, {"atSec": round(back_at, 2), "expression": "worried"}],
    )]
    scene["dive"] = {
        "on": "ana", "advanceAtSec": round(advance_at, 2), "advanceSec": advance,
        "backAtSec": round(back_at, 2), "backSec": 0.8,
        "from": {"on": "ana", "part": 0.45, "width": 0.55}, "to": {"on": "ana", "part": 0.22, "width": 0.28},
        "screen": screen,
        "sketchAtSec": rel("S25", "Digamos"),
        "marks": [
            {"type": "circle", "target": "outro", "atSec": rel("S25", "cem reais")},
        ],
    }
    tail = Group(["S25-p3"])
    tela = phone_scene(
        "s25-tela-salvo", tail, fatura(), [{"atSec": 0, "on": "celular", "element": "outro", "width": 0.5}],
        sketchAtSec=0,
        marks=[{"type": "circle", "target": "outro", "atSec": 0, "durationSec": 0.1},
               {"type": "note", "target": "outro", "text": "resto", "side": "left", "atSec": 0, "durationSec": 0.1},
               {"type": "note", "target": "outro", "text": "salvo crédito\nmais vantajoso", "side": "right", "atSec": 0.3}],
    )
    return [scene, tela]


def s31() -> dict:
    g = Group(["S31-p0"])
    return phone_scene("s31-tela-parcelar", g, fatura(lights={"parcelar": g.at("S31", "pode virar")}),
                       [{"atSec": 0, "on": "celular", "element": "parcelar", "width": 0.5}])


def s32() -> dict:
    g = Group(["S32-p0"])
    screen = fatura(rotativo=True)
    screen["overlays"] = [{"type": "stamp", "text": "Parcelado", "target": "fatura", "atSec": g.at("S32", "parcelado")}]
    return phone_scene(
        "s32-tela-parcelado", g, screen, [{"atSec": 0, "on": "celular", "element": "parcelar", "width": 0.55}],
        marks=[{"type": "arrow", "from": "fatura", "to": "rotativo", "atSec": g.at("S32", "financiado de novo")},
               {"type": "strike", "target": "rotativo", "atSec": g.at("S32", "no rotativo")}],
    )


def s45() -> dict:
    g = Group(["S45-p0"])
    return phone_scene("s45-tela-pagar-tudo", g, fatura(lights={"tudo": g.at("S45", "eu pagaria a fatura inteira")}, primary=False),
                       [{"atSec": 0, "x": 0.5, "y": 0.5, "width": 1},
                        {"atSec": g.at("S45", "O primeiro"), "travelSec": 0.6, "on": "celular", "element": "tudo", "width": 0.45}])


def s46() -> dict:
    g = Group(["S46-p0"])
    return phone_scene(
        "s46-tela-esboco", g, fatura(detalhes=True),
        [{"atSec": 0, "on": "celular", "element": "original", "width": 0.5}],
        sketchAtSec=0.4,
        marks=[{"type": "circle", "target": "original", "atSec": g.at("S46", "o valor original")},
               {"type": "circle", "target": "juros", "atSec": g.at("S46", "juros e encargos")}],
    )


def s50() -> dict:
    g = Group(["S50-p1"])
    return phone_scene(
        "s50-tela-etiquetas", g, INICIO, [{"atSec": 0, "on": "celular", "width": 0.62}],
        sketchAtSec=0.2,
        marks=[{"type": "note", "target": "padaria", "text": "cartão passado", "side": "left", "atSec": 0.9},
               {"type": "note", "target": "saldo", "text": "saldo", "side": "right", "atSec": 1.6},
               {"type": "note", "target": "fatura", "text": "fatura", "side": "right", "atSec": 2.3}],
    )


def s52() -> dict:
    g = Group(["S52-p0"])
    scene = {"id": "s52-sala-apaga", "type": "cast", "durationSec": g.duration, **living(night=True)}
    off = g.at("S52", "nunca tinha parado")
    scene["actors"] = [ana(gestures=[{"atSec": 0, "gesture": "phone"}, {"atSec": off, "gesture": "phoneOff"}],
                           expressions=[{"atSec": 0, "expression": "neutral"},
                                        {"atSec": g.at("S52", "Quero ler"), "expression": "laugh"}])]
    scene["framings"] = [{"atSec": 0, "on": "ana", "part": 0.4, "width": 0.55},
                         {"atSec": g.duration - 0.2, "travelSec": g.duration - 0.6, "on": "ana", "part": 0.42, "width": 0.66}]
    return scene


# ---------- quadro do escritório (closes sem a capivara) ----------

EXTRATO_LINHAS = [  # o mês da Ana, com os mesmos valores de exemplo das telas (LEIA.md)
    {"id": "salario", "label": "Salário", "day": "dia 1", "value": "+ R$ 3.000", "kind": "in"},
    {"id": "pix", "label": "Pix", "day": "dia 3", "value": "− R$ 50", "kind": "out"},
    {"id": "padaria", "label": "Padaria", "day": "dia 5", "value": "− R$ 100", "kind": "out"},
    {"id": "fatura", "label": "Fatura", "day": "dia 20", "value": "− R$ 1.200", "kind": "out"},
    {"id": "saldo", "label": "Saldo", "day": "dia 30", "value": "R$ 1.770", "kind": "total"},
]
# As marcas do quadro ao longo do vídeo: cada uma nasce numa palavra da fala; depois do plano em que nasce, entra
# já desenhada (`drawn`) em todo plano do quadro. A passageira (pulse) só vale no plano em que acontece.
BOARD_EVENTS = [  # (cena, frase, ajuste em s, marca, passageira)
    ("S10", "mandar um Pix", 0.0, {"type": "circle", "line": "pix"}, False),
    ("S10", "não rende tarifa", 0.0, {"type": "strike", "line": "pix"}, False),
    ("S18", "são as tarifas", 0.0, {"type": "circle", "line": "padaria"}, False),
    ("S22", "é o float", 0.0, {"type": "question", "line": "saldo"}, False),
    ("S23", "a linha do dia 20", 0.0, {"type": "pulse", "line": "fatura", "durationSec": 1.6}, True),
    ("S31", "mais vantajoso", 0.0, {"type": "pulse", "line": "fatura", "durationSec": 1.6}, True),
    ("S33", "é o crédito", 0.2, {"type": "underline", "line": "fatura"}, False),
    ("S43", "E o salário", 0.4, {"type": "circle", "line": "salario"}, False),
    ("S44", "Eu acho que é por isso", 0.3, {"type": "highlight", "line": "salario"}, False),
    ("S47", "ficar na conta", 0.0, {"type": "pulse", "line": "saldo", "durationSec": 1.6}, True),
    ("S49", "Numa compra fora do crédito", 0.0, {"type": "pulse", "line": "padaria", "durationSec": 1.6}, True),
    ("S49", "No resto da fatura", 0.0, {"type": "pulse", "line": "fatura", "durationSec": 1.6}, True),
]


def marks_for(group: Group) -> list[dict]:
    """As marcas do quadro num plano: as anteriores já desenhadas, as do plano no tempo da fala."""
    end, out = group.start + group.duration, []
    for scene_id, phrase, shift, mark, passing in BOARD_EVENTS:
        t = word_at(scene_id, phrase) + shift
        if t < group.start - 0.01:
            if not passing:
                out.append({**{k: v for k, v in mark.items() if k != "durationSec"}, "atSec": 0, "drawn": True})
        elif t < end - 0.1:
            out.append({**mark, "atSec": round(t - group.start, 2)})
    return out


# Close do quadro: largura 0,46 deixa de fora a capivara de pé à esquerda (x 0,46; com 0,56 a faixa dela aparecia
# vazia na borda).
def board_scene(sid: str, group: Group, statement: dict, width: float = 0.46) -> dict:
    return {
        "id": sid, "type": "cast", "durationSec": group.duration, "floorY": 0.9167, "camera": {"horizon": 0.4028},
        "floor": {"fill": "#b98352", "guides": 0}, "light": {"shadow": 0.2, "direction": -0.3},
        "props": [
            {"id": "parede", "kind": "office-wall", "x": 0.5, "z": 1.5, "height": 1.389},
            {"id": "janela", "kind": "office-window", "x": 0.1039, "z": 1.49, "height": 1.389},
            {"id": "planta", "kind": "office-plant", "x": 1.174, "z": 1.45, "height": 0.4583},
            {"id": "quadro", "kind": "office-board", "x": 0.8516, "z": 1.49, "height": 1.389,
             "overlay": {"type": "statement", "title": "Extrato do mês", "note": NOTE, "lines": EXTRATO_LINHAS, **statement}},
            {"id": "cadeira", "kind": "office-chair", "x": 0.2344, "z": 1.3, "height": 0.5556},
            {"id": "mesa", "kind": "office-desk", "x": 0.1953, "z": 1.1, "height": 0.5222},
        ],
        "actors": [],
        "framings": [{"atSec": 0, "on": "quadro", "anchor": "center", "width": width}],
    }


# o extrato já escrito no frame 0 (`written`, motion-video depois do 0.10.0): sem ele o quadro se apagava e
# reescrevia a cada corte; as marcas de planos anteriores levam `drawn` pelo mesmo motivo
ESCRITO = {"written": True}


def s05_quadro() -> dict:
    g = Group(["S05-p1"])
    words = [g.at("S05", w) for w in ("o salário", "um Pix", "uma compra na padaria", "a fatura do cartão", "e o saldo")]
    step = (words[-1] - words[0]) / 4
    return board_scene("s05-quadro-extrato", g, {
        "writeAtSec": round(max(words[0] - 0.1, 0), 2), "perLineSec": round(step * 0.8, 2), "gapSec": round(step * 0.2, 2)})


def s07_quadro() -> dict:
    g = Group(["S07-p2"])
    start = g.at("S07", "cada uma")
    pulses = [{"type": "pulse", "line": line["id"], "atSec": round(min(start + 0.45 * i, g.duration - 0.2), 2), "durationSec": 0.6}
              for i, line in enumerate(EXTRATO_LINHAS)]
    return board_scene("s07-quadro-rastro", g, {**ESCRITO, "marks": pulses})


def s43_quadro() -> dict:
    g = Group(["S43-p0"])
    return board_scene("s43-quadro-salario", g, {**ESCRITO, "marks": marks_for(g)})


def s44_quadro() -> dict:
    g = Group(["S44-p1"])
    return board_scene("s44-quadro-destaque", g, {**ESCRITO, "marks": marks_for(g)})


# ---------- padaria (planos sem a capivara) ----------

def bakery(sid: str, group: Group, pos: dict | None, actors: list, framings: list) -> dict:
    maquininha = {"id": "maquininha", "kind": "pos-terminal", "x": 0.8984, "z": 1.17, "height": 0.0889, "lift": 0.3472}
    if pos:
        maquininha["overlay"] = {"type": "pos", **pos}
    return {
        "id": sid, "type": "cast", "durationSec": group.duration, "floorY": 0.9167, "camera": {"horizon": 0.4028},
        "floor": {"fill": "#bf9a6a", "guides": 0}, "light": {"shadow": 0.2, "direction": -0.3},
        "props": [
            {"id": "parede", "kind": "bakery-wall", "x": 0.5, "z": 1.5, "height": 1.389},
            {"id": "porta", "kind": "bakery-door", "x": 0.1172, "z": 1.49, "height": 1.389},
            {"id": "prateleira", "kind": "bakery-shelf", "x": 0.7969, "z": 1.49, "height": 1.389},
            {"id": "vitrine", "kind": "bakery-vitrine", "x": 0.4688, "z": 1.32, "height": 0.4583},
            {"id": "balcao", "kind": "bakery-counter", "x": 0.7891, "z": 1.15, "height": 0.3472},
            maquininha,
        ],
        "actors": actors, "framings": framings,
    }


def lauro(expressions: list, gestures: list | None = None, looks: list | None = None) -> dict:
    actor = {"id": "lauro", "character": "lauro", "x": 0.7891, "z": 1.26, "size": 0.597, "look": "left", "expressions": expressions}
    if gestures:
        actor["gestures"] = gestures
    if looks:
        actor.pop("look")
        actor["looks"] = looks
    return actor


def ana_balcao(expressions: list) -> dict:
    return {"id": "ana", "character": "ana", "x": 0.6406, "z": 1.05, "size": 0.611, "facing": "right", "expressions": expressions}


VISOR_100 = {"amount": "R$ 100,00", "note": "(exemplo)"}


def s12_padaria() -> dict:
    g = Group(["S12-p0"])
    cobra = g.at("S12", "pode ser cobrado")
    return bakery("s12-padaria-lauro", g, None,
                  [lauro(expressions=[{"atSec": 0, "expression": "neutral"}, {"atSec": cobra, "expression": "worried"}],
                         looks=[{"atSec": 0, "look": "front"}, {"atSec": cobra, "look": "right"}])],
                  [{"atSec": 0, "on": "lauro", "part": 0.4, "width": 0.5},
                   {"atSec": g.duration - 0.2, "travelSec": g.duration - 0.5, "on": "lauro", "part": 0.38, "width": 0.42}])


def s13_padaria() -> dict:
    g = Group(["S13-p1"])
    return bakery("s13-padaria-balcao", g, {**VISOR_100, "amountAtSec": g.at("S13", "cem reais")},
                  [lauro(expressions=[{"atSec": 0, "expression": "laugh"}],
                         gestures=[{"atSec": 0.2, "gesture": "wave"}, {"atSec": 1.6, "gesture": "rest"}]),
                   ana_balcao([{"atSec": 0, "expression": "laugh"}])],
                  [{"atSec": 0, "x": 0.76, "y": 0.55, "width": 0.6}])  # rostos e balcão no quadro


def s14_padaria() -> dict:
    g = Group(["S14-p0"])
    return bakery("s14-padaria-maquininha", g,
                  {**VISOR_100, "amountAtSec": 0, "tapAtSec": g.at("S14", "encosta"), "approvedAtSec": g.at("S14", "aprovada")},
                  [],  # no close, o ombro do seu Lauro entrava na borda
                  [{"atSec": 0, "on": "maquininha", "anchor": "screen", "width": 0.16}])


# ---------- a capivara narradora (abertura, S01–S08) ----------
# Ela fala em quadro com a voz do narrador (decisão do dono, 2026-11-17). A boca veio no kit 0.17.0 /
# motion-video 0.10.0 (`speech[].text`: a boca segue as letras do trecho). Os trechos são uma palavra cada, com o
# tempo da voz ouvido pelo Whisper local (`palavras.py` → `palavras/<wav>.json`); sem esse arquivo, a cena cai
# nos trechos dos silêncios reais do WAV (silencedetect), sem texto.

CAPIVARA_FALA = True
COLA_SEC = 0.15  # intervalo entre palavras menor que isso não fecha a boca (o trecho anterior encosta no seguinte)


def _silences(scene_id: str) -> list[tuple[float, float]]:
    wav = sorted((EPISODE / "voice/paced").glob(f"{scene_id}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)[-1]
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(wav), "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    return list(zip(starts, ends + [SECONDS[scene_id]] * (len(starts) - len(ends))))


def speech_spans(scene_id: str) -> list[tuple[float, float]]:
    """Trechos com voz da cena, em segundos do vídeo."""
    spans, cursor = [], 0.0
    for start, end in _silences(scene_id):
        if start - cursor > 0.05:
            spans.append((cursor, start))
        cursor = end
    if SECONDS[scene_id] - cursor > 0.05:
        spans.append((cursor, SECONDS[scene_id]))
    return [(SCENE_START[scene_id] + a, SCENE_START[scene_id] + b) for a, b in spans]


def _norm(word: str) -> str:
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", word.lower()).encode("ascii", "ignore").decode())


def _align(heard: list[list], script: list[str]) -> list[tuple[str, float, float]]:
    """As palavras do roteiro com o tempo das ouvidas. O Whisper escreve número em algarismo e erra nome ("R $ 100",
    "Nubang"): onde as duas listas não batem, as palavras do roteiro dividem o trecho ouvido pelo tamanho."""
    out: list[tuple[str, float, float]] = []
    ops = difflib.SequenceMatcher(None, [_norm(w[0]) for w in heard], [_norm(w) for w in script], autojunk=False).get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if j1 == j2:
            continue
        if tag == "equal":
            out += [(script[j1 + k], heard[i1 + k][1], heard[i1 + k][2]) for k in range(i2 - i1)]
            continue
        a = heard[i1][1] if i1 < i2 else (heard[i1 - 1][2] if i1 else 0.0)
        b = heard[i2 - 1][2] if i1 < i2 else (heard[i1][1] if i1 < len(heard) else a)
        sizes = [max(len(_norm(w)), 1) for w in script[j1:j2]]
        t = a
        for word, size in zip(script[j1:j2], sizes):
            step = (b - a) * size / sum(sizes)
            out.append((word, t, t + step))
            t += step
    return out


def word_spans(scene_id: str) -> list[tuple[float, float, str]] | None:
    """As palavras da fala da cena (texto do roteiro, tempo ouvido pelo Whisper local), em segundos do vídeo,
    coladas onde o intervalo é curto."""
    wav = sorted((EPISODE / "voice/paced").glob(f"{scene_id}-azure_speech-*.wav"), key=lambda p: p.stat().st_mtime)[-1]
    path = HERE / "palavras" / f"{wav.stem}.json"
    if not path.exists():
        return None
    heard = [[re.sub(r"^[^\wÀ-ú]+", "", text), a, b] for text, a, b in json.loads(path.read_text())["words"]]
    heard = [w for w in heard if _norm(w[0])]
    words = [list(w) for w in _align(heard, strip_pauses(SCENES[scene_id].narration).split())]
    for cur, nxt in zip(words, words[1:]):
        if nxt[1] - cur[2] < COLA_SEC:
            cur[2] = nxt[1]
    return [(SCENE_START[scene_id] + a, SCENE_START[scene_id] + b, text) for text, a, b in words if b - a > 0.02]


def speech_for(group: Group) -> list[dict]:
    """Os trechos de fala dentro do grupo, relativos ao começo da cena cast (uma palavra cada; teto de 400)."""
    end = group.start + group.duration
    out = []
    for scene_id in {BY_ID[i]["scene"] for i in group.ids}:
        spans = word_spans(scene_id) or [(a, b, "") for a, b in speech_spans(scene_id)]
        for a, b, text in spans:
            a, b = max(a, group.start), min(b, end)
            if b - a > 0.05:
                out.append({"atSec": round(a - group.start, 2), "durationSec": round(b - a, 2), **({"text": text} if text else {})})
    return sorted(out, key=lambda s: s["atSec"])[:400]


def capivara(group: Group, x: float, z: float = 1.3, **cues: object) -> dict:
    actor = {"id": "capivara", "character": "capivara", "x": x, "z": z, "size": 0.556, **cues}
    if CAPIVARA_FALA:
        actor["speech"] = speech_for(group)
    return actor


def office(night: bool, statement: dict | None = None) -> dict:
    quadro = {"id": "quadro", "kind": "office-board", "x": 0.8516, "z": 1.49, "height": 1.389}
    if statement is not None:
        quadro["overlay"] = {"type": "statement", "title": "Extrato do mês", "note": NOTE, "lines": EXTRATO_LINHAS, **statement}
    return {
        "floorY": 0.9167, "camera": {"horizon": 0.4028},
        "floor": {"fill": "#5e4c45" if night else "#b98352", "guides": 0},
        "light": {"tint": "#22407a", "strength": 0.45, "dim": 0.22, "shadow": 0.18, "direction": -0.6} if night
        else {"shadow": 0.2, "direction": -0.3},
        "props": [
            {"id": "parede", "kind": "office-wall", "x": 0.5, "z": 1.5, "height": 1.389},
            {"id": "janela", "kind": "office-window-night" if night else "office-window", "x": 0.1039, "z": 1.49, "height": 1.389},
            {"id": "planta", "kind": "office-plant", "x": 1.174, "z": 1.45, "height": 0.4583},
            quadro,
            {"id": "cadeira", "kind": "office-chair", "x": 0.2344, "z": 1.3, "height": 0.5556},
            {"id": "mesa", "kind": "office-desk", "x": 0.1953, "z": 1.1, "height": 0.5222},
        ],
    }


SENTA = [{"actor": "capivara", "type": "sit", "target": "cadeira", "atSec": 0, "durationSec": 0}]


def s01_abertura() -> dict:
    """Abre dentro do app do celular da mesa e recua até a capivara; em «Mas nada é grátis» ela olha para a câmera."""
    g = Group(["S01-p0", "S01-p1"])
    turn = g.plane("S01-p1")
    scene = {"id": "s01-abertura", "type": "cast", "durationSec": g.duration, **office(night=True)}
    scene["actors"] = [capivara(g, 0.2344, looks=[{"atSec": 0, "look": "right"}, {"atSec": turn, "look": "front"}],
                                expressions=[{"atSec": 0, "expression": "neutral"}, {"atSec": turn, "expression": "suspicious"}])]
    scene["actions"] = SENTA
    scene["dive"] = {"on": "mesa", "out": True, "backAtSec": round(max(turn - 2.2, 0.8), 2), "backSec": 2.0, "closeWidth": 0.13,
                     "screen": INICIO}
    return scene


def s02_mesa() -> dict:
    g = Group(["S02-p0"])
    scene = {"id": "s02-mesa", "type": "cast", "durationSec": g.duration, **office(night=True)}
    scene["actors"] = [capivara(g, 0.2344, look="front",
                                gestures=[{"atSec": 0.3, "gesture": "think"}],
                                expressions=[{"atSec": 0, "expression": "neutral"},
                                             {"atSec": g.at("S02", "um vírgula um"), "expression": "raised"}])]
    scene["actions"] = SENTA
    # a capivara à direita do centro: o painel do número entra no canto inferior esquerdo
    scene["framings"] = [{"atSec": 0, "x": 0.17, "y": 0.55, "width": 0.45}]
    return scene


def s03_rosto() -> dict:
    g = Group(["S03-p0"])
    scene = {"id": "s03-rosto", "type": "cast", "durationSec": g.duration, **office(night=True)}
    scene["actors"] = [capivara(g, 0.2344, look="front",
                                gestures=[{"atSec": 0.4, "gesture": "wave"}, {"atSec": 1.8, "gesture": "rest"}],
                                expressions=[{"atSec": 0, "expression": "laugh"},
                                             {"atSec": g.at("S03", "só confio"), "expression": "suspicious"}])]
    scene["actions"] = SENTA
    # push-in no rosto, que termina à direita do centro: a palavra «extrato» entra no meio da tela. x e y são
    # frações da tela (o centro da caixa); o rosto sentado fica em x ≈ 0,29: x 0,25 o deixa a ~63% do quadro
    # (v1 com x 0,17 cortava o rosto na borda direita)
    scene["framings"] = [{"atSec": 0, "x": 0.2, "y": 0.55, "width": 0.45},
                         {"atSec": round(g.duration - 0.3, 2), "travelSec": round(g.duration - 0.8, 2), "x": 0.25, "y": 0.47, "width": 0.3}]
    return scene


# De pé no quadro, a capivara fica à esquerda dele (x 0,46): em 0,6 ela cobria a coluna dos rótulos (v1). A borda
# esquerda do quadro fica em ~0,565 da tela; o braço apontando chega nela.
NO_QUADRO = 0.46
ENQUADRA_QUADRO = {"atSec": 0, "x": 0.68, "y": 0.5, "width": 0.62}


def s05_quadro_vazio() -> dict:
    g = Group(["S05-p0"])
    scene = {"id": "s05-quadro-vazio", "type": "cast", "durationSec": g.duration, **office(night=False)}
    scene["actors"] = [capivara(g, NO_QUADRO, look="front", gestures=[{"atSec": 0.3, "gesture": "point"}],
                                expressions=[{"atSec": 0, "expression": "raised"}])]
    scene["framings"] = [ENQUADRA_QUADRO]
    return scene


def s06_olha() -> dict:
    g = Group(["S06-p0"])
    scene = {"id": "s06-olha-extrato", "type": "cast", "durationSec": g.duration, **office(night=False, statement=ESCRITO)}
    scene["actors"] = [capivara(g, NO_QUADRO, facing="right", look="right", expression="suspicious")]
    scene["framings"] = [{"atSec": 0, "on": "quadro", "anchor": "center", "width": 0.66}]
    return scene


def s06_pensa() -> dict:
    g = Group(["S06-p1"])
    scene = {"id": "s06-pensa", "type": "cast", "durationSec": g.duration, **office(night=False, statement=ESCRITO)}
    pergunta = g.at("S06", "De onde vem isso")
    scene["actors"] = [capivara(g, NO_QUADRO, gestures=[{"atSec": 0.4, "gesture": "think"}, {"atSec": pergunta, "gesture": "shrug"}],
                                looks=[{"atSec": 0, "look": "right"}, {"atSec": pergunta, "look": "front"}],
                                expressions=[{"atSec": 0, "expression": "furrow"}, {"atSec": pergunta, "expression": "suspicious"}])]
    # a capivara à direita do centro (painel do número no canto inferior esquerdo), o quadro na borda direita
    scene["framings"] = [{"atSec": 0, "x": 0.4, "y": 0.5, "width": 0.55}]
    return scene


def s07_aponta() -> dict:
    g = Group(["S07-p0"])
    scene = {"id": "s07-tres-fontes", "type": "cast", "durationSec": g.duration, **office(night=False, statement=ESCRITO)}
    scene["actors"] = [capivara(g, NO_QUADRO, look="front",
                                gestures=[{"atSec": 0.2, "gesture": "point"}, {"atSec": 1.4, "gesture": "rest"},
                                          {"atSec": g.at("S07", "três fontes"), "gesture": "raise"},
                                          {"atSec": g.at("S07", "que ele chama de float"), "gesture": "point"}],
                                expressions=[{"atSec": 0, "expression": "neutral"},
                                             {"atSec": g.at("S07", "float"), "expression": "raised"}])]
    scene["framings"] = [ENQUADRA_QUADRO]
    return scene


def s08_pergunta() -> dict:
    g = Group(["S08-p0"])
    scene = {"id": "s08-pergunta", "type": "cast", "durationSec": g.duration, **office(night=False, statement=ESCRITO)}
    scene["actors"] = [capivara(g, NO_QUADRO, gestures=[{"atSec": 0.3, "gesture": "shrug"}],
                                looks=[{"atSec": 0, "look": "right"}, {"atSec": g.at("S08", "qual dessas"), "look": "front"}],
                                expressions=[{"atSec": 0, "expression": "neutral"},
                                             {"atSec": g.at("S08", "qual dessas"), "expression": "raised"}])]
    scene["framings"] = [ENQUADRA_QUADRO]
    return scene


# ---------- o resto com a capivara (S10–S52) ----------
# De pé ao lado do quadro (dia), na padaria (S13–S17) e sentada à mesa de noite (S50–S52). Enquadramentos: WIDE
# (ela à esquerda, o quadro inteiro), MEDIO (ela à direita do centro, a borda do quadro; o painel de número do
# template entra no canto inferior esquerdo), PEITO (centrada nela) e o close do quadro sem ela.

WIDE = ENQUADRA_QUADRO
MEDIO = {"atSec": 0, "x": 0.40, "y": 0.5, "width": 0.55}
PEITO = {"atSec": 0, "x": 0.39, "y": 0.45, "width": 0.34}  # ela a ~70% do quadro; a borda do quadro (0,565) fica de fora
SEM_QUADRO = {"atSec": 0, "x": 0.38, "y": 0.42, "width": 0.32}  # sem o extrato no quadro (S40)
CLOSE_Q = {"atSec": 0, "on": "quadro", "anchor": "center", "width": 0.46}
MESA = {"atSec": 0, "x": 0.17, "y": 0.55, "width": 0.45}  # sentada, à direita do centro (como a S02)
ROSTO_MESA = {"atSec": 0, "x": 0.25, "y": 0.47, "width": 0.3}  # o close da S03
GERAL = {"atSec": 0, "x": 0.5, "y": 0.5, "width": 1}


def corte(frame: dict, at: float) -> dict:
    """Troca de enquadramento seca no segundo dado (1 frame de viagem)."""
    return {**frame, "atSec": round(at, 2), "travelSec": 0}


def chega(frame: dict, g: Group) -> dict:
    """Aproximação lenta que termina no fim do plano."""
    return {**frame, "atSec": round(g.duration - 0.2, 2), "travelSec": round(max(g.duration - 0.8, 0.5), 2)}


def deixas(g: Group, sid: str, gestures=(), expressions=(("0", "neutral"),), looks=()) -> dict:
    """As deixas da capivara: (frase da fala ou segundos, valor); "0" é o começo do plano."""
    def when(k: object) -> float:
        if k == "0":
            return 0.0
        return round(min(float(k), g.duration - 0.1), 2) if isinstance(k, (int, float)) else g.at(sid, str(k))
    out: dict = {}
    if gestures:
        out["gestures"] = [{"atSec": when(k), "gesture": v} for k, v in gestures]
    out["expressions"] = [{"atSec": when(k), "expression": v} for k, v in expressions]
    if looks:
        out["looks"] = [{"atSec": when(k), "look": v} for k, v in looks]
    else:
        out["look"] = "front"
    return out


def em_pe(sid: str, g: Group, framings: list, **cues: object) -> dict:
    scene = {"id": sid, "type": "cast", "durationSec": g.duration,
             **office(night=False, statement={**ESCRITO, "marks": marks_for(g)})}
    scene["actors"] = [capivara(g, NO_QUADRO, **cues)]
    scene["framings"] = framings
    return scene


def sentada(sid: str, g: Group, framings: list | None, **cues: object) -> dict:
    scene = {"id": sid, "type": "cast", "durationSec": g.duration,
             **office(night=True, statement={**ESCRITO, "marks": marks_for(g)})}
    scene["actors"] = [capivara(g, 0.2344, **cues)]
    scene["actions"] = SENTA
    if framings:
        scene["framings"] = framings
    return scene


def close_quadro(sid: str, plane: str) -> dict:
    g = Group([plane])
    return board_scene(sid, g, {**ESCRITO, "marks": marks_for(g)})


def resto_escritorio() -> list[dict]:
    G = lambda pid: Group([pid])  # noqa: E731
    out = [close_quadro("s10-quadro-pix", "S10-p0")]
    g = G("S10-p2")
    out.append(em_pe("s10-pix-riscado", g, [WIDE], **deixas(g, "S10", [(0.2, "point")], (("0", "furrow"),), (("0", "right"),))))
    out.append(close_quadro("s18-quadro-padaria", "S18-p0"))
    g = G("S18-p1")
    out.append(em_pe("s18-acho", g, [MEDIO, chega(PEITO, g)], **deixas(g, "S18", [(0.3, "think")],
                                                                        (("0", "neutral"), ("porque quem emite", "raised")))))
    g = G("S21-p0")
    out.append(em_pe("s21-por-baixo", g, [WIDE, chega(MEDIO, g)], **deixas(g, "S21", [(0.3, "think")],
                                                                            (("0", "furrow"), ("ou uma conta de pagamentos", "raised")))))
    out.append(close_quadro("s22-quadro-saldo", "S22-p0"))
    g = G("S23-p0")
    out.append(em_pe("s23-mas", g, [WIDE], **deixas(g, "S23", [(0.2, "raise"), ("a linha do dia 20", "point")],
                                                     (("0", "raised"),), (("0", "front"), ("a linha do dia 20", "right")))))
    out.append(close_quadro("s26-quadro", "S26-p0"))
    g = G("S26-p1")
    out.append(em_pe("s26-subiu", g, [MEDIO], **deixas(g, "S26", [(0.3, "open"), ("e chegou", "rest")], (("0", "surprised"),))))
    g = G("S27-p0")
    out.append(em_pe("s27-parcelado", g, [WIDE], **deixas(g, "S27", [(0.3, "point"), ("O cheque especial", "rest")],
                                                          (("0", "neutral"), ("O cheque especial", "raised")),
                                                          (("0", "right"), ("O cheque especial", "front")))))
    g = G("S28-p0")
    out.append(em_pe("s28-lei", g, [MEDIO, chega(PEITO, g)], **deixas(g, "S28", [(0.2, "raise"), ("Sem limites aprovados", "think")],
                                                                       (("0", "raised"), ("Sem limites aprovados", "neutral")))))
    g = G("S29-p0")
    cem = g.at("S29", "Cem mais cem", -0.2)
    out.append(em_pe("s29-cem", g, [WIDE, corte(CLOSE_Q, cem)], **deixas(g, "S29", [(0.3, "point"), (cem - 0.3, "rest")],
                                                                          (("0", "furrow"),), (("0", "right"),))))
    g = G("S30-p0")
    out.append(em_pe("s30-encargos", g, [MEDIO], **deixas(g, "S30", [(0.3, "think"), ("tudo entra", "open")], (("0", "furrow"),))))
    g = G("S31-p1")
    out.append(em_pe("s31-vantajoso", g, [WIDE], **deixas(g, "S31", [(0.2, "raise"), ("E o teto", "rest")], (("0", "raised"),),
                                                          (("0", "front"), ("mais vantajoso", "right"), ("E o teto", "front")))))
    g = Group(["S33-p0", "S33-p2"])
    out.append(em_pe("s33-credito", g, [WIDE, corte(MEDIO, g.plane("S33-p2"))],
                     **deixas(g, "S33", [(0.3, "point"), (g.plane("S33-p2"), "rest")],
                              (("0", "neutral"), ("cresceu trinta e três", "raised")),
                              (("0", "right"), (g.plane("S33-p2"), "right"), ("cresceu trinta e três", "front")))))
    g = G("S34-p0")
    out.append(em_pe("s34-juro", g, [MEDIO, chega(PEITO, g)], **deixas(g, "S34", [(0.3, "cross"), ("Descontado o risco", "open")],
                                                                        (("0", "furrow"),))))
    g = G("S35-p0")
    out.append(em_pe("s35-margem", g, [MEDIO], **deixas(g, "S35", [(0.3, "think")], (("0", "furrow"),))))
    g = G("S36-p0")
    out.append(em_pe("s36-atrasos", g, [MEDIO], **deixas(g, "S36", [("subiu", "open")], (("0", "neutral"), ("subiu", "surprised")))))
    g = G("S37-p0")
    out.append(em_pe("s37-risco", g, [WIDE, chega(MEDIO, g)], **deixas(g, "S37", [("cresceu de propósito", "shrug")],
                                                                        (("0", "neutral"), ("cresceu de propósito", "suspicious")))))
    g = G("S38-p0")
    out.append(em_pe("s38-qual", g, [WIDE], **deixas(g, "S38", [(0.3, "think")], (("0", "furrow"), ("No segundo trimestre", "raised")),
                                                      (("0", "right"), ("No segundo trimestre", "front")))))
    g = G("S40-p0")
    out.append(em_pe("s40-fatia", g, [SEM_QUADRO], **deixas(g, "S40", [("somam", "open"), ("O crédito não chega", "rest")],
                                                             (("0", "surprised"), ("O crédito não chega", "laugh")))))
    g = Group(["S41-p0"])
    out.append(em_pe("s41-aguenta", g, [MEDIO], **deixas(g, "S41", [(0.3, "shrug"), ("A aposta de origem", "think")],
                                                          (("0", "raised"), ("A aposta de origem", "neutral")))))
    g = G("S41-p2")
    out.append(em_pe("s41-fracao", g, [PEITO], **deixas(g, "S41", [(0.2, "open")])))
    g = G("S42-p0")
    out.append(em_pe("s42-hoje", g, [MEDIO], **deixas(g, "S42", [(0.3, "point"), ("Diz ter", "rest")], (("0", "neutral"), ("Diz ter", "raised")),
                                                       (("0", "right"), ("Diz ter", "front")))))
    g = G("S44-p0")
    out.append(em_pe("s44-principal", g, [MEDIO, chega(PEITO, g)], **deixas(g, "S44", [(0.3, "think")],
                                                                             (("0", "neutral"), ("menos inadimplência", "raised")))))
    g = G("S45-p2")
    out.append(em_pe("s45-sobra", g, [PEITO], **deixas(g, "S45", [(0.2, "raise")], (("0", "raised"),))))
    g = G("S46-p2")
    out.append(em_pe("s46-mostrar", g, [MEDIO], **deixas(g, "S46", [(0.2, "raise")])))
    g = G("S47-p0")
    out.append(em_pe("s47-terceiro", g, [WIDE], **deixas(g, "S47", [(0.2, "raise"), ("ficar na conta", "point")], (("0", "raised"),),
                                                          (("0", "front"), ("ficar na conta", "right")))))
    g = G("S48-p0")
    out.append(em_pe("s48-quarto", g, [MEDIO], **deixas(g, "S48", [(0.2, "raise"), ("pode ir para outro banco", "open")],
                                                         (("0", "neutral"), ("pode ir para outro banco", "raised")))))
    g = G("S48-p2")
    out.append(em_pe("s48-direito", g, [PEITO], **deixas(g, "S48", [(0.3, "open")])))
    g = G("S49-p0")
    fecha, volta = g.at("S49", "setenta centavos", -0.2), g.at("S49", "No resto da fatura")
    out.append(em_pe("s49-tetos", g, [WIDE, corte(CLOSE_Q, fecha), corte(WIDE, volta)],
                     **deixas(g, "S49", [("Numa compra fora do crédito", "point"), (fecha - 0.3, "rest"), (volta, "point")],
                              (("0", "neutral"), ("Numa compra fora do crédito", "raised")),
                              (("0", "front"), ("Numa compra fora do crédito", "right")))))
    return out


def resto_noite() -> list[dict]:
    g = Group(["S50-p0"])
    s50 = sentada("s50-volta-celular", g, None, **deixas(g, "S50"))
    s50["dive"] = {"on": "mesa", "advanceAtSec": 0.1, "advanceSec": 1.0, "closeWidth": 0.13, "screen": INICIO}
    out = [s50]
    g = Group(["S51-p0"])
    out.append(sentada("s51-tres-frentes", g, [MESA], **deixas(g, "S51", [("ganha em três frentes", "open"), ("A maior delas", "rest")],
                                                                (("0", "neutral"), ("crédito, float e tarifas", "raised")))))
    g = Group(["S51-p2"])
    out.append(sentada("s51-maior", g, [ROSTO_MESA], **deixas(g, "S51", (), (("0", "laugh"),))))
    g = Group(["S52-p1"])
    out.append(sentada("s52-inscreve", g, [MESA], **deixas(g, "S52", [(0.3, "wave"), (g.duration - 0.6, "rest")], (("0", "laugh"),))))
    return out


def resto_padaria() -> list[dict]:
    out = []
    g = Group(["S13-p0"])
    ana_entra = {"id": "ana", "character": "ana", "x": 0.12, "z": 1.05, "size": 0.611, "facing": "right", "expression": "laugh"}
    scene = bakery("s13-padaria-fila", g, None,
                   [lauro(expressions=[{"atSec": 0, "expression": "laugh"}]),
                    capivara(g, 0.36, z=1.2, facing="right", look="right", expression="neutral"), ana_entra], [GERAL])
    scene["actions"] = [{"actor": "ana", "type": "walkTo", "x": 0.6406, "z": 1.05, "atSec": 0.2, "durationSec": round(g.duration - 0.5, 2)}]
    out.append(scene)
    g = Group(["S14-p1"])
    sai = 1.0
    ana_sai = {"id": "ana", "character": "ana", "x": 0.6406, "z": 1.05, "size": 0.611, "facing": "right", "expression": "laugh",
               "gestures": [{"atSec": 0.1, "gesture": "wave"}, {"atSec": sai, "gesture": "rest"}]}
    cap = capivara(g, 0.36, z=1.2, facing="right", look="right",
                   expressions=[{"atSec": 0, "expression": "neutral"}, {"atSec": g.at("S14", "ainda recebe uma parte"), "expression": "suspicious"}])
    scene = bakery("s14-padaria-sai", g, {**VISOR_100, "amountAtSec": 0},
                   [lauro(expressions=[{"atSec": 0, "expression": "laugh"}], gestures=[{"atSec": 0.1, "gesture": "wave"}, {"atSec": 1.5, "gesture": "rest"}]),
                    ana_sai, cap],
                   [{"atSec": 0, "x": 0.53, "y": 0.55, "width": 0.8}])  # caixa até 0,93: a Ana (e a mochila) sai pela direita
    scene["actions"] = [{"actor": "ana", "type": "walkTo", "x": 1.0, "z": 1.05, "atSec": sai, "durationSec": 2.6},
                        {"actor": "capivara", "type": "walkTo", "x": 0.60, "z": 1.1, "atSec": round(g.duration - 3.2, 2), "durationSec": 2.0}]
    out.append(scene)
    no_balcao = dict(x=0.60, z=1.1)  # em 0,64 e 1,05 ela tapava o seu Lauro
    g = Group(["S15-p0"])
    out.append(bakery("s15-padaria-teto", g, {**VISOR_100, "amountAtSec": 0},
                      [lauro(expressions=[{"atSec": 0, "expression": "neutral"}]),
                       capivara(g, **no_balcao, **deixas(g, "S15", [(0.3, "think"), ("Numa conta de depósito", "raise")],
                                                         (("0", "neutral"), ("Numa conta de depósito", "raised"))))],
                      [{"atSec": 0, "on": "capivara", "part": 0.4, "width": 0.5}]))
    g = Group(["S16-p0"])
    out.append(bakery("s16-padaria-visor", g, {**VISOR_100, "amountAtSec": 0},
                      [lauro(expressions=[{"atSec": 0, "expression": "neutral"}]),
                       capivara(g, **no_balcao, **deixas(g, "S16", [(0.3, "point")], (("0", "raised"),), (("0", "right"),)))],
                      [{"atSec": 0, "x": 0.8, "y": 0.6, "width": 0.4},
                       {"atSec": 2.2, "travelSec": 1.6, "on": "maquininha", "anchor": "screen", "width": 0.18}]))
    g = Group(["S17-p0"])
    out.append(bakery("s17-padaria-aponta", g, {**VISOR_100, "amountAtSec": 0},
                      [lauro(expressions=[{"atSec": 0, "expression": "neutral"}]),
                       capivara(g, **no_balcao, **deixas(g, "S17", [(0.3, "point"), ("Uma compra no crédito", "raise")],
                                                         (("0", "neutral"), ("Uma compra no crédito", "raised")),
                                                         (("0", "right"), ("Uma compra no crédito", "front"))))],
                      [{"atSec": 0, "x": 0.75, "y": 0.55, "width": 0.5}]))
    return out


def clip_order(cenas: list[dict]) -> list[dict]:
    """As cenas cast na ordem do vídeo, para o clipe único. Cada cena é achada pela sequência de planos seguidos da
    mesma cena do roteiro (o número no id) cuja soma dá a duração dela; os 76 planos têm de sair cobertos uma vez."""
    def runs(scene_number: str):
        ids = [p["id"] for p in PLANES]
        for i in range(len(ids)):
            for j in range(i + 1, min(i + 4, len(ids)) + 1):
                run = ids[i:j]
                if any(not BY_ID[r]["scene"].startswith("S" + scene_number) for r in run) and not scene_number.startswith("24"):
                    break
                yield run
    placed, used = [], set()
    for cena in cenas:
        number = re.match(r"s(\d\d)", cena["id"]).group(1)
        hits = [r for r in runs(number) if abs(sum(BY_ID[x]["seconds"] for x in r) - cena["durationSec"]) < 0.002
                and BY_ID[r[0]]["scene"] == f"S{number}" and not used & set(r)]
        if len(hits) != 1:
            raise SystemExit(f"{cena['id']}: {len(hits)} sequências de planos com {cena['durationSec']} s")
        used |= set(hits[0])
        placed.append((BY_ID[hits[0][0]]["start"], cena))
    missing = [p["id"] for p in PLANES if p["id"] not in used]
    if missing:
        raise SystemExit(f"planos sem cena: {missing}")
    placed.sort(key=lambda item: item[0])
    tempos = [{"id": cena["id"], "start": start, "durationSec": cena["durationSec"]} for start, cena in placed]
    (HERE / "clipe-tempos.json").write_text(json.dumps(tempos, ensure_ascii=False, indent=1) + "\n")
    return [cena for _, cena in placed]


def main() -> int:
    (HERE / "planos.json").write_text(json.dumps(PLANES, ensure_ascii=False, indent=1) + "\n")
    scenes = [s04(), s09(), s11(), s19(), s20(), *s24_s25(), s31(), s32(), s45(), s46(), s50(), s52()]
    content = {"version": 2, "format": "landscape-hd", "fps": FPS, "style": "pencil-sketch", "assets": {}, "scenes": scenes}
    (HERE / "content-tela-ana.json").write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n")
    lote2 = [s05_quadro(), s07_quadro(), s12_padaria(), s13_padaria(), s14_padaria(), s43_quadro(), s44_quadro()]
    content2 = {**content, "scenes": lote2}
    (HERE / "content-quadro-padaria.json").write_text(json.dumps(content2, ensure_ascii=False, indent=1) + "\n")
    print(f"quadro e padaria: {len(lote2)} cenas, {sum(s['durationSec'] for s in lote2):.1f} s")
    abertura = [s01_abertura(), s02_mesa(), s03_rosto(), s05_quadro_vazio(), s06_olha(), s06_pensa(), s07_aponta(), s08_pergunta()]
    content3 = {**content, "scenes": abertura}
    (HERE / "content-abertura.json").write_text(json.dumps(content3, ensure_ascii=False, indent=1) + "\n")
    falas = sum(len(a.get("speech", [])) for s in abertura for a in s["actors"])
    print(f"abertura com a capivara: {len(abertura)} cenas, {sum(s['durationSec'] for s in abertura):.1f} s; "
          f"fala {'ligada' if CAPIVARA_FALA else 'desligada'} ({falas} trechos)")
    escritorio = resto_escritorio()  # na ordem do vídeo: S10, padaria (S13–S17), S18 em diante, noite
    resto = [*escritorio[:2], *resto_padaria(), *escritorio[2:], *resto_noite()]
    (HERE / "content-capivara-resto.json").write_text(json.dumps({**content, "scenes": resto}, ensure_ascii=False, indent=1) + "\n")
    falas = sum(len(a.get("speech", [])) for sc in resto for a in sc["actors"] if a["id"] == "capivara")
    print(f"resto com a capivara: {len(resto)} cenas, {sum(sc['durationSec'] for sc in resto):.1f} s, {falas} palavras na boca")
    clipe = clip_order([*scenes, *lote2, *abertura, *resto])
    (HERE / "content-clipe.json").write_text(json.dumps({**content, "scenes": clipe}, ensure_ascii=False, indent=1) + "\n")
    print(f"clipe único: {len(clipe)} cenas, {sum(sc['durationSec'] for sc in clipe):.1f} s, na ordem do vídeo")
    covered = sum(s["durationSec"] for s in scenes)
    letters = {}
    for plane in PLANES:
        letters[plane["letter"]] = letters.get(plane["letter"], 0) + 1
    print(f"planos broll: {len(PLANES)} {letters}; cenas cast agora: {len(scenes)}, {covered:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
