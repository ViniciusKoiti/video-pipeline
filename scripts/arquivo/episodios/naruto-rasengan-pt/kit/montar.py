"""Monta o content.json do Short do Rasengan (motion-video, cena pixel_stage, 9:16 em grade 180 x 320).

Uso, da raiz do auto-play:  python3 -I data/episodes/naruto-rasengan-pt/kit/montar.py
Os tempos de cada cena saem da voz (v2, com o gancho em pergunta); `vp short tempos` estica cada uma até a fala
caber (content.voz.json). Os segundos dos eventos dentro da cena seguem a fala, frase a frase.
As mãos: na pose reach a palma fica 60 colunas à direita da borda do mapa e 52 linhas abaixo do topo
(Naruto); a coluna da cena (`x`) é o centro da cabeça (reach 26, cup 32, stand 30, kneel 46 no mapa).
Movimento (v2): tremor de esforço (a coluna alterna ±1 a cada 0,1 s), zoom de impacto, fumaça nos estouros e
troca de pose mais rápida.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FEET = 300  # chão do Naruto
FEET_J = 292  # o Jiraiya um pouco atrás
DUR = {"gancho": 6.6, "aposta": 4.5, "tecnica": 4.2, "etapa1": 10.6, "etapa2": 9.1, "etapa3": 7.7,
       "trava": 7.2, "clone": 9.3, "kabuto": 8.7, "fecho": 5.9}


def ground(**kw):
    return {"kind": "training_ground", **kw}


def marks(*steps):
    """Junta listas de marcas de pose em ordem de tempo."""
    return sorted([m for s in steps for m in s], key=lambda m: m["atSec"])


def hold(pose, x, at, flip=None):
    m = {"atSec": round(at, 2), "pose": pose, "x": x}
    if flip is not None:
        m["flip"] = flip
    return [m]


def tremble(pose, x, start, end, amp=1, step=0.1, flip=None):
    """Tremor de esforço: a coluna alterna x±amp a cada `step`, e volta a x no fim."""
    out, t, k = [], start, 0
    while t < end - 1e-6:
        out += hold(pose, x + (amp if k % 2 else -amp), t, flip)
        t += step
        k += 1
    return out + hold(pose, x, end, flip)


def naruto(poses, id_="naruto", feet=FEET, **kw):
    return {"kind": "actor", "id": id_, "assetId": "naruto", "feetY": feet, "poses": poses, **kw}


def jiraiya(poses, **kw):
    return {"kind": "actor", "id": "jiraiya", "assetId": "jiraiya", "feetY": FEET_J, "poses": poses, **kw}


def palm(x):
    """Centro do objeto sobre a palma do Naruto em reach, com o centro da cabeça na coluna x."""
    left, top = x - 26, FEET - 156
    return left + 60, top + 52


def label(text, at, y=26):
    return {"kind": "text", "x": 90, "y": y, "align": "center", "scale": 2, "atSec": at, "items": [{"text": text}]}


def zoom(*shots):
    """Câmera: (segundo, zoom, foco) — zoom inteiro, em degraus."""
    return [{"atSec": a, "zoom": z, **({"focus": f} if f else {})} for a, z, f in shots]


def scene(id_, layers, palette="sun", **kw):
    return {"id": id_, "type": "pixel_stage", "durationSec": DUR[id_], "grid": [180, 320],
            "palettes": [{"atSec": 0, "palette": palette}], "layers": layers, **kw}


px, py = palm(60)
R = 9
scenes = [
    # "Você sabia que o Rasengan quase não saiu?" (0–2,6) "O Naruto travou na última etapa…" (2,8–6,4)
    scene("gancho", [
        ground(),
        naruto(marks(tremble("cup", 90, 0, 2.1), hold("kneel", 90, 2.6))),
        {"kind": "chakra_sphere", "id": "esfera", "x": 96, "y": 210, "radius": 10,
         "states": [{"atSec": 0, "state": "unstable"}, {"atSec": 2.1, "state": "burst"}]},
        {"kind": "smoke", "x": 96, "y": 214, "size": 40, "atSec": 2.1},
        {"kind": "text", "x": 90, "y": 18, "align": "center", "scale": 2, "items": [{"text": "O RASENGAN"}, {"text": "QUASE NÃO"}, {"text": "SAIU?"}]},
    ], camera=zoom((0, 1, None), (1.2, 2, "esfera"), (2.1, 1, None), (3.8, 2, "naruto.rosto"))),
    # "A Tsunade tinha apostado o colar dela que ele não aprendia em uma semana."
    scene("aposta", [
        ground(),
        naruto(hold("stand", 80, 0)),
        {"kind": "prop", "what": "necklace", "x": 146, "y": 40, "scale": 4, "atSec": 0.8,
         "moves": [{"atSec": 0.8, "x": 146, "y": 214}, {"atSec": 1.6, "x": 149, "y": 214}, {"atSec": 1.9, "x": 143, "y": 214}, {"atSec": 2.2, "x": 146, "y": 214}]},
        label("1 SEMANA", 3.0),
    ], camera=zoom((0, 1, None), (3.0, 2, "naruto.rosto"))),
    # "É chakra girando pra todo lado, preso numa esfera na palma da mão."
    scene("tecnica", [
        ground(),
        naruto(tremble("cup", 90, 0, DUR["tecnica"], step=0.2)),
        {"kind": "chakra_sphere", "id": "esfera", "x": 96, "y": 210, "radius": 11,
         "states": [{"atSec": 0.1, "state": "spin"}, {"atSec": 2.2, "state": "compressed"}]},
    ], camera=zoom((0, 1, None), (0.5, 2, "esfera"), (2.2, 3, "esfera"))),
    # "O Jiraiya dividiu o treino em três etapas." (0–2,7) "Primeira: um balão de água." (2,9–4,8)
    # "Girar a água até ele estourar!" (5,0–7,3) "Isso é a rotação." (7,8–10,3)
    scene("etapa1", [
        ground(),
        jiraiya(marks(hold("point", 142, 0, True), hold("stand", 142, 3.0, True), hold("laugh", 142, 8.0, True))),
        naruto(marks(hold("stand", 60, 0), hold("reach", 60, 2.9), tremble("reach", 60, 5.0, 7.2))),
        {"kind": "held_prop", "id": "balao", "what": "water", "x": px, "y": py - R - 1, "radius": R, "atSec": 2.9,
         "events": [{"atSec": 5.0, "event": "shake"}, {"atSec": 5.8, "event": "bulge"}, {"atSec": 7.2, "event": "pop"}]},
        {"kind": "smoke", "x": px, "y": py - R, "size": 24, "atSec": 7.2},
        label("1. ROTAÇÃO", 7.8),
    ], camera=zoom((0, 1, None), (5.6, 2, "balao"), (7.6, 1, None))),
    # "Segunda: uma bola de borracha, maciça e muito mais dura." (0–4,3) "Aqui é força: chakra… num ponto só." (4,5–8,9)
    scene("etapa2", [
        ground(),
        naruto(marks(hold("reach", 60, 0), tremble("reach", 60, 4.5, 7.6))),
        {"kind": "held_prop", "id": "bola", "what": "rubber", "x": px, "y": py - R - 1, "radius": R, "atSec": 0.6,
         "events": [{"atSec": 4.5, "event": "shake"}, {"atSec": 5.8, "event": "bulge"}, {"atSec": 7.6, "event": "pop"}]},
        {"kind": "smoke", "x": px, "y": py - R, "size": 24, "atSec": 7.6},
        label("2. FORÇA", 4.6),
    ], camera=zoom((0, 1, None), (5.6, 2, "bola"), (7.9, 1, None))),
    # "E a terceira era a pior." (0–2,0) "Num balão de ar, juntar rotação e força, sem o balão nem se mexer." (2,2–7,4)
    scene("etapa3", [
        ground(),
        naruto(marks(hold("stand", 60, 0), hold("reach", 60, 2.2), tremble("reach", 60, 4.0, DUR["etapa3"]))),
        {"kind": "held_prop", "id": "ar", "what": "air", "x": px, "y": py - 11, "radius": 10, "atSec": 2.2,
         "events": [{"atSec": 5.6, "event": "shake"}]},
        {"kind": "chakra_sphere", "x": px, "y": py - 11, "radius": 5, "atSec": 4.0, "states": [{"atSec": 4.0, "state": "unstable"}]},
        label("3. FORMA", 0.3),
    ], camera=zoom((0, 2, "naruto.rosto"), (2.2, 1, None), (5.6, 2, "ar"))),
    # "Com uma mão só, a forma escapava." (0–3,0) "E a semana acabando." (3,6–6,9)
    scene("trava", [
        ground(),
        naruto(marks(tremble("reach", 70, 0, 2.6), hold("kneel", 90, 3.0))),
        {"kind": "chakra_sphere", "x": 104, "y": 186, "radius": 7, "offAtSec": 3.0,
         "states": [{"atSec": 0, "state": "unstable"}, {"atSec": 2.6, "state": "burst"}]},
        {"kind": "smoke", "x": 104, "y": 188, "size": 30, "atSec": 2.6},
    ], palette="dawn", camera=zoom((0, 1, None), (4.0, 2, "naruto.rosto"))),
    # "Até que ele teve a ideia:" (0–1,8) "um clone das sombras!" (1,9–3,6) "O clone segurava a forma…" (3,8–8,7)
    scene("clone", [
        ground(),
        naruto(marks(hold("kneel", 70, 0), hold("stand", 40, 1.0), hold("reach", 40, 3.6), tremble("reach", 40, 4.0, 7.4))),
        {"kind": "smoke", "x": 124, "y": 220, "size": 56, "atSec": 2.0},
        naruto(marks(hold("reach", 118, 0, True), tremble("reach", 118, 4.0, 7.4, flip=True)), id_="clone", atSec=2.3),
        {"kind": "chakra_sphere", "id": "esfera", "x": 78, "y": 186, "radius": 9, "atSec": 4.0,
         "states": [{"atSec": 4.0, "state": "unstable"}, {"atSec": 5.6, "state": "spin"}, {"atSec": 7.4, "state": "compressed"}]},
    ], palette="dawn", camera=zoom((0, 1, None), (7.4, 2, "esfera"))),
    # "E saiu o primeiro Rasengan" (0–2,2) "em cima do Kabuto, na frente da Tsunade." (2,4–5,6) "O colar ficou com ele." (5,8–8,6)
    scene("kabuto", [
        ground(),
        naruto(marks(tremble("reach", 40, 0, 1.6), hold("stand", 90, 3.0))),
        {"kind": "chakra_sphere", "id": "esfera", "x": 78, "y": 186, "radius": 11, "offAtSec": 3.0,
         "states": [{"atSec": 0, "state": "compressed"}, {"atSec": 2.0, "state": "burst"}],
         "moves": [{"atSec": 1.6, "x": 160, "y": 186}]},
        {"kind": "smoke", "x": 162, "y": 190, "size": 44, "atSec": 2.0},
        {"kind": "prop", "what": "necklace", "x": 90, "y": 60, "scale": 2, "atSec": 5.8,
         "moves": [{"atSec": 5.8, "x": 90, "y": 188}]},
    ], camera=zoom((0, 2, "esfera"), (1.6, 1, None), (6.4, 2, "naruto.rosto"))),
    # "Segue o canal pra ver como funcionam as outras técnicas de Naruto."
    scene("fecho", [
        ground(),
        naruto(marks(hold("stand", 52, 0), hold("cup", 52, 2.4))),
        jiraiya(marks(hold("laugh", 132, 0), hold("stand", 132, 1.4), hold("laugh", 132, 3.2))),
        {"kind": "chakra_sphere", "x": 58, "y": 210, "radius": 8, "atSec": 2.6, "states": [{"atSec": 2.6, "state": "spin"}]},
        {"kind": "text", "x": 90, "y": 26, "align": "center", "scale": 2, "atSec": 0.3, "items": [{"text": "SEGUE O"}, {"text": "CANAL"}]},
    ]),
]

content = {
    "version": 2, "format": "vertical", "fps": 30, "style": "pixel-art", "safeArea": "shorts",
    "assets": {
        "naruto": {"kind": "pixel_actor", "path": "pixel/naruto/poses.json"},
        "jiraiya": {"kind": "pixel_actor", "path": "pixel/jiraiya/poses.json"},
    },
    "scenes": scenes,
}
(HERE / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("content.json:", len(scenes), "cenas,", round(sum(DUR.values()), 1), "s")
