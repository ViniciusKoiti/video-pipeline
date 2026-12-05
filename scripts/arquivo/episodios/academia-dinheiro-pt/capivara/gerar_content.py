"""Gera o content.json do motion-video: a capivara sobre os fundos A–T do academia-dinheiro-pt.

Uma cena `cast` por plano `photo` ou `broll` de cenário do scenes.json (search_query começando por "Cenário
X"), na ordem do vídeo, com id "<cena>-p<índice do plano>" em minúsculas e a duração do plano: `shot_bounds`
sobre o WAV azure_speech da cena, arredondada pelo tempo acumulado, para a soma bater com a dos planos.
Enquadramento e pose saem da search_query (regras em `parse`), o chão e os pontos de interesse de cada fundo
em FUNDOS, e o que a regra geral não resolve em AJUSTES. Copia os fundos para public/fundos/<letra>.png
(ffmpeg) quando faltam. Reexecutável: sobrescreve só o content.json.

Convenções aprovadas no teste de 2026-11-13: 1280×720, 30 fps, estilo editorial; plano aberto ou médio
com size 0,6 e z 1,0–1,1; close com câmera em z 0,5 e fundo com blur 6; zoom e pan suaves (a câmera anda
no máximo até a capivara ficar a 0,85 de profundidade dela, ou ±0,04 de largura); quem anda de perfil
anda com a câmera seguindo; quem senta senta de perfil num assento do próprio fundo (SEATS), com o
assento a no máximo 20% da altura dela.

Rodar da raiz do repositório:
    uv run python data/episodes/academia-dinheiro-pt/capivara/gerar_content.py
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from app.pipeline.schemas import ScenesManifest  # noqa: E402
from app.pipeline.shots import shot_bounds  # noqa: E402

FUNDOS_DIR = ROOT / "data/cache/fundos-academia-2026-11-12/saida"
HORIZON = 0.46  # camera.horizon padrão do kit
SIZE = 0.6
CLOSE_SIZE = 0.62
Z_BY_FRAMING = {"open": 1.1, "medium": 1.0, "pan": 1.05, "zoom": 1.05}
MIN_DEPTH = 0.85  # o zoom para quando a capivara fica a esta profundidade da câmera
PAN = 0.04
WALK_SPEED = 0.12  # fração da largura por segundo, no plano de referência
LEG_REACH = 0.2  # a capivara alcança o chão sentada num assento de até 20% do size (kit 0.13.0)

# Assentos do próprio fundo (sofá, cadeira, beirada da cama), como `background.obstacles`: onde se senta
# (anchor, frações do quadro) e a ocupação no chão, só do trecho em que ela senta, porque a profundidade
# sai da borda mais próxima. O banco do catálogo (`props` bench) é só contorno e some atrás do corpo.
SEATS: dict[str, dict] = {
    "sofa": {"anchor": (0.265, 0.71), "footprint": [(0.24, 0.77), (0.29, 0.745), (0.3, 0.775), (0.25, 0.8)]},
    "cadeira-vermelha": {
        "anchor": (0.742, 0.737),
        "footprint": [(0.71, 0.79), (0.775, 0.79), (0.775, 0.845), (0.71, 0.845)],
    },
    "cama": {"anchor": (0.68, 0.705), "footprint": [(0.6, 0.74), (0.92, 0.74), (0.92, 0.8), (0.6, 0.8)]},
    "cama-tenis": {
        "anchor": (0.79, 0.705),
        "footprint": [(0.6, 0.74), (0.92, 0.74), (0.92, 0.8), (0.6, 0.8)],
    },
}

# Cada fundo: arquivo, chão (floorY dos pés em z 1), parede (wallY), posições de pé na tela (rodízio), o
# x na tela do objeto de interesse (para onde vai o zoom e o perfil "olha"), de onde a capivara aponta (o
# gesto só aponta para a direita de quem vê), a faixa de caminhada e o banco baixo de quem senta.
FUNDOS: dict[str, dict] = {
    "a": {"file": "a-recepcao.webp", "slots": [0.3, 0.48, 0.22, 0.56], "target": 0.64},
    "b": {"file": "b-catraca.png", "slots": [0.5, 0.62, 0.44, 0.58], "target": 0.76},
    "c": {"file": "c-salao-vazio.png", "slots": [0.34, 0.5, 0.6, 0.42], "target": 0.78, "lane": (0.15, 0.6)},
    "d": {"file": "d-salao-ocupado.webp", "slots": [0.36, 0.52, 0.6, 0.44], "target": 0.78},
    "e": {"file": "e-vestiario.webp", "slots": [0.45, 0.35, 0.52, 0.28], "target": 0.88, "point": 0.55},
    "f": {"file": "f-diretoria.png", "slots": [0.4, 0.3, 0.48], "target": 0.49, "point": 0.27},
    "g": {"file": "g-mesa-economista.webp", "slots": [0.4, 0.3, 0.5, 0.24], "target": 0.41, "point": 0.2},
    "h": {
        "file": "h-biblioteca.webp",
        "slots": [0.45, 0.38, 0.52],
        "target": 0.75,
        "seats": [("cadeira-vermelha", "right"), ("cadeira-vermelha", "left")],
    },
    "i": {"file": "i-balcao-vendas.webp", "slots": [0.45, 0.35, 0.52, 0.28], "target": 0.75, "point": 0.48},
    "j": {
        "file": "j-shopping.webp",
        "wallY": 0.5,
        "slots": [0.45, 0.35, 0.55],
        "target": 0.5,
        "lane": (0.22, 0.6),
    },
    "k": {
        "file": "k-quarteirao.webp",
        "floorY": 0.86,
        "wallY": 0.71,
        "slots": [0.45, 0.3, 0.55],
        "target": 0.64,
        "point": 0.45,
        "lane": (0.2, 0.6),
    },
    "l": {"file": "l-reparticao.png", "slots": [0.4, 0.3, 0.5], "target": 0.77, "lane": (0.12, 0.5)},
    "m": {
        "file": "m-quarto.webp",
        "slots": [0.35, 0.45, 0.25],
        "target": 0.83,
        "seats": [("cama", "right")],
    },
    "n": {
        "file": "n-sala-noite.png",
        "wallY": 0.58,
        "slots": [0.6, 0.52],
        "target": 0.44,
        "seats": [("sofa", "right")],
    },
    "o": {"file": "o-spinning.png", "slots": [0.42, 0.34, 0.5], "target": 0.5},
    "p": {
        "file": "p-escritorio.webp",
        "slots": [0.5, 0.6, 0.42],
        "target": 0.46,
        "point": 0.37,
        "lane": (0.38, 0.72),
    },
    "q": {"file": "q-cozinha.webp", "slots": [0.38, 0.45, 0.32], "target": 0.1},
    "r": {"file": "r-parede-planos.png", "slots": [0.5, 0.25, 0.7], "target": 0.48, "point": 0.22},
    "s": {"file": "s-parque.webp", "wallY": 0.52, "slots": [0.64, 0.36, 0.7], "target": 0.25},
    # Fachada à noite: só a calçada estreita e diagonal (frente de y 0,57 em x 0,07 a 0,74 em x 1; base
    # do prédio de 0,53 em x 0,22 a 0,68 em x 1) é chão; abaixo dela é a rua molhada. Os pés ficam na
    # calçada (ver t_place).
    "t": {
        "file": "t-fachada-noite.webp",
        "floorY": 0.64,
        "wallY": 0.54,
        "size": 0.45,
        "slots": [0.5, 0.4],
        "target": 0.64,
    },
}
for _fundo in FUNDOS.values():
    _fundo.setdefault("floorY", 0.9)
    _fundo.setdefault("wallY", 0.55)
    _fundo.setdefault("size", SIZE)

EXPRESSIONS = {
    "desconfiada": "suspicious",
    "surpresa": "surprised",
    "alegre": "laugh",
    "sorri": "laugh",
    "triste": "sad",
    "levanta a sobrancelha": "raised",
}
GESTURES = {"aponta": "point", "pensativa": "think", "braços cruzados": "cross", "dá de ombros": "shrug"}

# O que não tem pose no kit e o que se usou no lugar (vai para a saída do script).
NOTES: dict[str, str] = {}


def r(value: float, nd: int = 3) -> float:
    return round(value + 0.0, nd)


def t_place(sx: float, fundo: dict) -> tuple[float, float]:
    """Fachada T: o ponto da calçada na coluna sx da tela, como (x no plano de referência, z)."""
    front = 0.568 + 0.189 * (sx - 0.073)
    back = 0.533 + 0.19 * (sx - 0.225)
    y = (front + back) / 2 + 0.01
    z = (fundo["floorY"] - HORIZON) / (y - HORIZON)
    return 0.5 + (sx - 0.5) * z, z


def to_ref(sx: float, z: float) -> float:
    """x na tela (câmera parada) → x no plano de referência, na profundidade z."""
    return 0.5 + (sx - 0.5) * z


def parse(query: str) -> dict:
    """Letra do fundo, enquadramento e pose a partir da search_query do plano."""
    m = re.match(r"Cenário ([A-T])\b(?: \([^)]*\))?,?\s*(.*)", query)
    letter, rest = m.group(1).lower(), m.group(2)
    rest = re.sub(r"\([^)]*\)", "", rest)  # notas entre parênteses (sem texto na tela etc.)
    first, _, pose = rest.partition(";")
    low, pose = rest.lower(), pose.lower()
    if "close" in low:
        framing = "close"
    elif "zoom" in first:
        framing = "zoom"
    elif "pan" in first:
        framing = "pan"
    elif "aberto" in first:
        framing = "open"
    else:
        framing = "medium"
    spec: dict = {
        "letter": letter,
        "framing": framing,
        "pose": "stand",
        "facing": "front",
        "query": query,
        "zoom_on": "capivara"
        if "zoom na capivara" in low
        else ("objeto" if re.search(r"zoom (?:n[oa]s?|numa) ", first) else None),
        "pan_to": "até" in first,
        "notes": [],
    }
    if "anda" in pose or "passa pela catraca" in pose:
        spec["pose"] = "walk"
    elif "sentada" in pose or "no sofá" in pose or "calça o tênis" in pose:
        spec["pose"] = "sit"
    if "de perfil" in pose or "de lado" in pose or "de costas" in pose:
        spec["facing"] = "profile"
    if "olha" in pose or "observa" in pose or "empurra" in pose:
        spec["looks_at_target"] = True
    for word, expr in EXPRESSIONS.items():
        if word in pose:
            spec["expression"] = expr
    for word, gesture in GESTURES.items():
        if word in pose:
            spec["gesture"] = gesture
    if spec.get("gesture") == "think":
        spec.setdefault("expression", "raised")  # como no teste aprovado
    if spec.get("gesture") and spec["pose"] != "sit":
        spec["facing"] = "front"  # gesto só aparece de frente
    if "de costas" in pose:
        spec["notes"].append("de costas: sem vista de costas no JSON, usei perfil")
    for item in ("calculadora", "bolsa", "artigo", "vira a página", "lendo"):
        if item in pose and "na mesa" not in pose:
            spec["notes"].append(f"'{item}': sem objeto na mão nem ação no kit, ficou a pose básica")
    return spec


class Director:
    """Escolhe posição, lado e câmera de cada plano, variando entre as voltas ao mesmo fundo."""

    def __init__(self) -> None:
        self.last: dict[str, dict] = {}
        self.turn: dict[str, int] = defaultdict(int)

    def slot(self, letter: str, avoid: float | None) -> float:
        fundo = FUNDOS[letter]
        slots = fundo["slots"]
        for _ in range(len(slots)):
            sx = slots[self.turn[letter] % len(slots)]
            self.turn[letter] += 1
            if avoid is None or abs(sx - avoid) >= 0.08:
                return sx
        return slots[0]

    def side(self, letter: str, toward_target: bool, sx: float) -> str:
        """Perfil: para o objeto de interesse, ou o lado contrário ao da última vez nesse fundo."""
        target = FUNDOS[letter]["target"]
        toward = "right" if target >= sx else "left"
        if toward_target:
            return toward
        previous = self.last.get(letter, {}).get("facing")
        if previous in ("left", "right"):
            return "left" if previous == "right" else "right"
        return toward

    def place(self, spec: dict) -> dict:
        letter = spec["letter"]
        fundo = FUNDOS[letter]
        last = self.last.get(letter, {})
        framing = spec["framing"]
        if framing == "close":
            # Busto: perto do centro, alternando um pouco entre os closes do mesmo fundo.
            previous = self.last.get(letter + "-close", {}).get("sx")
            options = [x for x in (0.5, 0.45, 0.55) if x != previous]
            spec.update(
                sx=options[self.turn[letter + "-close"] % len(options)], z=1.0, pose="stand", facing="front"
            )
            self.turn[letter + "-close"] += 1
            self.last[letter + "-close"] = spec
        elif spec["pose"] == "sit":
            seats = fundo["seats"]
            index = self.turn[letter + "-seat"] % len(seats)
            if last.get("pose") == "sit" and last.get("scene") == spec["scene"]:
                index = last["seat_index"]  # mesma cena: o mesmo assento
            else:
                self.turn[letter + "-seat"] += 1
            seat, facing = seats[index]
            spec.update(seat=seat, facing=facing, seat_index=index, sx=SEATS[seat]["anchor"][0])
        elif spec["pose"] == "walk":
            lane = fundo.get("lane", (0.25, 0.6))
            previous = self.last.get(letter + "-walk", {}).get("walk_dir")
            direction = "right" if previous != "right" else "left"
            spec.update(walk_dir=direction, facing=direction, z=Z_BY_FRAMING.get(framing, 1.05))
            self.last[letter + "-walk"] = {"walk_dir": direction}
            spec["sx"] = lane[0] if direction == "right" else lane[1]
        else:
            if spec.get("gesture") == "point" and "point" in fundo:
                # Volta a apontar no mesmo fundo: outro passo e outra distância, para não repetir o quadro.
                dx, spec["z_point"] = ((0, None), (0.05, 1.15), (-0.02, 1.08))[
                    self.turn[letter + "-point"] % 3
                ]
                self.turn[letter + "-point"] += 1
                sx = fundo["point"] + dx
            else:
                sx = self.slot(letter, last.get("sx"))
            spec["sx"] = sx
            spec["z"] = spec.pop("z_point", None) or Z_BY_FRAMING[framing]
            if spec["facing"] == "profile":
                spec["facing"] = self.side(letter, spec.get("looks_at_target", False), sx)
            elif spec.get("looks_at_target") and not spec.get("gesture"):
                spec["look"] = "right" if fundo["target"] >= sx else "left"
        if framing == "pan":
            if spec.get("pan_to"):
                spec["pan_dir"] = 1 if fundo["target"] >= spec["sx"] else -1
            else:
                spec["pan_dir"] = -self.last.get(letter + "-pan", {}).get("pan_dir", -1)
            self.last[letter + "-pan"] = {"pan_dir": spec["pan_dir"]}
        return spec

    def remember(self, spec: dict) -> None:
        self.last[spec["letter"]] = spec


def cues(dur: float) -> tuple[float, float]:
    """Quando entram a expressão e o gesto: cedo, mas visíveis, e sempre antes do fim do plano."""
    return r(min(0.4, dur * 0.3), 2), r(min(0.5, dur * 0.35), 2)


def build(spec: dict, sid: str, dur: float) -> dict:
    letter = spec["letter"]
    fundo = FUNDOS[letter]
    framing = spec["framing"]
    size = fundo["size"]
    scene: dict = {
        "id": sid,
        "type": "cast",
        "durationSec": dur,
        "floorY": fundo["floorY"],
        "background": {"assetId": letter, "wallY": fundo["wallY"], "depth": 4},
    }
    actor: dict = {"id": "capi", "character": "capivara"}
    actions: list[dict] = []
    t_expr, t_gest = cues(dur)
    end = r(dur - 0.05, 2)

    if framing == "close":
        scene["floorY"] = 0.92
        scene["background"]["blur"] = 6
        scene["camera"] = {"z": 0.5}
        actor.update(x=r(spec["sx"]), z=1, size=CLOSE_SIZE)
    elif spec["pose"] == "sit":
        seat = SEATS[spec["seat"]]
        (ax, ay), footprint = seat["anchor"], seat["footprint"]
        near = max(y for _, y in footprint)
        depth = (fundo["floorY"] - HORIZON) / (near - HORIZON)  # a conta de castAnchor no kit
        height = (near - ay) * depth  # altura do assento, em fração da altura do quadro
        size = max(size, math.ceil(height / LEG_REACH * 100) / 100)  # pé no chão: assento <= 20% do size
        z = depth - 0.05  # um pouco à frente do móvel, para não sentar "atravessando"
        scene["background"]["obstacles"] = [
            {"id": spec["seat"], "footprint": [[x, y] for x, y in footprint], "anchors": {"seat": [ax, ay]}}
        ]
        actor.update(x=r(to_ref(ax, z)), z=r(z), size=size, facing=spec["facing"])
        actions.append({"actor": "capi", "type": "sit", "target": spec["seat"], "atSec": 0, "durationSec": 0})
    elif spec["pose"] == "walk":
        z = spec["z"]
        if "walk" in spec:
            sx0, sx1 = spec["walk"]
            za, zb = spec.get("walk_z", (z, z))
        else:
            sx0 = spec["sx"]
            dist = min(WALK_SPEED * max(0.6, dur - 0.45), 0.45) / z
            sx1 = sx0 + dist if spec["walk_dir"] == "right" else sx0 - dist
            za = zb = z

        def point(f: float) -> tuple[float, float]:
            """O ponto a uma fração f do trajeto (na tela), como (x de referência, z)."""
            sx = sx0 + (sx1 - sx0) * f
            if letter == "t":
                return t_place(sx, fundo)
            zf = za + (zb - za) * f
            return to_ref(sx, zf), zf

        x0, z0 = point(0)
        x1, z1 = point(1)
        walk_dur = r(min(max(0.6, dur - 0.4), max(1.0, abs(x1 - x0) / WALK_SPEED)), 2)
        if abs(x1 - x0) / walk_dur > 0.18:  # plano curto: anda menos, sem acelerar o passo
            x1, z1 = point(0.18 * walk_dur / abs(x1 - x0))
        start = r(min(0.15, dur - walk_dur - 0.1), 2)
        actor.update(x=r(x0), z=r(z0), size=size, facing="right" if x1 > x0 else "left")
        walk = {
            "actor": "capi",
            "type": "walkTo",
            "x": r(x1),
            "atSec": max(0, start),
            "durationSec": walk_dur,
        }
        if abs(z1 - z0) > 1e-6:
            walk["z"] = r(z1)
        actions.append(walk)
        if spec.get("follow", letter != "t" and abs(z1 - z0) < 1e-6):
            scene["follow"] = {"actor": "capi", "distance": r(z0), "x": True}
        if spec.get("turn_front_at") is not None:
            actions.append(
                {
                    "actor": "capi",
                    "type": "turn",
                    "facing": "front",
                    "atSec": r(min(spec["turn_front_at"], dur - 0.1), 2),
                    "durationSec": 0,
                }
            )
    else:
        x, z = t_place(spec["sx"], fundo) if letter == "t" else (to_ref(spec["sx"], spec["z"]), spec["z"])
        actor.update(x=r(x), z=r(z), size=size)
        if spec["facing"] != "front":
            actor["facing"] = spec["facing"]
        if spec.get("turn_front_at") is not None:
            actions.append(
                {
                    "actor": "capi",
                    "type": "turn",
                    "facing": "front",
                    "atSec": r(min(spec["turn_front_at"], dur - 0.1), 2),
                    "durationSec": 0,
                }
            )

    # Câmera dos planos que não seguem nem fecham: zoom suave para o objeto (ou para a capivara) e pan de
    # ±0,04.
    if framing in ("zoom", "pan") and "follow" not in scene and "camera" not in scene:
        if framing == "zoom":
            z_actor = actor["z"]
            toward = spec["sx"] if spec.get("zoom_on") != "objeto" else spec.get("zoom_x", fundo["target"])
            dx = 0.03 if toward - 0.5 > 0.08 else (-0.03 if toward - 0.5 < -0.08 else 0)
            stop = {"atSec": end, "travelSec": end, "z": r(max(0, z_actor - MIN_DEPTH), 2)}
            if dx:
                stop["x"] = dx
            scene["shots"] = [{"atSec": 0, "z": 0}, stop]
        else:
            direction = spec.get("pan_dir", 1)
            scene["camera"] = {"x": 0}
            scene["shots"] = [
                {"atSec": 0, "x": -PAN * direction},
                {"atSec": end, "travelSec": end, "x": PAN * direction},
            ]

    if spec.get("turn_front_at") is not None and spec["pose"] != "walk":
        t_expr = t_gest = r(min(spec["turn_front_at"] + 0.2, dur - 0.1), 2)  # reage depois de virar
    if spec.get("expression"):
        actor["expressions"] = [{"atSec": t_expr, "expression": spec["expression"]}]
    if spec.get("gesture") and spec["pose"] != "sit" and actor.get("facing", "front") == "front":
        actor["gestures"] = [{"atSec": t_gest, "gesture": spec["gesture"]}]
    if spec.get("look"):
        actor["looks"] = [{"atSec": t_expr, "look": spec["look"]}]
    scene["actors"] = [actor]
    if actions:
        scene["actions"] = actions
    return scene


# Planos que a regra geral não resolve: (ajustes do spec, nota). "sx" é o x na tela com a câmera parada.
AJUSTES: dict[str, tuple[dict, str | None]] = {
    # Entra pela porta de vidro (à direita) e fica de frente, como no teste aprovado.
    "S03-p0": (
        {"pose": "walk", "walk": (0.88, 0.6), "walk_z": (1.1, 1.1), "follow": False, "turn_front_at": 3.8},
        None,
    ),
    "S03-p1": (
        {"sx": 0.6, "z": 1.2, "facing": "right", "zoom_on": "objeto"},
        "empurra a barra: sem ação de empurrar; perfil parado diante da catraca",
    ),
    "S04-p0": ({"look": "right"}, None),
    # Passar pela catraca: anda para ela, ganhando profundidade, com a câmera parada (o fundo é um plano
    # só).
    "S04-p1": ({"walk": (0.48, 0.7), "walk_z": (1.15, 1.45), "follow": False}, None),
    "S40-p0": ({"walk": (0.25, 0.7), "walk_z": (1.1, 1.5), "follow": False}, None),
    "S66-p0": ({"walk": (0.5, 0.7), "walk_z": (1.2, 1.45), "follow": False}, None),
    "S37-p2": ({"look": "right", "zoom_on": "objeto"}, None),
    # R: escolhe a faixa do meio apontando (de x 0,34 o braço chega à faixa azul).
    "S05-p0": (
        {"sx": 0.34, "z": 1.1, "gesture": "point", "expression": "raised"},
        "escolhe a faixa do meio: aponta para ela",
    ),
    "S05-p1": (
        {"pose": "walk", "walk": (0.3, 0.52), "walk_z": (1.1, 1.1)},
        "de saída: anda de perfil um trecho",
    ),
    "S36-p0": ({"sx": 0.3, "look": "right", "zoom_on": "objeto"}, None),
    "S36-p2": ({"sx": 0.37}, None),  # longe do vaso da parede, que viraria chapéu
    "S36-p4": ({"facing": "left", "sx": 0.6}, None),
    # Apontar para a esquerda não existe (o gesto só aponta para a direita de quem vê): perfil virado
    # para o alvo.
    "S52-p0": (
        {"facing": "left", "gesture": None, "sx": 0.38},
        "aponta o calendário (à esquerda): perfil virado para ele, sem o gesto",
    ),
    "S53-p0": ({"look": "left", "zoom_on": "objeto", "sx": 0.36}, None),
    "S53-p1": ({"facing": "left", "sx": 0.46}, None),
    "S64-p0": ({"facing": "left", "sx": 0.32}, "marca o calendário: perfil virado para ele, alegre"),
    "S64-p1": (
        {"facing": "left", "gesture": None, "sx": 0.4, "zoom_on": "objeto"},
        "aponta o fim do mês (à esquerda): perfil virado para o calendário, sem o gesto",
    ),
    "S64-p2": ({"facing": "left", "sx": 0.5}, None),
    "S69-p0": (
        {"facing": "left", "gesture": None, "sx": 0.64},
        "aponta o lago (à esquerda): perfil virado para o lago, alegre, sem o gesto",
    ),
    "S70-p1": ({"sx": 0.64, "zoom_on": "objeto"}, None),
    # De costas: perfil virado para a recepção; no plano seguinte vira de frente.
    "S65-p0": ({"facing": "left", "sx": 0.56}, "de costas na porta: perfil virado para dentro"),
    "S65-p1": ({"facing": "left", "sx": 0.56, "turn_front_at": 0.5}, None),
    # Sai com a bolsa: anda para o fundo, à direita, ganhando profundidade (sem bolsa nem costas).
    "S48-p0": (
        {"pose": "walk", "walk": (0.45, 0.68), "walk_z": (1.05, 1.5), "follow": False},
        "de costas sai com a bolsa: anda de perfil para o fundo, sem bolsa",
    ),
    "S43-p1": ({"facing": "left"}, None),
    "S33-p1": ({"sx": 0.56, "facing": "left"}, None),
    # Fachada T: anda pela calçada diagonal (a profundidade acompanha a calçada), câmera parada ou em
    # pan.
    "S06-p0": ({"walk": (0.3, 0.5)}, None),
    "S06-p2": ({"walk": (0.42, 0.56), "pan_dir": 1}, None),
    "S50-p0": ({"walk": (0.62, 0.42)}, None),
    "S50-p1": ({"sx": 0.5, "facing": "right", "zoom_on": "objeto"}, None),
    # Quarto M: em pé ao lado do tênis; calça o tênis sentada de perfil num banco perto dele.
    "S23-p1": ({"pose": "sit", "zoom_on": "objeto"}, None),
    "S28-p0": ({"sx": 0.62, "look": "right", "zoom_on": "objeto"}, None),
    "S28-p1": (
        {"seat": "cama-tenis", "facing": "right"},
        "calça o tênis: sentada de perfil na beirada da cama",
    ),
    "S01-p1": ({"look": "right"}, None),
    "S02-p1": ({"sx": 0.5}, None),
    "S11-p0": ({"zoom_on": "objeto"}, None),
    "S12-p0": ({"pan_dir": 1}, None),
    "S13-p0": ({"pan_dir": 1}, None),
    "S41-p3": ({"sx": 0.25, "facing": "right", "zoom_on": "objeto", "zoom_x": 0.47}, None),
    "S41-p4": ({"sx": 0.6, "pan_dir": -1}, None),
    "S34-p0": ({"sx": 0.42, "look": "right", "zoom_on": "objeto"}, None),
    "S60-p2": ({"pan_dir": 1}, None),
}


def main() -> None:
    manifest = ScenesManifest.model_validate_json((EPISODE / "scenes.json").read_text(encoding="utf-8"))
    public = HERE / "public/fundos"
    public.mkdir(parents=True, exist_ok=True)
    for letter, fundo in FUNDOS.items():
        target = public / f"{letter}.png"
        if not target.exists():
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    str(FUNDOS_DIR / fundo["file"]),
                    "-pix_fmt",
                    "rgb24",
                    str(target),
                ],
                check=True,
            )

    director = Director()
    scenes, cumulative_ms, previous_s, total_ms = [], 0, 0.0, 0
    for scene in manifest.scenes:
        wavs = sorted((EPISODE / "voice").glob(f"{scene.id}-azure_speech-*.wav"))
        if len(wavs) != 1:
            raise SystemExit(f"{scene.id}: esperava um WAV azure_speech, achei {len(wavs)}")
        seconds = float(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wavs[0])]
            )
        )
        bounds = shot_bounds(scene.narration, scene.shots, round(seconds * 1000))
        for index, (shot, (_, duration_ms)) in enumerate(zip(scene.shots, bounds, strict=True)):
            if shot.kind not in ("photo", "broll") or not re.match(r"Cenário [A-T]\b", shot.search_query):
                continue
            key = f"{scene.id}-p{index}"
            sid = key.lower()  # o schema do motion-video só aceita id em minúsculas
            cumulative_ms += duration_ms
            total_ms += duration_ms
            now_s = round(cumulative_ms / 1000, 2)
            dur = round(now_s - previous_s, 2)
            previous_s = now_s
            spec = parse(shot.search_query)
            spec["scene"] = scene.id
            if spec["letter"] == "n" and spec["framing"] != "close":
                spec["pose"] = "sit"  # a sala é a cena do sofá: sentada em todos os planos abertos
            changes, note = AJUSTES.get(key, ({}, None))
            spec = director.place({**spec, **{k: v for k, v in changes.items() if k in ("pose",)}})
            spec.update(changes)
            if spec.get("gesture") is None:
                spec.pop("gesture", None)
            notes = ([note] if note else []) + spec.pop("notes", [])
            if notes:
                NOTES[f"{sid} ({shot.search_query})"] = "; ".join(notes)
            director.remember(spec)
            scenes.append(build(spec, sid, dur))

    content = {
        "version": 2,
        "format": "landscape",
        "fps": 30,
        "style": "editorial",
        "assets": {letter: {"kind": "image", "path": f"fundos/{letter}.png"} for letter in sorted(FUNDOS)},
        "scenes": scenes,
    }
    (HERE / "content.json").write_text(
        json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    total_s = round(sum(s["durationSec"] for s in scenes), 2)
    frames = sum(round(s["durationSec"] * 30) for s in scenes)
    print(
        f"{len(scenes)} cenas cast; soma das durações {total_s:.2f} s;"
        f" soma dos planos photo {total_ms / 1000:.3f} s;"
        f" {frames} quadros a 30 fps"
    )
    for key, note in NOTES.items():
        print(f"- {key}: {note}")


if __name__ == "__main__":
    main()
