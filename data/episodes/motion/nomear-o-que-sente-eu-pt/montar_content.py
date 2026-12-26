"""Gera o JSON do motion-video (`content.pt.json`) do Short, uma cena de palco por fala, no tempo da voz.

    .venv/bin/python data/episodes/motion/nomear-o-que-sente-eu-pt/montar_content.py

Lê `saida/<versão>/tempos-final.json` (escrito pelo `vp short ritmo`; versão padrão `v1`): cada cena dura do
meio do silêncio antes da fala dela ao meio do silêncio seguinte, e gesto, expressão, luz e etiqueta entram na
palavra que os pede. O quarto, a Ana e a luz são os mesmos em todas as cenas; o que muda é a névoa, o
enquadramento, o gesto e a etiqueta do termo. Etiquetas dentro da área segura `vertical` e fora da faixa da
legenda queimada (`montar_final.py`).
As peças `bedroom-*`, `fog*` e `soft-shadow`, o traço `soft` e `light.form` só existem no worktree
`~/projetos/motion-kit-quarto` do kit.
"""

import json
import re
import sys
from collections.abc import Callable
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CAUDA = 0.4  # imagem depois da última palavra (forma do Short, item 9)
FPS = 30
Palavra = Callable[..., float]
QUENTE, FRIO = "#f0b26a", "#8aa2c6"
# Onde fica o centro de cada peça, medido do chão, como fração da altura dela (das caixas em `sets/fog.ts`).
CENTRO = {
    "fog": 0.76,
    "fog-small": 0.78,
    "fog-far": 0.70,
    "fog-near": 0.34,
    "fog-wisp": 0.67,
    "fog-veil": 0.70,
}
CENTRO |= {"fog-shade": 0.75, "soft-shadow": 0.0}


def chao(z: float) -> float:
    """A linha do chão, em px do quadro de 1920, na profundidade z (floorY 0,86 e horizonte 0,5)."""
    return (0.5 + 0.36 / z) * 1920


def peca(
    nome: str, kind: str, x: float, y: float, tam: float, z: float, **extra: object
) -> dict[str, object]:
    """Uma peça flutuante: centro em (x, y px) e altura `tam` px, com a câmera em repouso."""
    sobe = (chao(z) - y) - CENTRO[kind] * tam
    item: dict[str, object] = {"id": nome, "kind": kind, "x": x, "z": z, "height": round(tam * z / 1080, 3)}
    if sobe > 1:
        item["lift"] = round(sobe * z / 1080, 3)
    return item | extra


def vai(x: float, seg: float, fase: float = 0.0, y: float = 0.012) -> dict[str, object]:
    return {"sway": {"x": x, "y": y, "periodSec": seg, "phase": fase}}


QUARTO = [
    {"id": "parede", "kind": "bedroom-wall", "x": 0.5, "z": 1.4, "height": 2.0},
    {"id": "luz", "kind": "bedroom-light", "x": 0.3, "z": 1.395, "height": 1.6},
    {"id": "janela", "kind": "bedroom-window", "x": 0.74, "z": 1.39, "height": 1.6},
    {"id": "luminaria", "kind": "bedroom-lamp", "x": 0.26, "z": 1.38, "height": 1.9},
    {"id": "planta", "kind": "bedroom-plant", "x": 0.93, "z": 1.36, "height": 0.5},
    {"id": "cama", "kind": "bedroom-bed", "x": 0.42, "z": 1.3, "height": 0.455},
    {"id": "tapete", "kind": "bedroom-rug", "x": 0.5, "z": 1.12, "height": 0.166},
    {"id": "sombra-cama", "kind": "soft-shadow", "x": 0.42, "z": 1.301, "height": 0.229},
    {"id": "sombra-planta", "kind": "soft-shadow", "x": 0.93, "z": 1.361, "height": 0.063},
    {"id": "sombra-pes", "kind": "soft-shadow", "x": 0.5, "z": 1.3, "height": 0.041},
]
# A CLAREZA de cada cena, de 0 (o gancho, turvo) a 1 (a lição): a imagem só clareia, degrau a degrau.
# Cada termo nomeado leva a luz ao nível da cena seguinte, que começa onde a anterior terminou.
CLAREZA = {
    "gancho": 0.0,
    "interocepcao": 0.15,
    "rotulacao": 0.35,
    "granularidade": 0.55,
    "reavaliacao": 0.72,
    "conta": 0.88,
    "licao": 1.0,
    "pergunta": 1.0,
}


def longe(k: float) -> list[dict[str, object]]:
    """A névoa de longe encolhe com a clareza e some na lição."""
    if k >= 1:
        return []
    return [
        peca("nevoa-longe", "fog-far", 0.36, 1020, round(636 * (1 - 0.8 * k)), 1.37, **vai(0.02, 14, y=0))
    ]


LONGE = longe(0.0)[0]
PERTO = [
    peca("nevoa-perto-esq", "fog-near", -0.02, 1400, 500, 1.1, layer=2, **vai(0.08, 5, y=0.02)),
    peca("nevoa-perto-dir", "fog-near", 1.1, 1410, 520, 1.05, layer=2, **vai(0.07, 5.5, 0.5, y=0.02)),
]


def luz(
    tinta: str, forca: float, dim: float = 0.0, deixas: list[dict[str, object]] | None = None
) -> dict[str, object]:
    base: dict[str, object] = {"tint": tinta, "strength": forca, "dim": dim, "shadow": 0.45, "direction": 0.6}
    return base | {"form": 0.42} | ({"cues": deixas} if deixas else {})


def deixa(seg: float, tinta: str, forca: float, dim: float, dura: float = 1.2) -> dict[str, object]:
    return {"atSec": round(seg, 2), "durationSec": dura, "tint": tinta, "strength": forca, "dim": dim}


def tom(k: float) -> tuple[str, float, float]:
    """Tinta, força e escurecimento da luz num nível de clareza: frio e baixo no começo, quente no fim."""
    if k >= 0.85:
        return QUENTE, 0.26, 0.0
    return FRIO, round(0.45 - 0.22 * k / 0.85, 3), round(0.2 * (1 - k / 0.85), 3)


def clareia(k: float, seg: float, prox: float) -> dict[str, object]:
    """A luz da cena no nível `k`, que passa ao nível `prox` em `seg` (quando o termo é dito)."""
    tinta, forca, dim = tom(k)
    return luz(tinta, forca, dim, deixas=[deixa(seg, *tom(prox), dura=1.6)])


def ana(**direcao: object) -> dict[str, object]:
    return {
        "id": "ana",
        "character": "ana",
        "x": 0.5,
        "z": 1.3,
        "size": 0.68,
        "extras": [],
        "line": "soft",
    } | direcao


def em(dur: float, *pares: tuple[float, str], chave: str) -> list[dict[str, object]]:
    """Deixas de gesto, expressão ou olhar, cada uma numa fração da cena."""
    return [{"atSec": round(dur * f, 2), chave: valor} for f, valor in pares]


def nas(*pares: tuple[float, str], chave: str) -> list[dict[str, object]]:
    """Deixas em segundos da cena (o instante de uma palavra), em ordem."""
    return [{"atSec": round(max(seg, 0.0), 2), chave: valor} for seg, valor in sorted(pares)]


def cena(nome: str, dur: float, nevoa: list[dict[str, object]], **campos: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": nome,
        "type": "cast",
        "durationSec": round(dur, 2),
        "floorY": 0.86,
        "camera": {"horizon": 0.5},
        "floor": {"fill": "#b98c66", "guides": 0},
        "props": QUARTO + nevoa,
        "actions": [{"actor": "ana", "type": "sit", "target": "cama", "atSec": 0, "durationSec": 0}],
    }
    if nome != "gancho":
        base["transition"] = {"type": "dissolve"}
    return base | campos


def mira(seg: float, parte: float, largura: float, viagem: float | None = None) -> dict[str, object]:
    alvo: dict[str, object] = {"atSec": round(seg, 2), "on": "ana", "part": parte, "width": largura}
    return alvo | ({"travelSec": round(viagem, 2)} if viagem else {})


def camera(dur: float, de: float, ate: float, x0: float = 0.0, x1: float = 0.0) -> list[dict[str, object]]:
    """Avanço (z) e deslocamento lateral (x) contínuos durante a cena: é o que separa as camadas."""
    return [
        {"atSec": 0, "travelSec": 0, "z": de, "x": x0},
        {"atSec": round(dur - 0.05, 2), "travelSec": round(dur - 0.05, 2), "z": ate, "x": x1},
    ]


def etiqueta(
    nome: str, cena_id: str, de: float, ate: float, linhas: list[str], lugar: object = "top"
) -> dict[str, object]:
    return {
        "id": nome,
        "type": "title",
        "place": lugar,
        "lines": linhas,
        "show": {
            "from": {"scene": cena_id, "atSec": round(de, 2)},
            "to": {"scene": cena_id, "atSec": round(ate, 2)},
        },
    }


def termo(
    nome: str, cena_id: str, de: float, ate_cena: str, ate: float, linhas: list[str]
) -> dict[str, object]:
    """O nome do degrau, no alto: entra quando é dito e fica até o começo da cena seguinte, para ler."""
    item = etiqueta(nome, cena_id, de, de, linhas)
    item["show"]["to"] = {"scene": ate_cena, "atSec": round(ate, 2)}  # type: ignore[index]
    return item


def montar(d: dict[str, float], q: Palavra) -> dict[str, object]:
    g, i, r, gr, re, c, li, p = (
        d[k]
        for k in (
            "gancho",
            "interocepcao",
            "rotulacao",
            "granularidade",
            "reavaliacao",
            "conta",
            "licao",
            "pergunta",
        )
    )
    cansaco, decepcao, solidao = (q("granularidade", w) for w in ("cansaço", "decepção", "solidão"))
    termo3 = q("granularidade", "granularidade")
    chega = {
        "periodSec": round(g * 6.5, 1),  # no fim do gancho o véu ainda não cobriu o rosto todo
        "phase": 0.25,
    }  # o véu sai de um lado e chega ao rosto no fim do gancho
    cenas = [
        cena(
            "gancho",
            g,
            [
                LONGE,
                peca("sombra-nevoa-parede", "soft-shadow", 0.41, 1120, 76, 1.393, **vai(0.25, 9, 0.2, y=0)),
                peca("sombra-nevoa-tapete", "soft-shadow", 0.47, 1505, 84, 1.119),
                peca("nevoa", "fog", 0.5, 1080, 542, 1.31, **vai(0.035, 9, 0.2)),
                peca("nevoa-ombro", "fog-small", 0.415, 1224, 354, 1.28, layer=2, **vai(0.05, 7, 0.6)),
                peca("nevoa-fio", "fog-wisp", 0.5, 1290, 320, 1.27, layer=2, **vai(0.09, 6, 0.4)),
                peca(
                    "nevoa-veu",
                    "fog-veil",
                    0.5,
                    1150,
                    506,
                    1.27,
                    layer=2,
                    sway={"x": 0.6, "y": 0.01, **chega},
                ),
                peca("nevoa-sombra", "fog-shade", 0.5, 1110, 352, 1.27, layer=2, sway={"x": 0.86, **chega}),
                *PERTO,
            ],
            light=luz(QUENTE, 0.26, deixas=[deixa(q("gancho", "tô"), FRIO, 0.45, 0.2)]),
            actors=[
                ana(
                    gestures=nas(
                        (q("gancho", "perguntam") - 0.5, "phone"),
                        (q("gancho", "perguntam"), "phoneBuzz"),
                        (q("gancho", "estou"), "phone"),
                        (q("gancho", "não"), "rest"),
                        chave="gesture",
                    ),
                    expressions=nas((0.0, "neutral"), (q("gancho", "tô"), "sad"), chave="expression"),
                )
            ],
            shots=camera(g, 0.0, 0.3),
            framings=[
                {"atSec": 0, "x": 0.5, "y": 0.6, "width": 0.86},
                mira(g * 0.34, 0.42, 0.56),
                mira(g * 0.68, 0.37, 0.4),  # rosto acima da faixa da legenda
            ],
        ),
        cena(
            "interocepcao",
            i,
            [
                *longe(CLAREZA["interocepcao"]),
                peca("aperto", "fog", 0.5, 1262, 300, 1.28, layer=2, **vai(0.03, 3.2, y=0.03)),
                peca("peso-esq", "fog-small", 0.452, 1188, 230, 1.275, layer=2, **vai(0.04, 5, 0.3)),
                peca("peso-dir", "fog-small", 0.548, 1188, 230, 1.275, layer=2, **vai(0.04, 5, 0.8)),
            ],
            light=clareia(CLAREZA["interocepcao"], q("interocepcao", "interocepção"), CLAREZA["rotulacao"]),
            actors=[
                ana(
                    gestures=nas((q("interocepcao", "aperto"), "cross"), chave="gesture"),
                    expressions=nas(
                        (0.0, "sad"), (q("interocepcao", "aperto"), "worried"), chave="expression"
                    ),
                )
            ],
            shots=camera(i, 0.26, 0.34),
            framings=[mira(0, 0.42, 0.58), mira(i * 0.5, 0.4, 0.44, viagem=i * 0.42)],
        ),
        cena(
            "rotulacao",
            r,
            [
                *longe(CLAREZA["rotulacao"]),
                peca("aperto", "fog", 0.34, 1115, 300, 1.28, layer=2, **vai(0.03, 6, 0.1)),
                peca("nevoa-fio", "fog-wisp", 0.5, 1300, 300, 1.27, layer=2, **vai(0.08, 6, 0.4)),
            ],
            light=clareia(CLAREZA["rotulacao"], q("rotulacao", "rotulação"), CLAREZA["granularidade"]),
            actors=[
                ana(
                    gestures=nas(
                        (q("rotulacao", "digo"), "open"), (q("rotulacao", "isso"), "rest"), chave="gesture"
                    ),
                    expressions=nas((0.0, "furrow"), (q("rotulacao", "triste"), "sad"), chave="expression"),
                    looks=nas(
                        (q("rotulacao", "aperto"), "left"), (q("rotulacao", "então"), "front"), chave="look"
                    ),
                )
            ],
            shots=camera(r, 0.3, 0.26, x1=-0.04),
            # TRISTE entra com o rosto triste de perto
            framings=[mira(0, 0.44, 0.62), mira(q("rotulacao", "estou") - 0.5, 0.34, 0.48, viagem=0.5)],
        ),
        cena(
            "granularidade",
            gr,
            [
                *longe(CLAREZA["granularidade"]),
                peca("cansaco", "fog-small", 0.19, 1175, 380, 1.29, **vai(0.04, 6)),
                peca("decepcao", "fog-small", 0.81, 1150, 380, 1.29, layer=2, **vai(0.04, 6.5, 0.4)),
                peca("solidao", "fog-small", 0.68, 1250, 340, 1.2, layer=2, **vai(0.05, 7, 0.7)),
            ],
            light=clareia(CLAREZA["granularidade"], termo3, CLAREZA["reavaliacao"]),
            actors=[
                ana(
                    gestures=nas(
                        (q("granularidade", "separo"), "shrug"),
                        (cansaco, "rest"),
                        (solidao, "cross"),
                        (termo3, "think"),
                        chave="gesture",
                    ),
                    # cada nome entra com o rosto dele: cansada, decepcionada, solitária
                    expressions=nas(
                        (0.0, "sad"),
                        (cansaco, "tired"),
                        (decepcao, "disappointed"),
                        (solidao, "lonely"),
                        (termo3, "raised"),
                        chave="expression",
                    ),
                    looks=nas((cansaco, "left"), (decepcao, "right"), (solidao, "front"), chave="look"),
                )
            ],
            shots=camera(gr, 0.22, 0.16),
            framings=[
                {"atSec": 0, "x": 0.5, "y": 0.5, "width": 0.8},
                mira(cansaco - 0.5, 0.34, 0.46, viagem=0.4),  # o rosto entre as etiquetas dos cantos
                {"atSec": round(termo3 - 0.2, 2), "x": 0.5, "y": 0.5, "width": 0.8, "travelSec": 0.5},
            ],
        ),
        cena(
            "reavaliacao",
            re,
            [
                *longe(CLAREZA["reavaliacao"]),
                peca("resto", "fog-small", 0.7, 1120, 260, 1.32, **vai(0.05, 7, 0.2)),
            ],
            light=clareia(CLAREZA["reavaliacao"], q("reavaliacao", "então"), CLAREZA["conta"]),
            actors=[
                ana(
                    gestures=nas(
                        (q("reavaliacao", "olho"), "think"),
                        (q("reavaliacao", "isso"), "rest"),
                        chave="gesture",
                    ),
                    expressions=nas(
                        (0.0, "sad"),
                        (q("reavaliacao", "então"), "neutral"),
                        (q("reavaliacao", "reavaliação"), "raised"),
                        chave="expression",
                    ),
                    looks=nas(
                        (q("reavaliacao", "outro"), "right"),
                        (q("reavaliacao", "isso"), "front"),
                        chave="look",
                    ),
                )
            ],
            shots=camera(re, 0.24, 0.3, x0=-0.05, x1=0.05),
            framings=[{"atSec": 0, "x": 0.5, "y": 0.6, "width": 0.62}],  # quadro preso à cena
        ),
        cena(
            "conta",
            c,
            [
                *longe(CLAREZA["conta"]),
                peca("resto", "fog-small", 0.72, 1100, 150, 1.33, **vai(0.05, 7, 0.2)),
            ],
            light=luz(QUENTE, 0.26),
            actors=[ana(expressions=em(c, (0.0, "neutral"), chave="expression"))],
            shots=camera(c, 0.1, 0.0),
            framings=[{"atSec": 0, "x": 0.5, "y": 0.6, "width": 0.86}],
        ),
        cena(
            "licao",
            li,
            longe(CLAREZA["licao"]),
            light=luz(QUENTE, 0.26),
            actors=[
                ana(
                    expressions=em(li, (0.0, "neutral"), chave="expression"),
                    gestures=nas((q("licao", "tô", 1), "open"), chave="gesture"),
                )
            ],
            shots=camera(li, 0.2, 0.26),
            framings=[mira(0, 0.36, 0.5)],
        ),
        cena(
            "pergunta",
            p,
            longe(CLAREZA["pergunta"]),
            light=luz(QUENTE, 0.26),
            actors=[
                ana(
                    expressions=em(p, (0.0, "raised"), chave="expression"),
                    looks=em(p, (0.0, "front"), chave="look"),
                )
            ],
            shots=camera(p, 0.26, 0.32),
            framings=[mira(0, 0.39, 0.44)],
        ),
    ]
    camadas = [
        termo(
            "termo-1",
            "interocepcao",
            q("interocepcao", "interocepção"),
            "rotulacao",
            q("rotulacao", "aperto"),
            ["1 · INTEROCEPÇÃO"],
        ),
        # Os nomes dos sentimentos ficam ao lado do rosto da Ana, acima da faixa da legenda queimada; os do
        # alto saem antes de o termo entrar.
        etiqueta(
            "nome-triste",
            "rotulacao",
            q("rotulacao", "triste"),
            r - 0.1,
            ["TRISTE"],
            [{"at": 0, "slot": "center-left", "scale": 0.82}],  # menor, para não encostar no cabelo
        ),
        termo(
            "termo-2",
            "rotulacao",
            q("rotulacao", "rotulação"),
            "granularidade",
            q("granularidade", "então"),
            ["2 · ROTULAÇÃO", "DE EMOÇÕES"],
        ),
        *(
            # dois nomes no alto e o terceiro empilhado embaixo do segundo; saem antes de o termo entrar
            etiqueta(nome, "granularidade", de, termo3 - 0.15, [texto], lugar)
            for nome, de, texto, lugar in (
                ("nome-cansaco", cansaco, "CANSAÇO", "top-left"),
                ("nome-decepcao", decepcao, "DECEPÇÃO", "top-right"),
                ("nome-solidao", solidao, "SOLIDÃO", "top-right"),
            )
        ),
        termo(
            "termo-3",
            "granularidade",
            termo3,
            "reavaliacao",
            q("reavaliacao", "então"),
            ["3 · GRANULARIDADE", "EMOCIONAL"],
        ),
        termo(
            "termo-4",
            "reavaliacao",
            q("reavaliacao", "reavaliação"),
            "conta",
            c * 0.5,
            ["4 · REAVALIAÇÃO", "COGNITIVA"],
        ),
        etiqueta(
            "licao", "licao", 0.2, li - 0.1, ["“Tô mal” cabe em qualquer dia.", "“Tô cansada” fala de hoje."]
        ),
    ]
    return {
        "version": 2,
        "format": "vertical",
        "fps": 30,
        "style": "flat-2d",
        "safeArea": "vertical",
        "assets": {},
        "scenes": cenas,
        "layers": camadas,
    }


def limpa(texto: str) -> str:
    return re.sub(r"[^\wÀ-ÿ]", "", texto).lower()


def main() -> None:
    versao = sys.argv[1] if len(sys.argv) > 1 else "v1"
    tempos = json.loads((AQUI / "saida" / versao / "tempos-final.json").read_text(encoding="utf-8"))
    falas = json.loads((AQUI / "narracao.pt.json").read_text(encoding="utf-8"))["lines"]
    nomes = [fala["scene"] for fala in falas]
    trechos = tempos["cenas"]
    # o corte entre duas cenas cai no meio do silêncio entre as falas, num quadro inteiro
    cortes = [0.0] + [
        round((a["fim"] + b["inicio"]) / 2000 * FPS) / FPS for a, b in zip(trechos, trechos[1:], strict=False)
    ]
    cortes.append(round((trechos[-1]["fim"] / 1000 + CAUDA) * FPS) / FPS)
    duracoes = {nome: cortes[k + 1] - cortes[k] for k, nome in enumerate(nomes)}

    def q(cena_id: str, palavra: str, ordem: int = 0) -> float:
        """Segundos, desde o começo da cena, em que a palavra é dita (a `ordem`-ésima, a contar de 0)."""
        k = nomes.index(cena_id)
        achadas = [p for p in trechos[k]["palavras"] if limpa(p["text"]) == palavra]
        return achadas[ordem]["start_ms"] / 1000 - cortes[k]

    conteudo = montar(duracoes, q)
    (AQUI / "content.pt.json").write_text(
        json.dumps(conteudo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"content.pt.json: {len(conteudo['scenes'])} cenas, {cortes[-1]:.2f} s")
    print({nome: round(dur, 2) for nome, dur in duracoes.items()})


if __name__ == "__main__":
    main()
