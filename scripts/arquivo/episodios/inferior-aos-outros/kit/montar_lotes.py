"""Lotes do inferior-aos-outros em line art, para o motion-video do kit (cena `line_stage`, mais `headline` e `number`).

Segue o `plano-visual.md` aprovado pelo dono em 2026-12-04 (a tabela cena a cena é a especificação) com as decisões
registradas no fim da `pauta.md`: página da S06 na tradução de Saunders (`source-06`, trecho literal da F01), boneco de
traço (`figure`), as quatro trocas de fidelidade (S20.3, S29–S31, S12.1, S23.2) e Rousseau só em capa tipográfica.
Molde: `ser-bom-custa-caro/kit/montar_lotes.py`. Kit: o palco de traço do worktree `~/projetos/motion-kit-lineart`
(branch `feat/line-art-palco`, sem commit), estilo `line-art` com `bg: cream` e `wobble: low`.

Lotes: `abertura` (S01–S03), `bloco1` (S04–S08), `bloco2` (S09–S14), `bloco3` (S15–S23), `bloco4` (S24–S27) e
`fecho` (S28–S33, com a cauda de 8 s do `music.json`).

Tempo: a duração de cada cena sai do WAV dela (`voice/paced/` se houver, senão `voice/`; `S01-azure_speech-<hash>.wav`,
o mais recente por mtime). Cena sem WAV usa a estimativa pela fala, a 150 palavras por minuto, mais 0,25 s por
`<short pause>`. Cada cena começa na soma das anteriores do lote; cada plano entra na posição da âncora dentro da fala da
cena, proporcional à duração (sem arquivo de palavras), e cada deixa (`r.w`) na posição da palavra depois da âncora.

Cada troca que o tipo de camada não comporta está marcada com `# DESVIO:` e o motivo. Uso, da raiz do auto-play:

    python3 -I data/episodes/inferior-aos-outros/kit/montar_lotes.py todos     # ou um lote: abertura, bloco1, ...
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

EP = Path(__file__).resolve().parents[1]
CENAS = {s["id"]: s for s in json.loads((EP / "scenes.json").read_text(encoding="utf-8"))["scenes"]}
PPM_RESERVA = 150
CREME = "#FAF6EE"  # o fundo do line-art em `cream`: corpo da figura só em contorno

# --- Tempo -------------------------------------------------------------------------------------------------------


def fala(i: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", CENAS[i]["narration"])).strip()


_DUR: dict[str, float] = {}
ESTIMADAS: list[str] = []


def _wav(i: str) -> Path | None:
    for pasta in (EP / "voice" / "paced", EP / "voice"):
        wavs = sorted(pasta.glob(f"{i}-*.wav"), key=lambda p: p.stat().st_mtime) if pasta.is_dir() else []
        if wavs:
            return wavs[-1]
    return None


def duracao(i: str) -> float:
    """O WAV mais recente da cena (ffprobe) ou, sem ele, a estimativa pela fala."""
    if i not in _DUR:
        wav = _wav(i)
        if wav:
            out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                                 capture_output=True, text=True, check=True)
            _DUR[i] = round(float(out.stdout), 3)
        else:
            palavras = len(fala(i).split())
            _DUR[i] = round(palavras / PPM_RESERVA * 60 + 0.25 * CENAS[i]["narration"].count("<short pause>"), 3)
            ESTIMADAS.append(i)
    return _DUR[i]


def _busca(texto: str, palavra: str, desde: int) -> int:
    m = re.compile(rf"(?<!\w){re.escape(palavra)}(?!\w)").search(texto, desde)
    return m.start() if m else -1


class Relogio:
    """Onde cada cena começa no lote e em que segundo do lote cai uma âncora ou uma palavra da fala."""

    def __init__(self, ids: list[str]) -> None:
        self.ini, t = {}, 0.0
        for i in ids:
            self.ini[i], t = round(t, 3), t + duracao(i)
        self.fim = round(t, 3)

    def _t(self, i: str, pos: int) -> float:
        return round(self.ini[i] + duracao(i) * pos / len(fala(i)), 2)

    def p(self, i: str, k: int) -> float:
        """O começo do plano k (1 = o primeiro) da cena i, pela âncora do `scenes.json`."""
        texto, ancora = fala(i), CENAS[i]["shots"][k - 1]["anchor"]
        pos = texto.find(ancora)
        if pos < 0:
            raise SystemExit(f"{i}: âncora {ancora!r} fora da fala {texto!r}")
        return self._t(i, pos)

    def w(self, i: str, k: int, palavra: str) -> float:
        """A deixa: a palavra, procurada a partir da âncora do plano k da cena i."""
        texto = fala(i)
        desde = texto.find(CENAS[i]["shots"][k - 1]["anchor"])
        pos = _busca(texto, palavra, max(0, desde))
        if pos < 0:
            raise SystemExit(f"{i}.{k}: deixa {palavra!r} fora da fala {texto!r}")
        return self._t(i, pos)


def rel(t0: float) -> Callable[[float], float]:
    """Segundos de dentro da cena do kit que começa em t0 (no relógio do lote)."""
    return lambda t: round(max(0.0, t - t0), 2)


# --- Montagem das cenas do kit -----------------------------------------------------------------------------------

Marca = tuple[str, float, Callable[[float, float], dict]]


def _prende(no: object, dur: float) -> None:
    """Todo tempo dentro da cena: `atSec`/`…AtSec` antes do fim (o kit exige), `toAtSec` até o fim."""
    if isinstance(no, list):
        for item in no:
            _prende(item, dur)
        return
    if not isinstance(no, dict):
        return
    for chave, valor in list(no.items()):
        if isinstance(valor, (int, float)) and not isinstance(valor, bool) and (chave == "atSec" or chave.endswith("AtSec")):
            teto = dur if chave in ("toAtSec", "offAtSec", "exitAtSec") else dur - 0.05
            no[chave] = round(min(max(0.0, float(valor)), teto), 2)
        elif chave in ("pulses", "sparks") and isinstance(valor, list):
            no[chave] = [round(min(max(0.0, float(v)), dur - 0.05), 2) for v in valor]
        else:
            _prende(valor, dur)
    if "toAtSec" in no and "atSec" in no and no["toAtSec"] <= no["atSec"]:
        no["toAtSec"] = round(min(dur, no["atSec"] + 0.2), 2)


def montar_cenas(marcas: list[Marca], fim: float, fps: int = 30) -> list[dict]:
    """Corta cada cena do kit no quadro mais perto do seu começo; a última vai até o fim do lote."""
    quadros = [round(ini * fps) for _, ini, _ in marcas] + [round(fim * fps)]
    for n in range(1, len(quadros) - 1):
        if quadros[n] - quadros[n - 1] < fps:  # pelo menos 1 s por cena do kit
            print(f"aviso: {marcas[n][0]} empurrada para ter 1 s depois de {marcas[n - 1][0]}")
            quadros[n] = quadros[n - 1] + fps
    cenas = []
    for n, (cid, _, fazer) in enumerate(marcas):
        t0, dur = quadros[n] / fps, round((quadros[n + 1] - quadros[n]) / fps, 4)
        cena = {"id": cid, **fazer(round(t0, 3), dur), "durationSec": dur}
        if n > 0 and cena["type"] == "line_stage":
            # DESVIO: trocas de peça em dissolve curto; a borracha (`Erase`) do plano não existe como transição.
            cena["transition"] = {"type": "dissolve"}
        _prende(cena, dur)
        cenas.append(cena)
    return cenas


# --- Peças comuns ------------------------------------------------------------------------------------------------


def stage(camadas: list[dict], camera: list[dict] | None = None) -> dict:
    cena: dict = {"type": "line_stage", "layers": [c for c in camadas if c]}
    if camera:
        cena["camera"] = camera
    return cena


def titulo(texto: str, destaque: str | None = None) -> dict:
    return {"type": "headline", "text": texto, **({"highlight": destaque} if destaque else {})}


def kw(i: str, k: int) -> tuple[str, str | None]:
    shot = CENAS[i]["shots"][k - 1]
    return shot["text"], shot.get("highlight")


def frase(cid: str, texto: str, at: float, *, hi: str | None = None, x: float = 960, y: float = 115, size: float = 80,
          largura: float = 1500, off: float | None = None, sub: str | None = None, sub_at: float | None = None,
          align: str | None = None, moves: list[dict] | None = None) -> dict:
    c: dict = {"kind": "text", "id": cid, "atSec": at, "text": texto, "x": x, "y": y, "fontSize": size,
               "maxWidth": max(200, largura)}  # o kit pede largura de pelo menos 200 px
    if hi:
        c["highlight"] = hi
    if sub:
        c["underline"] = sub
        if sub_at is not None:
            c["underlineAtSec"] = sub_at
    if align:
        c["align"] = align
    if off is not None:
        c["offAtSec"] = off
    if moves:
        c["moves"] = moves
    return c


def chave(cid: str, i: str, k: int, at: float, **campos) -> dict:
    """A `keyword` k da cena i, literal do `scenes.json`, como frase no palco (faixa de cima)."""
    texto, destaque = kw(i, k)
    return frase(cid, texto, at, hi=destaque, **campos)


def fonte(cid: str, texto: str, at: float = 0.0, off: float | None = None, lado: str | None = None) -> dict:
    c: dict = {"kind": "source", "id": cid, "atSec": at, "text": texto}
    if off is not None:
        c["offAtSec"] = off
    if lado:
        c["side"] = lado
    return c


def caminho(cid: str, d: str, x: float, y: float, w: float, h: float, at: float, *, dash: str | None = None,
            draw: float | None = None, off: float | None = None, moves: list[dict] | None = None) -> dict:
    c: dict = {"kind": "path", "id": cid, "atSec": at, "d": d, "x": x, "y": y, "w": w, "h": h}
    if dash:
        c["dash"] = dash
    if draw is not None:
        c["drawSec"] = draw
    if off is not None:
        c["offAtSec"] = off
    if moves:
        c["moves"] = moves
    return c


def icone(cid: str, nome: str, x: float, y: float, at: float, *, scale: float = 1.0, label: str | None = None,
          blot: bool = False, off: float | None = None, draw: float | None = None, moves: list[dict] | None = None) -> dict:
    c: dict = {"kind": "icon", "id": cid, "name": nome, "x": x, "y": y, "atSec": at, "scale": scale}
    if label:
        c["label"] = label
    if blot:
        c["blot"] = True
    if off is not None:
        c["offAtSec"] = off
    if draw is not None:
        c["drawSec"] = draw
    if moves:
        c["moves"] = moves
    return c


# Elenco em pixel art (decisão do dono, 2026-12-04, depois da prévia: "não gostei desses personagens"): o "eu" é a
# protagonista do canal (folha de poses do ainda-nao-adulto) e "os outros" imaginados são os figurantes esmaecidos.
# Células de 2 px: ela fica com ~324 px de altura, perto dos 345 px do boneco de traço em 0,75.
ELENCO = {"protagonista": "pixel/protagonista/poses.json",
          **{n: f"pixel/figurantes/{n}.json" for n in ("ana", "beto", "caio", "duda")}}
FIGURANTES = ("ana", "beto", "caio", "duda")
CELULA = 2


def figura(cid: str, x: float, y: float, at: float, *, scale: float = 0.75, expr: list[tuple[float, str]] | None = None,
           poses: list[tuple[float, str]] | None = None, walk: list[tuple[float, float]] | None = None,
           look: tuple[float, float] | None = None, cinza: bool = False, instant: bool = False, off: float | None = None,
           moves: list[dict] | None = None, quem: str = "protagonista", esquerda: bool = False) -> dict:
    """A pessoa da cena em pixel art. DESVIO (troca do elenco): expressão, pose dos braços e olhar do boneco de traço não
    têm par na folha de poses: ficam de fora (`expr`, `poses`, `look` e `scale` são aceitos e ignorados, para os
    chamados continuarem iguais). Andar vira o ciclo de passos da folha, enquanto as viagens levam a camada."""
    del expr, poses, look, scale
    marcas = [{"atSec": at, "pose": "stand"}]
    for a, b in walk or []:
        marcas += [{"atSec": a, "pose": "walk", **({"flip": True} if esquerda else {})}, {"atSec": b, "pose": "stand"}]
    c: dict = {"kind": "pixel_actor", "id": cid, "x": x, "y": y, "atSec": at, "assetId": quem, "poses": marcas,
               "cols": 80, "rows": 166, "pixelScale": CELULA}
    if cinza:
        c["faded"] = True
    if instant:
        c["instant"] = True
    if off is not None:
        c["offAtSec"] = off
    if moves:
        # A escala das viagens era do boneco de traço; a personagem fica sempre em células inteiras de 2 px.
        c["moves"] = [{k: v for k, v in m.items() if k != "scale"} for m in moves]
    return c


def pessoa(cid: str, x: float, y: float, at: float, *, label: str | None = None, estados: list[tuple[float, str]] | None = None,
           marcas: list[tuple[float, str | None]] | None = None, scale: float = 1.0, off: float | None = None) -> dict:
    c: dict = {"kind": "person", "id": cid, "x": x, "y": y, "atSec": at, "scale": scale}
    if label:
        c["label"] = label
    if estados:
        c["states"] = [{"atSec": t, "state": s} for t, s in estados]
    if marcas:
        c["marks"] = [{"atSec": t, "mark": m} for t, m in marcas]
    if off is not None:
        c["offAtSec"] = off
    return c


def ir(at: float, x: float | None = None, y: float | None = None, scale: float | None = None, viagem: float | None = None) -> dict:
    m: dict = {"atSec": at}
    for k, v in (("x", x), ("y", y), ("scale", scale), ("travelSec", viagem)):
        if v is not None:
            m[k] = v
    return m


def cam(at: float, zoom: float = 1.0, foco: str | None = None, viagem: float | None = None) -> dict:
    c: dict = {"atSec": at, "zoom": zoom}
    if foco:
        c["focus"] = foco
    if viagem is not None:
        c["travelSec"] = viagem
    return c


# Mesa: o tamanho da S01 (centro, escala 1), a miniatura do canto (S02, S31) e a mesa baixa, que deixa a faixa de cima
# para a frase (S27, S29, S33). O narrador é o lugar 5, 372 px abaixo do centro da caixa da mesa (TABLE_SEATS do kit).
MESA = (960, 540, 1.0)
MINI = (330, 860, 0.35)
BAIXA = (960, 650, 0.78)
OUTROS = [0, 1, 2, 3, 4, 6, 7]
TALVEZ = [1, 3, 6]  # os colegas que talvez estivessem na mesma (S29–S31), em tracejado
GLIFO = "{ }"  # DESVIO: o glifo dos balões é texto da mesa ("{ }", o do exemplo aprovado), não um hexágono desenhado.


def narrador(mesa: tuple[float, float, float]) -> tuple[float, float]:
    x, y, s = mesa
    return x, y + 372 * s


def mesa_camada(cid: str = "mesa", lugar: tuple[float, float, float] = MESA, at: float = 0.0, **campos) -> dict:
    x, y, s = lugar
    return {"kind": "table", "id": cid, "atSec": at, "x": x, "y": y, "scale": s, **campos}


def sala_camada(at: float = 0.0, **campos) -> dict:
    return {"kind": "classroom", "id": "sala", "atSec": at, "x": 960, "y": 540, **campos}


def cartoes_sala(estado: str, at: float) -> list[dict]:
    """Todos os cartões da sala menos o aluno (fila 2, coluna 3) num estado."""
    return [{"row": r, "col": c, "states": [{"atSec": at, "state": estado}]} for r in (1, 2, 3) for c in (1, 2, 3, 4) if (r, c) != (2, 3)]


TRES = ["é", "tem", "como os outros veem"]
SAUNDERS = ("(1) What a man is: that is to say, personality, in the widest sense of the word […] "
            "(2) What a man has: that is, property and possessions of every kind. "
            "(3) How a man stands in the estimation of others […]")  # F01: source-06#E24, E25, E26, literais
F_SCHOP = "Schopenhauer, Aforismos para a sabedoria de vida, cap. I"
F_SAUNDERS = "Schopenhauer, The Wisdom of Life, trad. Saunders, cap. I"
F_SAUNDERS_III = "Schopenhauer, The Wisdom of Life, trad. Saunders, cap. III"
F_MILLER = "Miller, Frontiers in Social Psychology, 2023"
F_GERBER = "Gerber, Wheeler e Suls, Psychological Bulletin, 2018"
F_BOYCE = "Boyce, Brown e Moore, Psychological Science, 2010"
COLUNA_E = "M 20 10 H 360 V 100 H 20 Z M 20 140 H 360 V 630 H 20 Z"  # a coluna "é" sozinha (caixa 380 × 640)


def coluna_e(sufixo: str, x: float, y: float, at: float, *, off: float | None = None, moves: list[dict] | None = None,
             draw: float | None = None) -> list[dict]:
    # DESVIO: a coluna "é" sozinha é `path` + `text` (o `columns` pede 2 ou 3 colunas).
    return [caminho(f"coluna-e{sufixo}", COLUNA_E, x, y, 380, 640, at, off=off, moves=moves, draw=draw),
            frase(f"titulo-e{sufixo}", "é", at + 0.3, hi="é", x=x, y=y - 265, size=60, largura=300, off=off,
                  moves=[{**m, "y": m["y"] - 265} if "y" in m else m for m in (moves or [])])]


def regua(at: float, x: float, narr: list[tuple[float, int]], topo: list[tuple[float, int]], **campos) -> dict:
    return {"kind": "ruler", "id": "regua", "atSec": at, "x": x, "y": 540, "marks": 16,
            "narrator": [{"atSec": t, "mark": m} for t, m in narr], "top": [{"atSec": t, "mark": m} for t, m in topo], **campos}


def y_topo(marca: int) -> float:
    """Altura, no quadro, do topo tracejado da régua (16 marcas, centro em y 540)."""
    return round(890 - marca * 700 / 15, 1)


# --- Lotes -------------------------------------------------------------------------------------------------------


def abertura() -> tuple[list[dict], float]:
    r = Relogio(["S01", "S02", "S03"])
    ini = r.ini

    def mesa_promessa(t0: float, dur: float) -> dict:
        d = rel(t0)
        return stage([
            # Quadro 0 claro: a mesa já desenhada (`instant`); só os balões começam a se mexer.
            mesa_camada(instant=True,
                        talk=[{"atSec": d(r.w("S01", 1, "falava")), "toAtSec": d(ini["S02"]), "everySec": 0.25,
                               "glyph": GLIFO, "glyphAtSec": d(r.w("S01", 2, "coisa"))}],
                        seats=[{"seat": 5, "marks": [{"atSec": d(r.w("S01", 4, "sabia")), "mark": "?"},
                                                     {"atSec": d(r.w("S03", 1, "único")), "mark": "?"}]},
                               *({"seat": s, "states": [{"atSec": d(ini["S03"]), "state": "apagado"}]} for s in OUTROS)],
                        moves=[ir(d(ini["S02"]), *MINI, viagem=0.6), ir(d(ini["S03"]), *MESA, viagem=0.6)]),
            # DESVIO: o sublinhado à mão é o da camada `text` (o palco não tem `Marker`).
            frase("pergunta", *kw("S02", 1)[:1], d(ini["S02"]) + 0.6, hi="menor", y=380, size=92, sub="menor",
                  sub_at=d(r.w("S02", 2, "entender")), off=d(ini["S03"])),
            caminho("seta-origem", "M 820 20 C 760 300 420 450 90 456 M 90 456 L 132 428 M 90 456 L 136 478",
                    830, 745, 940, 490, d(r.w("S02", 2, "vem")), off=d(ini["S03"])),
            icone("olho", "eye", 1420, 720, d(r.w("S02", 3, "olhar")) - 0.3, scale=1.6, off=d(ini["S03"])),
        ], camera=[cam(d(r.p("S01", 3)), 1.12, "mesa.narrador", 1.5), cam(d(ini["S02"]), 1.0, viagem=0.5)])

    def sala(t0: float, dur: float) -> dict:
        d = rel(t0)
        perdido, kw_at = d(r.w("S03", 2, "perdido")), d(r.p("S03", 4))
        aluno = {"row": 2, "col": 3, "states": [{"atSec": 0, "state": "neutro"}, {"atSec": perdido, "state": "aceso"}],
                 "marks": [{"atSec": perdido, "mark": "?"}],
                 "arm": [{"atSec": d(r.w("S03", 3, "hesita")), "pose": "hesitate"}, {"atSec": d(r.w("S03", 3, "hesita")) + 1.3, "pose": "down"}]}
        # DESVIO: sem as linhas de olhar até os vizinhos em "vê" (o cartão não tem olhar); fica o braço que hesita.
        return stage([
            sala_camada(cards=[aluno, *cartoes_sala("apagado", kw_at)], moves=[ir(kw_at, y=650, scale=0.8, viagem=0.5)]),
            chave("kw-so-ele", "S03", 4, kw_at + 0.3),
            fonte("fonte", F_MILLER),
        ])

    marcas: list[Marca] = [("s01-s03-mesa", 0.0, mesa_promessa), ("s03-sala", r.p("S03", 2), sala)]
    return montar_cenas(marcas, r.fim), r.fim


def bloco1() -> tuple[list[dict], float]:
    ids = ["S04", "S05", "S06", "S07", "S08"]
    r = Relogio(ids)
    ini = r.ini

    def s04_regua(t0: float, dur: float) -> dict:
        d = rel(t0)
        # DESVIO: os pontos dos outros entram com a régua (a camada não dá tempo próprio a eles), não em "outros";
        # o topo fica na marca 12 de 16 (a régua não desenha acima da última marca).
        return stage([regua(0, 560, [(d(r.w("S04", 1, "gente")), 3)], [(d(r.w("S04", 1, "régua")), 12)], others=[6, 8, 10, 11])])

    def aulas(t0: float, dur: float) -> dict:
        d = rel(t0)
        marcou, hegel, destacado = d(r.w("S04", 3, "marcou")), d(r.w("S04", 4, "Hegel")), d(r.w("S04", 5, "destacado"))
        s05 = d(ini["S05"])
        return stage([
            pessoa("schop", 620, 520, 0, label="Schopenhauer"),
            {"kind": "lower_third", "id": "tarja", "atSec": 0.1, "name": "Arthur Schopenhauer", "role": "filósofo",
             "side": "left", "exitAtSec": d(r.p("S04", 4))},
            {"kind": "stamp", "id": "carimbo", "atSec": d(r.p("S04", 3)), "date": "1820", "place": "Berlim", "corner": "top-left"},
            # DESVIO: o relógio e as linhas saem na S05 (o ícone não tem estado apagado).
            icone("relogio", "clock", 960, 300, d(r.p("S04", 3)), scale=1.3, off=s05),
            caminho("linha-schop", "M 340 80 L 70 148", 790, 370, 380, 160, marcou, off=s05),
            # "aulas" sai na S05, quando "um punhado" ocupa o mesmo lugar (visto no render de 2026-12-04).
            frase("aulas", "aulas", d(r.w("S04", 3, "aulas")), x=620, y=790, size=34, largura=300, off=s05),
            pessoa("hegel", 1300, 520, hegel, label="Hegel"),
            {**caminho("linha-hegel", "M 20 80 L 290 148", 1120, 370, 320, 160, hegel, off=s05)},
            icone("selo", "seal", 1440, 360, destacado, label="mais destacado", blot=True),
            frase("punhado", "um punhado", d(r.w("S05", 1, "punhado")), x=620, y=820, size=72, largura=520),
            frase("punhado-rotulo", "alunos nas aulas dele", d(r.w("S05", 1, "punhado")) + 0.2, x=620, y=905, size=32, largura=520),
            # DESVIO: a ênfase da direita é o bloco de destaque (a camada `text` tem um peso só, não o 800 do plano).
            frase("duzentos", "mais de 200", d(r.w("S05", 1, "duzentos")), hi="mais de 200", x=1300, y=820, size=72, largura=520),
            frase("duzentos-rotulo", "alunos nas aulas de Hegel", d(r.w("S05", 1, "duzentos")) + 0.2, x=1300, y=905, size=32, largura=520),
            fonte("fonte", "IEP e SEP: Arthur Schopenhauer", lado="right"),
        ])

    def s06_s08(t0: float, dur: float) -> dict:
        d = rel(t0)
        tres, p2, p3 = d(r.w("S06", 3, "três")), d(r.p("S06", 2)), d(r.p("S06", 3))
        s07, s07b, s08 = d(ini["S07"]), d(r.p("S07", 2)), d(ini["S08"])
        e_at, tem_at, veem_at = d(r.w("S06", 4, "é")), d(r.w("S06", 4, "tem")), d(r.w("S06", 5, "veem"))
        tenho, veem8, ou, sou = d(r.w("S08", 2, "tenho")), d(r.w("S08", 3, "veem")), d(r.w("S08", 3, "ou")), d(r.w("S08", 3, "sou"))
        aperta = d(r.w("S08", 1, "aperta"))
        colunas = {
            "kind": "columns", "id": "colunas", "atSec": tres, "x": 1400, "y": 560, "scale": 0.72, "staggerSec": 0.15,
            "columns": [
                {"title": "é", "states": [{"atSec": tres, "state": "apagado"}, {"atSec": e_at, "state": "aceso"},
                                          {"atSec": s07b, "state": "apagado"}, {"atSec": sou, "state": "aceso"}],
                 "pulses": [d(r.w("S07", 2, "são"))]},
                {"title": "tem", "states": [{"atSec": tres, "state": "apagado"}, {"atSec": tem_at, "state": "aceso"},
                                            {"atSec": s07b, "state": "apagado"}, {"atSec": tenho, "state": "aceso"},
                                            {"atSec": ou, "state": "apagado"}],
                 "pulses": [d(r.w("S07", 2, "têm"))]},
                {"title": "como os outros veem", "states": [{"atSec": tres, "state": "apagado"}, {"atSec": veem_at, "state": "aceso"},
                                                            {"atSec": s07b, "state": "apagado"}, {"atSec": veem8, "state": "aceso"},
                                                            {"atSec": ou, "state": "apagado"}],
                 "pulses": [d(r.w("S07", 2, "parecem"))]},
            ],
            "question": [{"atSec": s07b, "on": True}, {"atSec": s08, "on": False}, {"atSec": sou, "on": True}],
            "moves": [ir(s07, 1400, 560, 0.6)],
        }
        return stage([
            {"kind": "page", "id": "pagina", "atSec": 0, "title": "The Wisdom of Life",
             "issuer": "Arthur Schopenhauer, trad. T. Bailey Saunders", "badge": "Chapter I", "quote": SAUNDERS,
             "zoomAtSec": max(1.4, d(r.w("S06", 3, "reduz")) - 1.2), "moves": [ir(tres, 480, 540, 0.45)], "offAtSec": s07},
            {"kind": "stamp", "id": "carimbo", "atSec": p2, "date": "1844–1850", "corner": "top-right", "exitAtSec": tres},
            fonte("fonte-pagina", F_SAUNDERS, 0, p2),
            fonte("fonte-carimbo", "Fiedler, introdução à edição de 1913; IEP", p2, p3),
            fonte("fonte-pagina-2", F_SAUNDERS, p3, s07),
            colunas,
            chave("kw-veem", "S06", 5, d(r.p("S06", 5)), off=s07),
            {"kind": "phone", "id": "celular", "atSec": s07, "x": 520, "y": 560, "scroll": [{"atSec": s07, "cardsPerSecond": 0.8}],
             "offAtSec": s08},
            # DESVIO: a régua não apaga a 30% no fim da S08 (sem estado apagado).
            regua(s08, 560, [(s08, 3), (aperta, 5)], [(s08, 12), (aperta, 14)], others=[6, 8, 10, 11], instant=True),
        ])

    marcas: list[Marca] = [
        ("s04-regua", 0.0, s04_regua),
        ("s04-s05-aulas", r.p("S04", 2), aulas),
        ("s06-s08-colunas", ini["S06"], s06_s08),
    ]
    return montar_cenas(marcas, r.fim), r.fim


def bloco2() -> tuple[list[dict], float]:
    ids = ["S09", "S10", "S11", "S12", "S13", "S14"]
    r = Relogio(ids)
    ini = r.ini
    FIG, SETAS = (380, 580, 0.7), (760, 540, 0.85)

    def setas_base(at: float, instant: bool = False, up: list[dict] | None = None) -> list[dict]:
        c = {"kind": "choice_arrows", "id": "setas", "atSec": at, "x": SETAS[0], "y": SETAS[1], "scale": SETAS[2]}
        if up:
            c["up"] = up
        if instant:
            c["instant"] = True
        return [c, {**pessoa("cima", 760, 150, at), **({"instant": True} if instant else {})},
                {**pessoa("baixo", 760, 930, at), **({"instant": True} if instant else {})}]

    def s09(t0: float, dur: float) -> dict:
        d = rel(t0)
        return stage([
            figura("eu", *FIG[:2], 0, scale=FIG[2], expr=[(0, "neutral")], look=(0, 0)),
            *setas_base(d(r.w("S09", 1, "compara"))),
            chave("kw-menor", "S09", 2, d(r.p("S09", 2)), x=1400, y=540, size=84, largura=860),
        ])

    def numero60(t0: float, dur: float) -> dict:
        # DESVIO: a fonte vai no `note` do número (a cena `number` não tem camada de fonte).
        return {"type": "number", "value": 60, "prefix": "mais de ", "label": "anos de estudos de comparação social", "note": F_GERBER}

    def s10_s11(t0: float, dur: float) -> dict:
        d = rel(t0)
        s11 = d(ini["S11"])
        # DESVIO: o olhar da figura é fixo por cena (o `look` não muda no tempo): ela já olha para cima desde a S10.2.
        return stage([
            figura("eu", *FIG[:2], 0, scale=FIG[2], expr=[(0, "neutral"), (s11, "worried")], look=(0.3, -1), instant=True),
            *setas_base(0, instant=True, up=[{"atSec": d(r.w("S10", 2, "ameaçadora")), "level": 0.35},
                                             {"atSec": d(r.w("S10", 3, "forte")), "level": 0.9}]),
            chave("kw-cima", "S10", 3, d(r.p("S10", 3)) + 0.2, x=1400, y=540, size=84, largura=860, off=s11),
            {"kind": "capsule", "id": "capsula", "atSec": s11, "x": 120, "y": 600, "levels": [{"atSec": s11, "level": 0.5}], "tremble": 0.1},
            # DESVIO: o "eu" vai em `text` dentro do ícone de balão de pensamento (a figura não tem balão).
            icone("pensamento", "thought", 470, 290, d(r.p("S11", 2)), scale=1.4),
            frase("eu-balao", "eu", d(r.p("S11", 2)) + 0.4, x=470, y=285, size=40, largura=140),
            chave("kw-capacidade", "S11", 3, d(r.p("S11", 3)), x=1400, y=540, size=84, largura=860),
            fonte("fonte", F_GERBER),
        ])

    def s12_s14(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda i, k: d(r.p(i, k))  # noqa: E731
        w = lambda i, k, s: d(r.w(i, k, s))  # noqa: E731
        s13, s14 = d(ini["S13"]), d(ini["S14"])
        passos, ajudou = w("S13", 2, "passos") - 0.2, w("S13", 1, "ajudou")
        fato_at, rum_at = w("S13", 3, "fato"), w("S13", 3, "ruminação")
        fig = figura("eu", 520, 640, 0, scale=0.75, look=(0, -0.6),
                     expr=[(0, "worried"), (ajudou, "neutral"), (w("S13", 2, "acalmar"), "sleepy"), (w("S13", 2, "acalmar") + 0.45, "neutral")],
                     walk=[(passos, passos + 1.2)], moves=[ir(passos, 380, 660, 0.69, 1.2)], off=s14, esquerda=True)
        # Troca de fidelidade aceita (S12.1): a mesma figura com o laço sobre a cabeça, no lugar da silhueta de cabeça.
        # DESVIO: "mal-estar" e "causas" entram com o laço (as etiquetas não têm tempo próprio); o laço não engrossa
        # em "pesam" (sem espessura no tempo): só fica mais lento.
        laco = {"kind": "loop", "id": "laco", "atSec": 0.3, "x": 520, "y": 290, "scale": 0.55,
                "speeds": [{"atSec": 0.3, "turnsPerSecond": 0.6}, {"atSec": w("S12", 4, "pesam"), "turnsPerSecond": 0.5},
                           {"atSec": ajudou, "turnsPerSecond": 0.3}],
                "labels": [{"text": "mal-estar", "angle": 300}, {"text": "causas", "angle": 60}],
                "words": [{"atSec": w("S12", 5, "julgam"), "text": "julga"}, {"atSec": w("S12", 5, "comparam"), "text": "compara"}],
                "undoAtSec": w("S13", 3, "olhar"), "moves": [ir(passos, 380, 330, 0.5, 1.2)], "offAtSec": p("S13", 4)}
        # DESVIO: a vaca mastiga num ritmo só por camada (o `chewSec` não muda no tempo): na S12.5 não desacelera; na
        # S13 uma segunda vaca, igual e mais lenta, toma o lugar da primeira em "ajudou".
        # A vaca em pixel (pedido do dono, 2026-12-04): grade de 176 × 112 em células de 3 px (528 × 336, o tamanho da
        # vaca de traço); no canto, 1 px (a escala 1/3 cai em célula inteira).
        vaca = {"kind": "pixel_cow", "id": "vaca", "atSec": p("S12", 2), "x": 1450, "y": 600, "chewSec": 0.6, "pixelScale": 3,
                "moves": [ir(p("S12", 6), 1720, 960, round(1 / 3, 4))], "offAtSec": ajudou}
        vaca2 = {"kind": "pixel_cow", "id": "vaca-lenta", "atSec": ajudou, "x": 1720, "y": 960, "pixelScale": 1, "chewSec": 1.2,
                 "instant": True, "moves": [ir(passos, 2300, 960, viagem=1.0)], "offAtSec": passos + 1.2}
        fato = {"kind": "columns", "id": "fato", "atSec": fato_at, "x": 1300, "y": 560, "scale": 0.85,
                "staggerSec": round(min(1.0, max(0.1, rum_at - fato_at)), 2),
                "columns": [{"title": "fato"}, {"title": "ruminação"}],
                # DESVIO: "não conhecia o assunto" (o cartão leva até 24 caracteres; a fala diz "aquele assunto"); os
                # cartões caem do alto da coluna, não saem do laço que se desfaz.
                "drops": [{"atSec": w("S13", 4, "conhecia"), "column": 0, "text": "não conhecia o assunto"},
                          {"atSec": w("S13", 5, "burro"), "column": 1, "text": "eu sou burro"},
                          {"atSec": w("S13", 6, "percebeu"), "column": 1, "text": "todo mundo percebeu"}],
                # DESVIO: as colunas "fato" e "ruminação" saem na S14.2 em vez de apagar (dariam com as do centro).
                "offAtSec": p("S14", 2)}
        concreto = w("S14", 2, "concreto")
        abstrato = {"kind": "columns", "id": "abstrato", "atSec": p("S14", 2), "x": 960, "y": 560, "scale": 0.8,
                    "columns": [{"title": "abstrato", "states": [{"atSec": p("S14", 2), "state": "apagado"}]},
                                {"title": "concreto", "states": [{"atSec": concreto, "state": "aceso"}, {"atSec": p("S14", 4), "state": "apagado"}]}],
                    "offAtSec": p("S14", 5)}
        traco = {"kind": "columns", "id": "traco", "atSec": p("S14", 5), "x": 960, "y": 560, "scale": 0.8,
                 # DESVIO: a correspondência traço × abstrato e estado × concreto fica na etiqueta embaixo do cabeçalho;
                 # as etiquetas de antes saem. Os exemplos ficam empilhados quando os cartões da reunião caem.
                 "columns": [{"title": "traço", "sub": "abstrato", "subAtSec": p("S14", 5) + 0.6},
                             {"title": "estado", "sub": "concreto", "subAtSec": p("S14", 5) + 0.6}],
                 "drops": [{"atSec": w("S14", 6, "preguiçoso"), "column": 0, "text": "ser preguiçoso"},
                           {"atSec": w("S14", 6, "cansado"), "column": 1, "text": "estar cansado"},
                           {"atSec": w("S14", 7, "burro"), "column": 0, "text": "eu sou burro"},
                           {"atSec": w("S14", 8, "conhecer"), "column": 1, "text": "não conhecia o assunto"}]}
        return stage([
            fig, laco, vaca, vaca2,
            frase("ruminacao", "ruminação", w("S12", 2, "ruminação"), x=1450, y=850, size=56, largura=600, off=p("S12", 6)),
            chave("kw-problemas", "S12", 6, p("S12", 6) + 0.2, x=1350, y=470, size=76, largura=900, off=s13),
            fonte("fonte-s12", "Smith e Alloy, 2009; Watkins, 2008", 0, s13),
            fato,
            icone("bequer", "beaker", 1730, 370, p("S14", 1), off=p("S14", 2)),
            abstrato,
            # DESVIO: o cartão de "detalhe do momento" vira o ícone do relógio dentro da coluna "concreto".
            icone("detalhe", "clock", 1136, 663, p("S14", 3), scale=0.8, off=p("S14", 5)),
            chave("kw-menos", "S14", 4, p("S14", 4) + 0.2, size=72, off=p("S14", 5)),
            traco,
            mesa_camada("mini", (230, 170, 0.22), w("S14", 7, "reunião"), memory=[{"atSec": w("S14", 7, "reunião"), "on": True}]),
            fonte("fonte-s14", "Watkins, Psychological Bulletin, 2008", s14),
        ])

    marcas: list[Marca] = [
        ("s09-setas", 0.0, s09),
        ("s10-numero", ini["S10"], numero60),
        ("s10-s11-setas", r.p("S10", 2), s10_s11),
        ("s12-s14-ruminacao", ini["S12"], s12_s14),
    ]
    return montar_cenas(marcas, r.fim), r.fim


NUVEM = ("M 140 700 C 40 700 20 560 120 520 C 60 400 160 300 280 340 C 300 180 520 140 600 260 C 700 120 920 160 920 320 "
         "C 1060 340 1060 520 980 560 C 1060 660 960 760 840 720 C 760 800 560 800 480 730 C 380 800 200 780 140 700 Z")
RODA = [(1000, 520), (1660, 520), (1120, 300), (1540, 300), (1120, 740), (1540, 740)]
CARTAO_GANHAR = "M 30 5 H 440 Q 465 5 465 30 V 110 Q 465 135 440 135 H 30 Q 5 135 5 110 V 30 Q 5 5 30 5 Z"


def bloco3() -> tuple[list[dict], float]:
    ids = ["S15", "S16", "S17", "S18", "S19", "S20", "S21", "S22", "S23"]
    r = Relogio(ids)
    ini = r.ini

    def s15_titulo(t0: float, dur: float) -> dict:
        return titulo(*kw("S15", 1))

    def s15_s16(t0: float, dur: float) -> dict:
        d = rel(t0)
        reunida, olhando, olhado = d(r.w("S15", 3, "reunida")), d(r.w("S15", 4, "olhando")), d(r.w("S15", 4, "olhado"))
        s16, s16b = d(ini["S16"]), d(r.p("S16", 2))
        # Origem da caixa da nuvem: (790, 130). As linhas de olhar ligam cartões da roda, na mesma caixa.
        ox, oy = 790, 130
        pares = [(0, 3), (1, 4), (2, 5), (3, 4), (0, 5), (1, 2)]
        olhares = " ".join(f"M {RODA[a][0] - ox} {RODA[a][1] - oy} L {RODA[b][0] - ox} {RODA[b][1] - oy}" for a, b in pares)
        roda = [pessoa(f"roda{n}", x, y, reunida + n * 0.2, scale=0.75,
                       estados=[(olhado + n * 0.25, "aceso"), (s16, "apagado")], off=s16b) for n, (x, y) in enumerate(RODA)]
        lado, outro = d(r.w("S16", 2, "lado")), d(r.w("S16", 2, "outro"))
        inveja = d(r.w("S16", 2, "inveja"))
        return stage([
            icone("livro", "book", 330, 380, 0, scale=2.0, off=s16b),
            frase("livro-titulo", "Discurso sobre a origem e os fundamentos da desigualdade", 0.4, x=330, y=640, size=38, largura=520, off=s16b),
            frase("livro-autor", "Rousseau, 1755", 0.8, x=330, y=770, size=34, largura=400, off=s16b),
            # Cena imaginada pelo autor (F23): toda dentro da nuvem tracejada.
            caminho("nuvem", NUVEM, 1330, 540, 1080, 820, d(r.w("S15", 2, "imaginou")), dash="dashed", draw=1.2, off=s16b),
            {"kind": "prop", "id": "arvore", "atSec": d(r.p("S15", 3)), "prop": "tree", "height": 320, "x": 1330, "y": 480, "offAtSec": s16b},
            *roda,
            # DESVIO: as linhas de olhar são um caminho tracejado entre os cartões (o `person` não tem olhar); o anel do
            # "querer ser olhado" é o estado aceso (a mancha), um cartão de cada vez.
            caminho("olhares", olhares, 1330, 540, 1080, 820, olhando, dash="dashed", draw=0.8, off=olhado + 1.8),
            chave("kw-vaidade", "S16", 1, s16 + 0.1, size=76, off=s16b),
            caminho("divisor", "M 10 0 V 600", 960, 520, 20, 600, s16b, draw=0.4),
            frase("vaidade", "vaidade", s16b + 0.1, x=560, y=420, size=72, largura=600, moves=[ir(lado, y=360, viagem=0.6)]),
            frase("desprezo", "desprezo", s16b + 0.2, x=560, y=560, size=72, largura=600, moves=[ir(lado, y=500, viagem=0.6)]),
            frase("vergonha", "vergonha", outro, x=1360, y=420, size=72, largura=600, moves=[ir(inveja, y=480, viagem=0.6)]),
            frase("inveja", "inveja", outro + 0.1, x=1360, y=560, size=72, largura=600, moves=[ir(inveja, y=620, viagem=0.6)]),
            fonte("fonte", "Rousseau, Discurso sobre a desigualdade (1755), parte II; SEP"),
        ])

    def s17_titulo(t0: float, dur: float) -> dict:
        return titulo(*kw("S17", 1))

    def s17_regua(t0: float, dur: float) -> dict:
        d = rel(t0)
        alegria, conquista = d(r.w("S17", 2, "alegria")), d(r.w("S17", 2, "conquista"))
        pret, sobem, acostuma = d(r.w("S17", 3, "pretensões")), d(r.w("S17", 3, "sobem")), d(r.w("S17", 4, "acostuma"))
        # DESVIO: o ponto do narrador continua pêssego em "acostuma" (a régua não tem a marca comum); a segunda régua nasce
        # na altura dele. O rótulo "pretensões" é uma frase que acompanha o topo (o `topLabel` entraria desde o começo).
        return stage([
            regua(0, 560, [(0, 3), (alegria, 6), (sobem, 8)], [(0, 12), (alegria, 13), (sobem, 14), (acostuma, 15)],
                  sparks=[conquista], second={"atSec": acostuma, "mark": 8}),
            frase("pretensoes", "pretensões", pret, x=736, y=y_topo(13), size=30, largura=300, align="left",
                  moves=[ir(sobem, y=y_topo(14), viagem=0.5), ir(acostuma, y=y_topo(15), viagem=0.5)]),
            fonte("fonte", F_SAUNDERS_III),
        ])

    def numero12(t0: float, dur: float) -> dict:
        # DESVIO: a fonte vai no `note` do número (a cena `number` não tem camada de fonte).
        return {"type": "number", "value": 12, "suffix": " mil", "label": "adultos britânicos acompanhados de 1997 a 2004", "note": F_BOYCE}

    def s18_s20(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda i, k: d(r.p(i, k))  # noqa: E731
        w = lambda i, k, s: d(r.w(i, k, s))  # noqa: E731
        s19, s20 = d(ini["S19"]), d(ini["S20"])
        posicao = w("S18", 3, "posição")
        sentia = w("S19", 4, "sentia")
        cursor = [{"atSec": p("S19", 3) + 0.3, "level": 0.5}, {"atSec": sentia, "level": 0.3}, {"atSec": sentia + 0.7, "level": 0.7},
                  {"atSec": sentia + 1.4, "level": 0.4}, {"atSec": sentia + 2.1, "level": 0.55},
                  {"atSec": w("S19", 5, "humor"), "level": 0.6}]
        fila_fechada = [{"index": n, "states": [{"atSec": w("S20", 2, "fora"), "state": "fechado"}]} for n in range(7) if n != 4]
        return stage([
            {"kind": "dial", "id": "medidor", "atSec": 0, "x": 1450, "y": 520, "label": "satisfação com a vida", "offAtSec": s19},
            {"kind": "queue", "id": "fila", "atSec": p("S18", 3), "x": 700, "y": 560, "scale": 0.55, "lit": 4, "offAtSec": s19},
            # DESVIO: a linha-guia é um caminho reto com o texto em cima (o palco não tem `Callout`).
            caminho("guia", "M 10 30 L 350 30", 1030, 470, 360, 60, posicao, off=s19),
            frase("guia-texto", "posição no grupo", posicao + 0.2, x=1030, y=420, size=30, largura=340, off=s19),
            chave("kw-quantia", "S18", 4, p("S18", 4), off=s19),
            fonte("fonte-s18", F_BOYCE, 0, s19),
            # DESVIO: o cartão "ganhar mais" é texto com contorno desenhado (`path`), sem `LabelBox`.
            frase("ganhar", "ganhar mais", s19 + 0.2, y=540, size=64, largura=500, off=p("S19", 2)),
            caminho("ganhar-cartao", CARTAO_GANHAR, 960, 540, 470, 140, s19, off=p("S19", 2)),
            caminho("ganhar-seta", "M 30 150 V 10 M 30 10 L 8 40 M 30 10 L 52 40", 1260, 520, 60, 160, w("S19", 1, "ajude"), off=p("S19", 2)),
            # DESVIO: sem o contorno dos EUA (não há os dados do Natural Earth no projeto nem mapa no palco): uma fila de
            # cartões com "americanos empregados", da própria fala.
            *[pessoa(f"americano{n}", 560 + n * 200, 500, p("S19", 2) + n * 0.12, scale=0.8, off=p("S19", 3)) for n in range(5)],
            frase("americanos", "americanos empregados", p("S19", 2) + 0.5, y=720, size=48, largura=900, off=p("S19", 3)),
            {"kind": "phone", "id": "celular", "atSec": p("S19", 3), "x": 1300, "y": 560, "slider": cursor, "offAtSec": s20},
            icone("relogio", "clock", 1300, 90, p("S19", 4), scale=0.9, off=s20),
            caminho("renda", "M 10 30 H 840 M 840 30 L 810 10 M 840 30 L 810 50", 625, 820, 850, 60, w("S19", 5, "renda"), draw=1.0, off=s20),
            frase("renda-texto", "renda", w("S19", 5, "renda") + 0.3, x=625, y=760, size=36, largura=300, off=s20),
            chave("kw-pouco", "S19", 6, p("S19", 6), x=620, y=400, size=76, largura=900, off=s20),
            fonte("fonte-s19", "Killingsworth, Kahneman e Mellers, PNAS, 2023", s19, s20),
            {"kind": "queue", "id": "fila-volta", "atSec": s20, "x": 700 + 260, "y": 560, "scale": 0.55, "lit": 4, "instant": True,
             "swaps": [{"atSec": w("S20", 1, "outros"), "a": 3, "b": 4}], "cards": fila_fechada},
            fonte("fonte-s20", F_BOYCE, s20),
        ])

    def s20_sala(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S20", k))  # noqa: E731
        medo = d(r.w("S20", 5, "medo"))
        # Troca de fidelidade aceita (S20.3): só o aluno com "?"; os outros fechados.
        aluno = {"row": 2, "col": 3, "marks": [{"atSec": 0, "mark": "?"}]}
        # DESVIO: "medo" vai num balão de pensamento ao lado do aluno, não dentro do cartão (o cartão da sala não tem
        # miolo com texto); "os outros entenderam" é frase ao lado do balão (o balão do kit leva até 12 caracteres).
        # DESVIO: sem as linhas de olhar batendo nas hachuras (S20.7).
        return stage([
            sala_camada(instant=True, cards=[aluno, *cartoes_sala("fechado", 0)], moves=[ir(p(8), y=650, scale=0.8, viagem=0.5)]),
            frase("experimento", "experimento", p(4), x=1640, y=300, size=40, largura=360, off=p(8)),
            icone("pensamento", "thought", 1240, 470, medo, scale=1.3, off=p(8)),
            frase("medo", "medo", medo + 0.3, x=1240, y=465, size=32, largura=140, off=p(6)),
            frase("entenderam", "os outros entenderam", p(6) + 0.2, x=1560, y=470, size=32, largura=380, off=p(8)),
            chave("kw-pluralistica", "S20", 8, p(8) + 0.3),
            fonte("fonte", F_MILLER),
        ], camera=[cam(p(4), 1.25, "sala.aluno", 1.0), cam(p(8), 1.0, viagem=0.5)])

    def s21(t0: float, dur: float) -> dict:
        d = rel(t0)
        p3 = d(r.p("S21", 3))
        # DESVIO: a câmera não recua (zoom mínimo 1): a figura encolhe e as outras entram em volta; o pêssego some com a
        # troca por uma figura igual em contorno.
        return stage([
            figura("eu", 960, 560, 0, scale=0.9, expr=[(0, "neutral")], look=(-0.4, 0.5),
                   moves=[ir(p3, y=520, scale=0.55, viagem=1.0)], off=p3 + 1.0),
            figura("eu-contorno", 960, 520, p3 + 1.0, scale=0.55, look=(-0.4, 0.5), cinza=True, instant=True),
            *[figura(f"outro{n}", x, 520, p3 + 0.2 + n * 0.15, scale=0.55, look=(-0.4, 0.5), cinza=True, quem=FIGURANTES[n])
              for n, x in enumerate((560, 760, 1160, 1360))],
            chave("kw-posicao", "S21", 2, d(r.p("S21", 2)), off=p3),
            frase("eu-sou", "eu sou…", 0.4, y=900, size=56, off=p3 + 0.3),
            frase("alguem", "alguém na minha posição pensaria…?", p3 + 0.4, y=900, size=56),
        ])

    def s22_s23(t0: float, dur: float) -> dict:
        d = rel(t0)
        w = lambda i, k, s: d(r.w(i, k, s))  # noqa: E731
        outra, proprio, sumia = w("S22", 2, "outra"), w("S22", 3, "próprio"), w("S22", 5, "sumia")
        terceira, s23 = w("S22", 4, "terceira"), d(ini["S23"])
        menor = w("S23", 2, "menor")
        blocos = [{"atSec": outra, "side": "left"}, {"atSec": outra + 0.25, "side": "left"}, {"atSec": outra + 0.5, "side": "left"},
                  {"atSec": proprio, "side": "right"}, {"atSec": sumia - 0.4, "side": "right"}, {"atSec": sumia - 0.15, "side": "right"}]
        return stage([
            {"kind": "balance", "id": "balanca", "atSec": 0, "x": 560, "y": 600, "scale": 0.75,
             "leftLabel": "problema de outra pessoa", "rightLabel": "o próprio", "blocks": blocos,
             "angles": [{"atSec": outra + 0.3, "degrees": -10}, {"atSec": proprio + 0.2, "degrees": -7}, {"atSec": sumia, "degrees": -1}],
             "moves": [ir(s23, 230, 190, 0.3)], "offAtSec": d(r.p("S23", 3))},
            chave("kw-sabedoria", "S22", 2, d(r.p("S22", 2)), x=1450, y=400, size=84, largura=800, off=s23),
            frase("eu-cracha", "eu", d(r.p("S22", 4)), x=860, y=370, size=48, largura=120, off=terceira),
            icone("cracha", "badge", 860, 370, terceira, label="ele", off=s23),
            caminho("moldura", "M 4 4 H 756 V 456 H 4 Z", 1000, 600, 760, 460, d(r.p("S23", 1))),
            {**pessoa("traicao1", 860, 590, d(r.p("S23", 1)) + 0.2, label="traição imaginada", estados=[(d(r.p("S23", 1)) + 0.2, "tracejado")], scale=0.85)},
            {**pessoa("traicao2", 1140, 590, d(r.p("S23", 1)) + 0.4, label="traição imaginada", estados=[(d(r.p("S23", 1)) + 0.4, "tracejado")], scale=0.85)},
            pessoa("menor", 1560, 600, menor, label="menor"),
            # Troca de fidelidade aceita (S23.2): círculo tracejado no lugar do `Marker`.
            caminho("circulo-menor", "M 10 150 A 130 140 0 1 0 270 150 A 130 140 0 1 0 10 150 Z", 1560, 610, 280, 300, menor + 0.4, dash="dashed"),
            chave("kw-pista", "S23", 3, d(r.p("S23", 3)), size=76, largura=1300),
            fonte("fonte", "Grossmann e Kross, Psychological Science, 2014"),
        ])

    marcas: list[Marca] = [
        ("s15-titulo", 0.0, s15_titulo),
        ("s15-s16-rousseau", r.p("S15", 2), s15_s16),
        ("s17-titulo", ini["S17"], s17_titulo),
        ("s17-regua", r.p("S17", 2), s17_regua),
        ("s18-numero", ini["S18"], numero12),
        ("s18-s20-fila", r.p("S18", 2), s18_s20),
        ("s20-sala", r.p("S20", 3), s20_sala),
        ("s21-posicao", ini["S21"], s21),
        ("s22-s23-balanca", ini["S22"], s22_s23),
    ]
    return montar_cenas(marcas, r.fim), r.fim


def bloco4() -> tuple[list[dict], float]:
    ids = ["S24", "S25", "S26", "S27"]
    r = Relogio(ids)
    ini = r.ini

    def s24_s26(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda i, k: d(r.p(i, k))  # noqa: E731
        w = lambda i, k, s: d(r.w(i, k, s))  # noqa: E731
        s25, s26 = d(ini["S25"]), d(ini["S26"])
        primeiro, dar, tirar = w("S24", 3, "primeiro"), w("S24", 5, "dar"), w("S24", 5, "tirar")
        usar = w("S26", 3, "usar")
        tres = {"kind": "columns", "id": "tres", "atSec": 0, "x": 960, "y": 580, "scale": 0.85,
                "columns": [{"title": "é", "states": [{"atSec": 0, "state": "aceso"}]},
                            {"title": "tem", "states": [{"atSec": 0, "state": "aceso"}, {"atSec": w("S24", 1, "tem"), "state": "apagado"}]},
                            {"title": "como os outros veem", "states": [{"atSec": 0, "state": "aceso"}, {"atSec": w("S24", 1, "veem"), "state": "apagado"}]}],
                "offAtSec": primeiro}
        # DESVIO: o pódio entra no lugar das colunas, com "é" no degrau do meio (o mais alto do pódio do kit); não há a
        # subida animada da coluna.
        podio = {"kind": "columns", "id": "podio", "atSec": primeiro, "x": 960, "y": 580, "scale": 0.85, "podium": True, "instant": True,
                 "columns": [{"title": "tem", "states": [{"atSec": primeiro, "state": "apagado"}]},
                             {"title": "é", "states": [{"atSec": primeiro, "state": "aceso"}]},
                             {"title": "como os outros veem", "states": [{"atSec": primeiro, "state": "apagado"}]}],
                 "offAtSec": p("S24", 4)}
        teatro = {"kind": "theater", "id": "teatro", "atSec": s25, "x": 960, "y": 560, "scale": 0.95,
                  "openAtSec": w("S25", 1, "teatro"),
                  # Os três papéis são figurantes em pixel (troca do elenco, 2026-12-04): Ana, Duda e Caio.
                  "figures": [{"slot": n, "assetId": ("ana", "duda", "caio")[n], "atSec": w("S25", 2, palavra), "prop": prop, "propAt": onde, "propAtSec": w("S25", 2, palavra) + 0.3,
                               "label": "papel", "labelAtSec": w("S25", 3, "papel")}
                              for n, (palavra, prop, onde) in enumerate((("príncipe", "crown", "head"), ("ministro", "medal", "chest"), ("criado", "tray", "hand")))],
                  "moves": [ir(p("S25", 4), y=640, scale=0.8)], "offAtSec": s26}
        return stage([
            tres, podio,
            chave("kw-pessoa-e", "S24", 2, p("S24", 2) + 0.2, size=84, off=p("S24", 4)),
            figura("eu", 700, 600, p("S24", 4), expr=[(p("S24", 4), "neutral")], off=s25),
            *coluna_e("", 1150, 560, p("S24", 4), off=s25),
            caminho("seta-dar", "M 10 30 H 1440 M 1440 30 L 1410 10 M 1440 30 L 1410 50", 1030, 160, 1450, 60, dar, draw=0.8, off=dar + 1.6),
            frase("dar", "dar", dar + 0.1, x=330, y=110, size=36, largura=200, off=dar + 1.6),
            caminho("seta-tirar", "M 10 30 H 390 M 390 30 L 360 10 M 390 30 L 360 50", 1550, 600, 400, 60, tirar, draw=0.6, off=tirar + 1.4),
            frase("tirar", "tirar", tirar + 0.1, x=1560, y=545, size=36, largura=200, off=tirar + 1.4),
            fonte("fonte", F_SCHOP),
            # DESVIO: os três bonecos do teatro não passam a `worried` em "aflição" (o `theater` não tem expressão).
            teatro,
            chave("kw-aflicao", "S25", 4, p("S25", 4) + 0.2, size=76, off=s26),
            *coluna_e("-2", 1050, 560, s26, draw=0, moves=[ir(usar, x=1350, viagem=1.2)]),
            icone("aviso", "warning", 1270, 250, s26 + 0.3, scale=0.7, off=p("S26", 3)),
            # DESVIO: as "duas mãos vazias" são a pose `open` da figura; "conduz" é a figura andando com a ponta do braço
            # perto da coluna (o boneco não segura nada).
            figura("eu-2", 650, 600, s26, instant=True, expr=[(s26, "neutral")],
                   poses=[(w("S26", 2, "mãos"), "open"), (w("S26", 2, "mãos") + 1.0, "rest"), (p("S26", 3), "point")],
                   walk=[(usar, usar + 1.2)], moves=[ir(usar, x=950, viagem=1.2)]),
            chave("kw-personalidade", "S26", 4, p("S26", 4), size=80),
        ])

    def s27(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S27", k))  # noqa: E731
        cumprir, burro, ruim = d(r.w("S27", 6, "cumprir")), d(r.w("S27", 3, "burro")), d(r.w("S27", 4, "ruim"))
        nx, ny = narrador(BAIXA)
        # DESVIO: o anel é traço preto (o `path` não tem cor) e sai em "ruim", em vez de perder a cor; sem as linhas de
        # olhar da S27.5 (a mesa não tem olhar).
        return stage([
            mesa_camada(lugar=BAIXA, talk=[{"atSec": 0.3, "toAtSec": cumprir, "everySec": 0.3},
                                           {"atSec": cumprir, "toAtSec": dur, "everySec": 0.3, "skip": []}]),
            chave("kw-burro", "S27", 3, p(3) + 0.3, off=p(4)),
            caminho("anel", "M 10 120 A 95 110 0 1 0 200 120 A 95 110 0 1 0 10 120 Z", nx, ny, 210, 240, burro, off=ruim),
        ], camera=[cam(p(2), 1.25, "mesa.narrador", 1.0), cam(p(3), 1.0, viagem=0.5)])

    marcas: list[Marca] = [("s24-s26-o-que-se-e", 0.0, s24_s26), ("s27-mesa", ini["S27"], s27)]
    return montar_cenas(marcas, r.fim), r.fim


def fecho() -> tuple[list[dict], float]:
    ids = ["S28", "S29", "S30", "S31", "S32", "S33"]
    r = Relogio(ids)
    ini = r.ini
    cauda = json.loads((EP / "music.json").read_text(encoding="utf-8")).get("end_tail_ms", 0) / 1000
    fim = round(r.fim + cauda, 3)

    def s28(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S28", k))  # noqa: E731
        conversar = d(r.w("S28", 2, "conversar"))
        # DESVIO: o lote `fecho` usa `wobble: "low"` (o tremor é do lote inteiro): a pausa não fica com o traço parado
        # do plano. Entradas lentas (0,8 s) e nada de câmera. O "188" é `text` grande no palco, sem a cena `number`, para
        # ficar até o fim com a frase da S28.6 por cima.
        return stage([
            icone("balao1", "speech", 860, 450, 0.3, scale=1.8, draw=0.8),
            icone("balao2", "speech", 1300, 470, conversar, scale=1.8, draw=0.8, moves=[ir(conversar, x=1060, viagem=0.8)]),
            {"kind": "lower_third", "id": "tarja", "atSec": p(3), "name": "CVV", "role": "Centro de Valorização da Vida", "side": "left",
             "exitAtSec": p(5)},
            icone("relogio24", "clock24", 1320, 300, p(4), scale=1.2, draw=0.8),
            frase("cvv-188", "188", p(5), hi="188", y=650, size=160, largura=600),
            frase("cvv-rotulo", "CVV, 24 horas por dia, sem custo de ligação", p(5) + 0.3, y=820, size=38, largura=1100),
            chave("kw-comparacoes", "S28", 6, p(6), y=140, size=72),
            fonte("fonte", "CVV, página oficial", p(3), lado="right"),
        ])

    def s29_s30(t0: float, dur: float) -> dict:
        d = rel(t0)
        quietas, acho = d(r.w("S29", 2, "quietas")), d(r.w("S30", 1, "acho"))
        pisca = [(0.0, "?"), (acho, None), (acho + 0.35, "?"), (acho + 0.8, None), (acho + 1.15, "?")]
        # Troca de fidelidade aceita (S29–S31): os colegas em tracejado (talvez), não acesos.
        # DESVIO: o "?" dos colegas sai cheio (o selo não tem versão tracejada).
        return stage([
            mesa_camada(lugar=BAIXA, memory=[{"atSec": 0, "on": True}],
                        seats=[{"seat": 5, "marks": [{"atSec": t, "mark": m} for t, m in pisca]},
                               *({"seat": s, "states": [{"atSec": quietas + n * 0.27, "state": "tracejado"}],
                                  "marks": [{"atSec": acho + 0.3, "mark": "?"}]} for n, s in enumerate(TALVEZ))]),
            chave("kw-mesma", "S29", 3, d(r.p("S29", 3)), off=d(ini["S30"])),
        ])

    def s30_sala(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S30", k))  # noqa: E731
        # DESVIO: a miniatura rabiscada é um cartão pequeno com um rabisco em `path` por cima, dentro do ícone de balão;
        # as molduras dos vizinhos não ficam "lisas" em "fachada" (o tremor é do estilo, não do cartão).
        return stage([
            sala_camada(instant=True, cards=[{"row": 2, "col": 3, "marks": [{"atSec": 0, "mark": "?"}]}, *cartoes_sala("fechado", 0)],
                        moves=[ir(p(4), y=650, scale=0.8, viagem=0.5)]),
            icone("pensamento", "thought", 1320, 420, p(3) + 0.2, scale=1.8, off=p(4)),
            pessoa("mini-aluno", 1320, 410, p(3) + 0.5, scale=0.45, off=p(4)),
            caminho("rabisco", "M 5 20 L 80 30 L 10 45 L 85 55 L 15 70 L 80 80", 1320, 405, 90, 90, p(3) + 0.9, draw=0.5, off=p(4)),
            chave("kw-fachada", "S30", 4, p(4) + 0.3, size=72),
            fonte("fonte", F_MILLER),
        ])

    def s31_mesa(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S31", k))  # noqa: E731
        nx, ny = narrador(MESA)
        fecha = [{"seat": s, "states": ([{"atSec": 0, "state": "tracejado"}] if s in TALVEZ else []) +
                  [{"atSec": p(4) + 0.3 + n * 0.15, "state": "fechado"}]} for n, s in enumerate(OUTROS)]
        return stage([
            mesa_camada(instant=True, memory=[{"atSec": 0, "on": True}], seats=fecha,
                        moves=[ir(p(2), *MINI, viagem=0.6), ir(p(3), *MESA, viagem=0.6)]),
            # Rima com a S02: a mesma frase, a miniatura no canto e o mesmo sublinhado.
            frase("pergunta", *kw("S02", 1)[:1], p(2) + 0.3, hi="menor", y=380, size=92, sub="menor", sub_at=p(2) + 1.0, off=p(3)),
            # DESVIO: "medo" num balão de pensamento ao lado do narrador, não dentro do cartão (a mesa não tem miolo com texto).
            icone("pensamento", "thought", nx + 170, ny - 150, d(r.w("S31", 3, "medo")), scale=1.1, off=p(4) + 0.5),
            frase("medo", "medo", d(r.w("S31", 3, "medo")) + 0.3, x=nx + 170, y=ny - 155, size=30, largura=120, off=p(4) + 0.5),
            fonte("fonte", F_MILLER),
        ], camera=[cam(p(3) + 0.6, 1.5, "mesa.narrador", 0.8), cam(p(4), 1.0, viagem=0.8)])

    def s31_colunas(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S31", k))  # noqa: E731
        relativos, pret, sobem = d(r.w("S31", 6, "relativos")), d(r.w("S31", 7, "pretensões")), d(r.w("S31", 7, "sobem"))
        absoluto = d(r.w("S31", 8, "absoluto"))
        rx = 450
        return stage([
            {"kind": "columns", "id": "relativo", "atSec": 0, "x": 1000, "y": 580, "scale": 0.85,
             "columns": [{"title": "tem", "sub": "relativo", "subAtSec": relativos, "states": [{"atSec": 0, "state": "aceso"}]},
                         {"title": "como os outros veem", "sub": "relativo", "subAtSec": relativos, "states": [{"atSec": 0, "state": "aceso"}]}],
             "moves": [ir(p(7), x=1350, scale=0.65)]},
            regua(p(7), rx, [(p(7), 6), (sobem, 8)], [(p(7), 13), (sobem, 15)], sparks=[p(7) + 0.2], instant=True, offAtSec=p(8)),
            frase("pretensoes", "pretensões", pret, x=rx + 176, y=y_topo(13), size=30, largura=300, align="left",
                  moves=[ir(sobem, y=y_topo(15), viagem=0.5)], off=p(8)),
            *coluna_e("", 700, 580, p(8)),
            frase("absoluto", "absoluto", absoluto, x=700, y=380, size=30, largura=300),
            chave("kw-absoluto", "S31", 8, p(8) + 0.2),
            fonte("fonte-1", F_SCHOP, 0, p(7)),
            fonte("fonte-2", F_SAUNDERS_III, p(7), p(8)),
            fonte("fonte-3", F_SCHOP, p(8)),
        ])

    def s32(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S32", k))  # noqa: E731
        fato, rum = d(r.w("S32", 2, "fato")), d(r.w("S32", 2, "ruminação"))
        return stage([
            mesa_camada(instant=True, memory=[{"atSec": 0, "on": True}],
                        seats=[{"seat": 5, "marks": [{"atSec": t, "mark": m} for t, m in ((0.0, "?"), (0.6, None), (0.95, "?"), (1.5, None), (1.85, "?"))]}],
                        offAtSec=p(2)),
            {"kind": "columns", "id": "fato", "atSec": p(2), "x": 960, "y": 560, "scale": 0.85, "staggerSec": 0.2,
             "columns": [{"title": "fato"}, {"title": "ruminação"}],
             "drops": [{"atSec": fato, "column": 0, "text": "não conhecia o assunto"}, {"atSec": rum, "column": 1, "text": "eu sou burro"},
                       {"atSec": rum + 0.3, "column": 1, "text": "todo mundo percebeu"}],
             "offAtSec": p(3)},
            figura("eu", 960, 520, p(3), scale=0.55, expr=[(p(3), "neutral")], look=(-0.4, 0.5), off=p(3) + 0.9),
            figura("eu-contorno", 960, 520, p(3) + 0.9, scale=0.55, look=(-0.4, 0.5), cinza=True, instant=True),
            *[figura(f"outro{n}", x, 520, p(3) + 0.3 + n * 0.1, scale=0.55, look=(-0.4, 0.5), cinza=True, quem=FIGURANTES[n])
              for n, x in enumerate((560, 760, 1160, 1360))],
            frase("eu-sou", "eu sou…", p(3), y=900, size=56, off=p(3) + 0.6),
            frase("alguem", "alguém na minha posição pensaria…?", p(3) + 0.7, y=900, size=56),
        ])

    def s33(t0: float, dur: float) -> dict:
        d = rel(t0)
        p = lambda k: d(r.p("S33", k))  # noqa: E731
        todo, agradar = d(r.w("S33", 2, "todo")), d(r.w("S33", 4, "agradar"))
        fim_voz = d(r.fim)
        return stage([
            mesa_camada(lugar=BAIXA, talk=[{"atSec": todo, "toAtSec": p(5), "everySec": 0.25, "glyph": GLIFO, "glyphAtSec": todo}],
                        seats=[{"seat": 5, "arm": [{"atSec": agradar, "pose": "wave"}, {"atSec": agradar + 1.6, "pose": "down"}]}],
                        moves=[ir(p(5), 520, 600, 0.5)], offAtSec=fim_voz + 0.5),
            chave("kw-quieto", "S33", 3, p(3), off=p(4)),
            # A moldura do elemento de vídeo da tela final (posição a conferir no Studio, gate 4).
            caminho("tela-final", "M 4 4 H 796 V 446 H 4 Z", 1410, 515, 800, 450, p(5), draw=0.8),
            frase("proximo", "Por que ser bonzinho não te protege, segundo Montaigne", d(r.w("S33", 6, "bonzinho")),
                  x=1410, y=840, size=42, largura=800),
        ])

    marcas: list[Marca] = [
        ("s28-cvv", 0.0, s28),
        ("s29-s30-mesa", ini["S29"], s29_s30),
        ("s30-sala", r.p("S30", 2), s30_sala),
        ("s31-mesa", ini["S31"], s31_mesa),
        ("s31-colunas", r.p("S31", 5), s31_colunas),
        ("s32-metodo", ini["S32"], s32),
        ("s33-convite", ini["S33"], s33),
    ]
    return montar_cenas(marcas, fim), fim


LOTES = {"abertura": abertura, "bloco1": bloco1, "bloco2": bloco2, "bloco3": bloco3, "bloco4": bloco4, "fecho": fecho}
ESTILO = {"style": "line-art", "styleOverrides": {"bg": "cream", "wobble": "low"}}


def montar(lote: str) -> None:
    cenas, fim = LOTES[lote]()
    out = EP / "kit" / "lotes" / lote
    out.mkdir(parents=True, exist_ok=True)
    usados = {c["assetId"] for cena in cenas for c in cena.get("layers", []) if c.get("kind") == "pixel_actor"}
    usados |= {f["assetId"] for cena in cenas for c in cena.get("layers", []) if c.get("kind") == "theater"
               for f in c.get("figures", []) if f.get("assetId")}
    assets = {a: {"kind": "pixel_actor", "path": ELENCO[a]} for a in sorted(usados)}
    content = {"version": 2, "format": "landscape-hd", "fps": 30, **ESTILO, "assets": assets, "scenes": cenas}
    (out / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    t, linhas = 0.0, []
    for c in cenas:
        linhas.append(f"{t:7.2f}s  {c['id']}  ({c['durationSec']:.2f} s)")
        t += c["durationSec"]
    linhas.append(f"total {t:.2f} s (voz e cauda {fim:.2f} s)")
    (out / "planos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"== {lote}: {len(cenas)} cenas do kit, {t:.2f} s")


def main() -> None:
    alvo = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for lote in (LOTES if alvo == "todos" else [alvo]):
        montar(lote)
    if ESTIMADAS:
        print(f"duração estimada a {PPM_RESERVA} ppm (sem WAV): {', '.join(sorted(set(ESTIMADAS)))}")


if __name__ == "__main__":
    main()
