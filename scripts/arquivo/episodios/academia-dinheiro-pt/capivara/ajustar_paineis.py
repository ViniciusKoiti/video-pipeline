"""Tira a capivara de baixo dos painéis: nos planos com número ou palavra por cima, ela vai para o terço
direito, virada para o painel.

No explainer, o painel de número fica no canto inferior esquerdo e a palavra (`keyword`) no meio do quadro,
por cima da mídia (ADR 011). Na prévia de 2026-11-13 os dois cobriam a capivara em vários planos. Este passo
lê, para cada tomada do clipe, se a janela da mídia tem `number` ou `keyword` por cima e, nessas tomadas:

- põe a capivara em x 0,74 (se ela anda, o fim da caminhada vai para lá, partindo do centro-esquerda);
- vira a capivara para a esquerda, de frente para o painel, no momento em que o painel entra;
- tira o gesto de apontar (o kit só aponta para a direita, para longe do painel);
- põe a sobrancelha erguida quando o painel entra, se não houver outra expressão depois disso.

Tomadas sentadas (`sit`) ficam como estão: o assento é um móvel do fundo e não muda de lugar. Por isso a
sala (fundo N), onde o sofá fica à esquerda, embaixo do painel, é espelhada antes (sofá à direita, TV à
esquerda) em todas as suas tomadas, para o sofá não trocar de lado entre planos seguidos. O fundo não tem
texto, então o espelho é seguro.

Ordem dos passos, da raiz do repositório:
    uv run python data/episodes/academia-dinheiro-pt/capivara/gerar_content.py
    uv run python data/episodes/academia-dinheiro-pt/capivara/ajustar_duracoes.py
    uv run python data/episodes/academia-dinheiro-pt/capivara/ajustar_paineis.py
É idempotente: rodar de novo não muda o resultado. """

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from app.pipeline.schemas import EpisodeManifest
from app.render.remotion import RemotionEngine

EPISODIO = Path("data/episodes/academia-dinheiro-pt")
CONTENT = EPISODIO / "capivara" / "content.json"
CLIPE = "capivara-clipe"
MIDIA = frozenset(("photo", "broll"))
SOBRE = frozenset(("number", "keyword"))
X_DIREITA = 0.74  # painel de número no canto inferior esquerdo
X_DIREITA_PALAVRA = 0.80  # palavra centralizada: um pouco mais à direita, para não encostar no rosto
X_PARTIDA = 0.42


def janelas(fps_out: list[int]) -> list[tuple[set[str], float]]:
    """Para cada tomada do clipe, na ordem do vídeo: os tipos por cima e o segundo em que o primeiro entra."""
    episode = EpisodeManifest.model_validate_json((EPISODIO / "episode.json").read_text())
    props = RemotionEngine().scene_props(episode, EPISODIO, preview=False)
    fps_out.append(props[0]["fps"])
    saida: list[tuple[set[str], float]] = []
    for scene in props:
        shots = scene["shots"]
        for j, shot in enumerate(shots):
            if shot["spec"]["kind"] != "broll" or not str(shot["spec"].get("asset_id", "")).startswith(CLIPE):
                continue
            tipos: set[str] = set()
            entra: float | None = None
            for later in shots[j + 1 :]:
                kind = later["spec"]["kind"]
                if kind in MIDIA:
                    break
                if kind in SOBRE:
                    tipos.add(kind)
                    if entra is None:
                        entra = (later["from"] - shot["from"]) / props[0]["fps"]
            saida.append((tipos, entra if entra is not None else 0.0))
    return saida


ESPELHAR = {"n": "nesp"}  # fundo original -> fundo espelhado


def espelhar(content: dict, pasta: Path) -> list[str]:
    """Espelha na horizontal os fundos de ESPELHAR e tudo o que se apoia neles (assento, ator, câmera)."""
    feitas: list[str] = []
    for original, espelho in ESPELHAR.items():
        caminho = Path(content["assets"][original]["path"])
        destino = caminho.with_name(caminho.stem + "-espelhado" + caminho.suffix)
        if not (pasta / "public" / destino).exists():  # ffmpeg já é ferramenta do projeto (§3)
            entrada, saida = str(pasta / "public" / caminho), str(pasta / "public" / destino)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-vf", "hflip", saida], check=True)
        content["assets"][espelho] = {"kind": "image", "path": str(destino)}
        for cena in content["scenes"]:
            if cena["background"]["assetId"] != original:
                continue
            cena["background"]["assetId"] = espelho
            for obst in cena["background"].get("obstacles", []):
                obst["footprint"] = [[round(1 - x, 4), y] for x, y in obst["footprint"]]
                obst["anchors"] = {k: [round(1 - x, 4), y] for k, (x, y) in obst.get("anchors", {}).items()}
            for ator in cena["actors"]:
                ator["x"] = round(1 - ator["x"], 4)
                if ator.get("facing") in ("left", "right"):
                    ator["facing"] = "left" if ator["facing"] == "right" else "right"
            for acao in cena.get("actions", []):
                if "x" in acao:
                    acao["x"] = round(1 - acao["x"], 4)
                if acao.get("facing") in ("left", "right"):
                    acao["facing"] = "left" if acao["facing"] == "right" else "right"
            for parada in cena.get("shots", []):
                if "x" in parada:
                    parada["x"] = -parada["x"]
            if "x" in cena.get("camera", {}):
                cena["camera"]["x"] = -cena["camera"]["x"]
            feitas.append(cena["id"])
    return feitas


def ajustar(cena: dict, entra: float, tipos: set[str]) -> bool:
    if any(a.get("type") == "sit" for a in cena.get("actions", [])):
        return False
    alvo = X_DIREITA if "number" in tipos else X_DIREITA_PALAVRA
    ator = cena["actors"][0]
    caminhadas = [a for a in cena.get("actions", []) if a.get("type") == "walkTo"]
    if caminhadas:
        caminhadas[-1]["x"] = alvo
        ator["x"] = min(ator["x"], X_PARTIDA)
        fim = caminhadas[-1]["atSec"] + caminhadas[-1].get("durationSec", 0)
        virada = round(max(fim + 0.05, min(entra, cena["durationSec"] - 0.1)), 2)
        cena["actions"] = [a for a in cena["actions"] if a.get("type") != "turn"]
        cena["actions"].append({"actor": ator["id"], "type": "turn", "facing": "left", "atSec": virada,
                                "durationSec": 0})
    else:
        ator["x"] = alvo
        ator["facing"] = "left"
    if "gestures" in ator:
        ator["gestures"] = [g for g in ator["gestures"] if g.get("gesture") != "point"]
        if not ator["gestures"]:
            del ator["gestures"]
    expressoes = ator.setdefault("expressions", [])
    if not any(e.get("atSec", 0) >= entra for e in expressoes):
        expressoes.append({"atSec": round(min(entra, cena["durationSec"] - 0.1), 2), "expression": "raised"})
    return True


def main() -> int:
    fps: list[int] = []
    info = janelas(fps)
    content = json.loads(CONTENT.read_text())
    if len(info) != len(content["scenes"]):
        n = len(content["scenes"])
        raise SystemExit(f"{len(info)} tomadas do clipe no episódio, {n} cenas no content.json")
    espelhadas = espelhar(content, CONTENT.parent)
    if espelhadas:
        print(f"{len(espelhadas)} tomadas da sala espelhadas: {', '.join(espelhadas)}")
    movidas, sentadas = [], []
    for cena, (tipos, entra) in zip(content["scenes"], info, strict=True):
        if not tipos:
            continue
        rotulo = f"{cena['id']}({'+'.join(sorted(tipos))})"
        (movidas if ajustar(cena, entra, tipos) else sentadas).append(rotulo)
    CONTENT.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(movidas)} tomadas com painel por cima ajustadas; {len(sentadas)} sentadas ficaram")
    if sentadas:
        print("sentadas:", ", ".join(sentadas))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
