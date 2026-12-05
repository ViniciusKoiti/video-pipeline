"""Lotes do ser-bom-custa-caro em pixel art, para o motion-video do kit (cena `pixel_stage` e títulos `headline`).

Segue o `plano-animacao.md` validado pelo dono em 2026-11-24 (a tabela cena a cena é a especificação) e o molde do
`ainda-nao-adulto/kit/`. Kit: `~/projetos/motion-kit` na main 6fd2bc7 (kit 0.28.0, motion-video 0.22.0).

Lotes (os do plano, seção "Riscos"):

- `abertura` (S01–S03), `bloco1` (S04–S12), `retomada` (S13–S16), `livro` (S17–S26), `painel` (S27–S39),
  `virada` (S40–S46) e `fecho` (S47–S52, com a tela final e a cauda de 9 s do `music.json`).

Os tempos saem dos WAVs reais de `voice/paced/` (um por cena; na S33, S35 e S50, o mais recente por mtime): cada cena
começa na soma das durações anteriores do lote, e cada plano entra na posição da âncora na fala, proporcional à
duração da cena. Os tempos de dentro de uma cena do kit saem do início real dela (`fila` empurra a cena seguinte
quando um título precisa de mais tempo que a fala dá). Uso, da raiz do auto-play:

    python3 -I data/episodes/ser-bom-custa-caro/kit/montar_lotes.py abertura   # ou bloco1, retomada, livro, ...
    python3 -I data/episodes/ser-bom-custa-caro/kit/montar_lotes.py todos

Kit 0.29.0 (main 40525ec): as peças P14–P22 entraram no lugar dos planos B (marcadas com `# Pnn`). P23 e P24
ficam no plano B que o plano recomenda (`# PLANO B: P23`, `# PLANO B: P24`).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

EP = Path(__file__).resolve().parents[1]
CENAS = {s["id"]: s for s in json.loads((EP / "scenes.json").read_text(encoding="utf-8"))["scenes"]}
ASSETS = {
    "protagonista": {"kind": "pixel_actor", "path": "pixel/protagonista/poses.json"},
    "protagonista_rosto": {"kind": "pixel_portrait", "path": "pixel/protagonista/retrato.json"},
    "maquiavel": {"kind": "pixel_actor", "path": "pixel/maquiavel/poses.json"},
    "maquiavel_rosto": {"kind": "pixel_portrait", "path": "pixel/maquiavel/retrato.json"},
    "dostoievski": {"kind": "pixel_actor", "path": "pixel/dostoievski/poses.json"},
    "dostoievski_rosto": {"kind": "pixel_portrait", "path": "pixel/dostoievski/retrato.json"},
    "principe": {"kind": "pixel_actor", "path": "pixel/principe/poses.json"},
    "principe_vazio": {"kind": "pixel_actor", "path": "pixel/principe-vazio/poses.json"},
    **{f"figurante_{n}": {"kind": "pixel_actor", "path": f"pixel/figurantes/{n}.json"} for n in ("ana", "beto", "caio", "duda")},
}

# --- Tempo -------------------------------------------------------------------------------------------------------


def fala(i: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", CENAS[i]["narration"])).strip()


_DUR: dict[str, float] = {}


def duracao(i: str) -> float:
    """A cópia com cadência mais recente da cena (por mtime), a que o render usa."""
    if i not in _DUR:
        wavs = sorted((EP / "voice" / "paced").glob(f"{i}-chatterbox_modal-*.wav"), key=lambda p: p.stat().st_mtime)
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wavs[-1])],
                             capture_output=True, text=True, check=True)
        _DUR[i] = round(float(out.stdout), 3)
    return _DUR[i]


class Relogio:
    """Onde cada cena começa no lote e em que segundo do lote cai uma âncora (texto ou plano do `scenes.json`)."""

    def __init__(self, ids: list[str]) -> None:
        self.ini, t = {}, 0.0
        for i in ids:
            self.ini[i], t = round(t, 3), t + duracao(i)
        self.fim = round(t, 3)

    def em(self, i: str, ancora: str) -> float:
        texto = fala(i)
        pos = texto.find(ancora)
        if pos < 0:
            raise SystemExit(f"{i}: âncora {ancora!r} fora da fala {texto!r}")
        return round(self.ini[i] + duracao(i) * pos / len(texto), 2)

    def p(self, i: str, k: int) -> float:
        """O começo do plano k (1 = o primeiro) da cena i, pela âncora do `scenes.json`."""
        return self.em(i, CENAS[i]["shots"][k - 1]["anchor"])


BRANCA = -1.0  # folha sem linhas: as linhas só começariam no último quadro (o kit exige começar antes do fim)


def em_branco(cena: dict, dur: float) -> dict:
    for camada in cena.get("layers", []):
        if camada.get("revealAtSec") == BRANCA:
            camada.update(revealAtSec=round(dur - 0.1, 2), revealSec=5)
    return cena


def cortes(marcas: list[tuple[str, float, dict]], fim: float) -> list[dict]:
    cenas = []
    for n, (cid, ini, cena) in enumerate(marcas):
        fim_cena = marcas[n + 1][1] if n + 1 < len(marcas) else fim
        dur = round(fim_cena - ini, 2)
        cenas.append({"id": cid, **em_branco(cena, dur), "durationSec": dur})
    return cenas


def minimo(cena: dict) -> float:
    """Título digitado: 6 quadros, 2 por letra e 1 s de leitura (o mínimo do episódio 1)."""
    if cena["type"] == "headline":
        return round((6 + 2 * len(cena["text"]) + 30) / 30 + 0.07, 2)
    return 1.0


def fila(marcas: list[tuple], fim: float) -> list[dict]:
    """Cada cena fica pelo menos o seu mínimo; se não cabe até a âncora seguinte, a seguinte começa depois. Marca:
    (id, início, cena) ou (id, início, cena, mínimo); a cena pode ser uma função do início real."""
    certas, antes = [], None
    for cid, ini, cena, *resto in marcas:
        if antes is not None:
            ini = max(ini, round(antes[0] + antes[1], 2))
        if callable(cena):
            cena = cena(ini)
        certas.append((cid, ini, cena))
        antes = (ini, resto[0] if resto else minimo(cena))
    if certas[-1][1] + antes[1] > fim + 0.01:
        print(f"aviso: {certas[-1][0]} fica com {fim - certas[-1][1]:.2f} s, menos que {antes[1]:.2f} s")
    return cortes(certas, fim)


def em_quadros(cenas: list[dict], fim: float, fps: int = 30) -> list[dict]:
    """Cada corte no quadro mais perto do seu segundo e o último no fim: o lote tem os quadros da fala."""
    t, antes, certas = 0.0, 0, []
    for n, c in enumerate(cenas):
        t += c["durationSec"]
        q = round(fim * fps) if n == len(cenas) - 1 else round(t * fps)
        certas.append({**c, "durationSec": round((q - antes) / fps, 4)})
        antes = q
    return certas


def rel(t0: float):
    """Segundos de dentro da cena que começa em t0."""
    return lambda t: round(max(0.0, t - t0), 2)


# --- Peças comuns ------------------------------------------------------------------------------------------------


def titulo(texto: str, destaque: str | None = None) -> dict:
    return {"type": "headline", "text": texto, **({"highlight": destaque} if destaque else {})}


def kw(i: str, k: int) -> dict:
    """O título da `keyword` (ou o texto do plano) k da cena i, literal do `scenes.json`."""
    shot = CENAS[i]["shots"][k - 1]
    return titulo(shot["text"], shot.get("highlight"))


def stage(camadas: list[dict], paleta: str = "night", camera: list[dict] | None = None, livro: bool = False,
          grade: list[int] | None = None, **campos) -> dict:
    cena = {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": paleta}], **campos, "layers": camadas}
    if grade:
        cena["grid"] = grade
    if camera:
        cena["camera"] = camera
    if livro:
        # Duas marcas iguais no 0: com uma só, o kit vira a página do mundo para o livro no começo de CADA cena (visto no
        # review). A segunda parte da primeira e não há virada; a única virada é a da S16.2.
        cena["registers"] = [{"atSec": 0, "register": "book"}, {"atSec": 0, "register": "book"}]
    return cena


def zoom(z: int, foco: str | None = None, at: float = 0.0) -> dict:
    return {"atSec": at, "zoom": z, **({"focus": foco} if foco else {})}


# Mesa do escritor: o `flat` escuro da prova do kit (pixel-escritor.json).
MESA_COR = "#120e14"
MESA_FUNDO = {"kind": "flat", "color": MESA_COR, "low": "#0c0a0e", "floor": {"y": 330, "color": "#0e0b10", "line": "#1a1418"}}
LISO = {"kind": "flat", "color": MESA_COR, "low": "#0c0a0e"}  # o fundo da folha de perto, sem chão
ROSTO_FUNDO = {"kind": "flat", "color": "#1a1418", "low": "#120e12"}  # o fundo dos retratos dos pensadores
PRINCIPE_COR = "#2e3a5a"  # a capa de O PRÍNCIPE (a da prova do kit)
IDIOTA_COR = "#6a2e2a"  # a capa de O IDIOTA, a mesma nos dois mundos (o padrão do tome)


def mesa(era: str, vela: list[dict] | None = None, quem: str | None = None, pose: str = "write", poses: list[dict] | None = None,
         extras: list[dict] | None = None, glow: int | None = None, x: int = 320) -> list[dict]:
    """O fundo, o pensador (ANTES da mesa, para ela cobrir as pernas) e a mesa; `extras` vão por cima da mesa."""
    camadas: list[dict] = [MESA_FUNDO]
    if quem:
        camadas.append({"kind": "actor", "id": "pensador", "assetId": quem, "seatY": 262,
                        "poses": poses or [{"atSec": 0, "pose": pose, "x": 300}]})
    desk = {"kind": "writer_desk", "id": "mesa", "x": x, "y": 232, "width": 340, "height": 98, "era": era,
            "candle": vela or [{"atSec": 0, "state": "lit"}]}
    if glow is not None:
        desk["glow"] = glow
    return [*camadas, desk, *(extras or [])]


def folha(pid: str = "folha", titulo_: str | None = None, carimbo: str | None = None, carta: bool = False, **extra) -> dict:
    pg = {"kind": "page", "id": pid, "x": 320, "y": 180, "width": 200}
    if carta:
        pg["look"] = "letter"
    if titulo_:
        pg["title"] = titulo_
    if carimbo:
        pg["stamp"] = carimbo
    return {**pg, **extra}


def perto(*paginas: dict) -> dict:
    """A folha de perto, sobre o fundo escuro da mesa."""
    return stage([LISO, *paginas])


def retrato(asset: str, expressoes: list[dict], fundo: dict = ROSTO_FUNDO, **extra) -> dict:
    return stage([fundo, {"kind": "portrait", "assetId": asset, "expressions": expressoes, **extra}], grade=[160, 90])


def tomo(titulo_: str | None, cor: str, estados: list[dict], look: str = "lying", x: int = 330, y: int = 240, **extra) -> dict:
    """O livro. P14: no kit 0.29.0 o título não espelha mais; na virada da capa ele se comprime e fica ilegível por
    uns quadros. `titulo_` None dá a capa lisa, com a mesma cor e o mesmo tamanho."""
    if titulo_ is None:
        w, h = (64, 90) if look == "lying" else (76, 100)
        return {"kind": "tome", "id": "livro", "x": x, "y": y, "look": look, "width": w, "height": h, "color": cor, "states": estados, **extra}
    w, h = (64, 90) if look == "lying" else (76, 100)  # de pé, 76 de largura: O PRÍNCIPE não quebra no meio da palavra
    return {"kind": "tome", "id": "livro", "x": x, "y": y, "look": look, "width": w, "height": h, "title": titulo_,
            "color": cor, "states": estados, **extra}


def aberto_fechado(corte: float) -> list[dict]:
    """O IDIOTA aberto, com as páginas virando, e o corte seco para fechado. P14: no kit 0.29.0 o título não espelha
    mais, mas a cena que começa em `turning` ainda mostra, nos primeiros quadros, a capa virando com o título
    comprimido e ilegível (visto no review da S16.1). Por isso seguem duas camadas: a aberta sem título e a fechada,
    com o título, no corte."""
    return [{**tomo(None, IDIOTA_COR, [{"atSec": 0, "state": "turning"}], x=300), "offAtSec": corte},
            {**tomo("O IDIOTA", IDIOTA_COR, [{"atSec": 0, "state": "closed"}], x=300), "id": "livro_fechado", "atSec": corte}]


# Escritório: as posições da prova do kit (pixel-escritorio.json).
RELOGIO = {"kind": "wall_clock", "x": 484, "y": 70, "radius": 14, "ticking": False}


def ela_sentada() -> dict:
    return {"kind": "actor", "id": "prota", "assetId": "protagonista", "seatY": 260, "poses": [{"atSec": 0, "pose": "sit", "x": 300}]}


def mesa_dela(**extra) -> dict:
    return {"kind": "desk", "id": "mesa", "x": 300, "y": 250, **extra}


def beto(**extra) -> dict:
    return {"kind": "actor", "id": "beto", "assetId": "figurante_beto", "feetY": 340, "poses": [{"atSec": 0, "pose": "stand", "x": 470}], **extra}


def pode_deixar(at: float, off: float) -> dict:
    return {"kind": "balloon", "text": "PODE DEIXAR", "target": "prota", "scale": 2, "atSec": at, "offAtSec": off}


def close_dela(expressoes: list[dict], paleta: str, celular: bool = True, **extra) -> dict:
    return stage([{"kind": "office_close"},
                  {"kind": "portrait", "id": "ela", "assetId": "protagonista_rosto", **({"phone": True} if celular else {}),
                   "expressions": expressoes, **extra}], paleta=paleta, grade=[160, 90])


TODAS = [0, 1, 2, 3, 4, 5]

# Livro (registro `book`): o salão e o círculo do príncipe (as cores da prova do kit).
CIRCULO = {"kind": "light_circle", "id": "luz", "x": 330, "y": 322, "radius": 50, "dim": 0.5, "floor": "#5a3c26", "color": "#f2e0b0"}


def circulo(**extra) -> dict:
    return {**CIRCULO, **extra}


def principe(poses: list[dict] | None = None, x: int = 330, pid: str = "principe") -> dict:
    return {"kind": "actor", "id": pid, "assetId": "principe", "feetY": 326, "poses": poses or [{"atSec": 0, "pose": "stand", "x": x}]}


def gente(pid: str, quem: str, x: int, estados: list[dict] | None = None, flip: bool = False, feet: int = 322, **extra) -> dict:
    """Gente do romance, sem rosto: começa em silhueta (`dark`)."""
    est = [{"atSec": 0, "x": x, "pose": "stand", "light": "dark"}, *(estados or [])]
    return {"kind": "period_figure", "id": pid, "who": quem, "feetY": feet, **({"flip": True} if flip else {}), "states": est, **extra}


def balao(texto: str, alvo: str, at: float, off: float) -> dict:
    return {"kind": "balloon", "text": texto, "target": alvo, "scale": 2, "atSec": at, "offAtSec": off}


# Painel de dados: as cores da prova `balanca` do kit.
PAINEL_COR = "#1c1a2a"
PAINEL = {"kind": "flat", "color": PAINEL_COR, "low": "#16141f", "floor": {"y": 320, "color": "#14121c", "line": "#2a2838"}}


def figurante(nome: str, x: int, pid: str | None = None, **extra) -> dict:
    return {"kind": "actor", "id": pid or nome, "assetId": f"figurante_{nome}", "feetY": 320, "poses": [{"atSec": 0, "pose": "stand", "x": x}], **extra}


def predio(lights: dict, camera: list[dict] | None = None, paleta: str = "night", **extra) -> dict:
    """O prédio por andar. A janela dela fica no andar 4 (padrão); com `floors` sem o 4, ela fica apagada e sem
    silhueta, que é o que o caso de Grant pede (S35–S37)."""
    return stage([{"kind": "building", "id": "predio", "lights": lights, **extra}], paleta=paleta, camera=camera)


def sobe(t0: float, passo: float, z: int = 2) -> list[dict]:
    """A câmera sobe do térreo ao topo em degraus (andar 0, 2, 4, 6)."""
    return [zoom(z, f"predio.andar{a}", round(t0 + passo * k, 2)) for k, a in enumerate((0, 2, 4, 6))]


# --- Lotes -------------------------------------------------------------------------------------------------------


def abertura() -> tuple[list[dict], float]:
    """S01–S03: o escritório que apaga, o título e as duas velas."""
    r = Relogio(["S01", "S02", "S03"])
    t_turno, t_aceita, t_apagam, t_so = r.p("S01", 2), r.p("S01", 3), r.p("S01", 4), r.p("S01", 5)
    passo = round((t_so - t_apagam) / 5, 2)  # quatro saltos do relógio e seis luminárias no trecho "Quando as mesas apagam,"
    ordem = (0, 3, 5, 1, 4, 2)
    escritorio = stage(
        [{"kind": "office", "id": "sala", "lamps": [{"desk": d, "offAtSec": round(t_apagam + 0.2 + passo * 0.8 * k, 2)} for k, d in enumerate(ordem)]},
         {**RELOGIO, "time": "17:40", "times": [{"atSec": round(t_apagam + passo * (k + 0.5), 2), "time": h}
                                                for k, h in enumerate(("18:35", "19:30", "20:25", "21:20"))]},
         ela_sentada(), mesa_dela(),
         beto(offAtSec=t_apagam),  # sai no corte, no fim da frase do balão
         # P16 (opcional, S01.2): a pilha de pastas passa do lado do colega para a mesa dela.
         {"kind": "prop", "id": "pastas", "what": "folders", "x": 440, "y": 252, "atSec": t_turno,
          "moves": [{"atSec": round(t_turno + 0.6, 2), "x": 372, "y": 250}]},
         pode_deixar(round(t_aceita + 0.1, 2), t_apagam)],
        paleta="sun", paletteSteps=4, paletteStepSec=0.3)
    escritorio["palettes"] = [{"atSec": 0, "palette": "sun"}, {"atSec": round(t_apagam + 0.2, 2), "palette": "bluehour"},
                              {"atSec": round(t_apagam + 2.2 * passo, 2), "palette": "night"}]
    rosto = close_dela([{"atSec": 0, "expression": "tired"}], "night")
    # P17 (S02.1): o título SER BOM CUSTA CARO? sobre a mesa acesa, no palco (antes, num cartão à parte).
    vazio = stage([{"kind": "office", "dark": TODAS}, ela_sentada(), mesa_dela(),
                   {"kind": "prop", "id": "pastas", "what": "folders", "x": 372, "y": 250},  # as pastas da S01.2 continuam na mesa dela
                   {"kind": "text", "id": "titulo", "x": 300, "y": 120, "align": "center",
                    "items": [{"text": "SER BOM CUSTA CARO?", "marks": [{"atSec": 0, "state": "off"}, {"atSec": 0.9, "state": "on"}]}]}])
    t_dost, t_rosto, t_escreve = r.p("S03", 3), r.p("S03", 4), r.p("S03", 5)
    maquiavel = stage(mesa("renaissance", quem="maquiavel",
                           extras=[folha("carta", carimbo="1513", x=452, y=200, width=64, height=60, paragraphs=[2, 2], revealAtSec=0.3, revealSec=0.15)]))
    frase = perto(folha(titulo_="MAQUIAVEL: QUEM QUER SER BOM EM TUDO TEM DE SE ARRUINAR", width=220, paragraphs=[3, 3], revealAtSec=0.3, revealSec=0.15))

    def dostoievski(t0: float) -> dict:
        d = rel(t0)
        return stage(mesa("xix", quem="dostoievski",
                          poses=[{"atSec": 0, "pose": "sit", "x": 314}, {"atSec": d(t_escreve), "pose": "write", "x": 300}],
                          vela=[{"atSec": 0, "state": "flicker"}, {"atSec": d(t_escreve), "state": "lit"}],
                          extras=[folha("carta", titulo_="1867-1868", carta=True, x=452, y=196, width=70, height=70,
                                        paragraphs=[3], revealAtSec=d(t_escreve) + 0.2, revealSec=0.2)]),
                     camera=[zoom(1), zoom(2, "pensador.rosto", d(t_rosto)), zoom(1, at=d(t_escreve))])

    marcas = [
        ("s01-1-escritorio", 0.0, escritorio),
        ("s01-5-rosto", t_so, rosto, 1.6),
        ("s02-1-escritorio", r.ini["S02"], vazio),
        ("s03-1-maquiavel", r.ini["S03"], maquiavel),
        ("s03-2-frase", r.p("S03", 2), frase, 3.0),
        ("s03-3-dostoievski", t_dost, dostoievski),
    ]
    return fila(marcas, r.fim), r.fim


def bloco1() -> tuple[list[dict], float]:
    """S04–S12: Maquiavel (S04–S08) e Dostoiévski (S08–S12), as cartas, o primeiro herói, o cavaleiro."""
    ids = [f"S{n:02d}" for n in range(4, 13)]
    r = Relogio(ids)
    ini = r.ini
    s04_rosto = round((r.p("S04", 1) + r.p("S04", 2)) / 2, 2)
    preso = stage(mesa("renaissance", quem="maquiavel", pose="sit", vela=[{"atSec": 0, "state": "flicker"}],
                       poses=[{"atSec": 0, "pose": "sit", "x": 318}]), camera=[zoom(2, "pensador.rosto")])
    cansado = retrato("maquiavel_rosto", [{"atSec": 0, "expression": "tired"}])
    # S04.2: a carta fechada na mesa vazia, com o carimbo 1513 (sem linhas) e, P16 (opcional), o selo de cera.
    carta_1513 = stage(mesa("renaissance", extras=[folha("carta", carimbo="1513", carta=True, x=430, y=206, width=70, height=56, revealAtSec=BRANCA),
                                                  {"kind": "prop", "id": "selo", "what": "seal", "x": 430, "y": 218}]),
                       camera=[zoom(2, "carta")])
    principe_de_pe = stage(mesa("renaissance", extras=[tomo("O PRÍNCIPE", PRINCIPE_COR, [{"atSec": 0, "state": "closed"}], look="standing", x=420, y=232)]),
                           camera=[zoom(2, "livro")])
    # S05.2: Maquiavel escrevendo; a folha na mesa recebe as linhas depressa, a vela baixa. Limite: a mão não anda.
    pressa = stage(mesa("renaissance", quem="maquiavel", glow=90, vela=[{"atSec": 0, "state": "flicker"}],
                        extras=[folha("folha", x=430, y=206, width=60, height=56, revealAtSec=0.2, revealSec=0.1)]),
                   camera=[zoom(2, "folha")])
    dedicatoria = perto(folha(paragraphs=[1], revealAtSec=0.4, revealSec=0.3))
    # S05.4, P22: a janela pequena com a cidade apagada (Florença); uma luz acende longe. Ele olha para a frente, a vela
    # firma, o livro de pé. A janela entra antes da mesa, na parede.
    olha = stage(mesa("renaissance", quem="maquiavel", poses=[{"atSec": 0, "pose": "sit", "x": 318}],
                      vela=[{"atSec": 0, "state": "flicker"}, {"atSec": 0.8, "state": "lit"}],
                      extras=[tomo("O PRÍNCIPE", PRINCIPE_COR, [{"atSec": 0, "state": "closed"}], look="standing", x=470, y=232)]))
    olha["layers"].insert(1, {"kind": "night_window", "id": "janela", "x": 60, "y": 70, "lightAtSec": 1.4})
    abre = stage(mesa("renaissance", extras=[tomo("O PRÍNCIPE", PRINCIPE_COR, [{"atSec": 0, "state": "closed"}, {"atSec": 0.6, "state": "open"},
                                                                                {"atSec": 1.6, "state": "turning"}], x=300)]),
                 camera=[zoom(2, "livro")])
    t_arruinar = r.em("S06", "tem de se arruinar")
    frase_ini = r.p("S06", 2)
    p1 = "UM HOMEM QUE QUEIRA, EM TUDO, FAZER PROFISSÃO DE BOM"

    def frase(t0: float) -> dict:
        d = rel(t0)
        return perto(folha(titulo_=p1, width=220, paragraphs=[3, 3, 2], revealAtSec=0.3, revealSec=0.25),
                     folha("segunda", titulo_="TEM DE SE ARRUINAR", carimbo="TRADUÇÃO NOSSA", x=372, y=214, width=170, height=120,
                           paragraphs=[2, 2], atSec=d(t_arruinar)))  # P21 (S06.2): o selo TRADUÇÃO NOSSA

    volta = perto(folha(titulo_=p1, width=220, paragraphs=[3, 3, 3], revealAtSec=0.0, revealSec=0.12))
    aprender = perto(folha(titulo_=p1, width=220, paragraphs=[3, 3, 3]),
                     folha("segunda", titulo_="APRENDER A PODER NÃO SER BOM", x=372, y=214, width=170, height=120, paragraphs=[2, 2]))
    fechado = stage(mesa("renaissance", extras=[tomo("O PRÍNCIPE", PRINCIPE_COR, [{"atSec": 0, "state": "closed"}], x=300)]))
    xix = stage(mesa("xix", quem="dostoievski", extras=[folha("branca", x=452, y=206, width=60, height=56, revealAtSec=BRANCA)]))
    relance = stage(mesa("renaissance", extras=[tomo("O PRÍNCIPE", PRINCIPE_COR, [{"atSec": 0, "state": "closed"}], x=300)]))
    maikov = perto(folha(titulo_="A MÁIKOV", carta=True, revealAtSec=0.3, revealSec=0.15))
    t_mau = r.p("S10", 2)

    def silhueta(t0: float) -> dict:
        d = rel(t0)
        return stage([MESA_FUNDO, {"kind": "period_figure", "id": "heroi", "who": "man", "feetY": 320, "flip": True,
                                   "states": [{"atSec": 0, "x": 320, "pose": "stand", "light": "dark"},
                                              {"atSec": d(t_mau), "light": "dim"}, {"atSec": d(t_mau) + 1.4, "light": "dark"}]}],
                     camera=[zoom(2, "heroi")])

    bom = stage([MESA_FUNDO, {"kind": "light_circle", "id": "luz", "x": 320, "y": 322, "radius": 34, "dim": 0.3,
                              "floor": "#0e0b10", "color": "#f2e0b0", "atSec": 0.3},
                 {"kind": "actor", "id": "principe", "assetId": "principe", "feetY": 324, "poses": [{"atSec": 0, "pose": "stand", "x": 320}]}],
                camera=[zoom(2, "principe")])
    sobrinha = perto(folha(titulo_="À SOBRINHA", carta=True, revealAtSec=0.3, revealSec=0.15))
    t_ridiculo = r.p("S11", 3)

    def cavaleiro(t0: float) -> dict:
        d = rel(t0)
        return stage([*mesa("xix", x=440), {"kind": "figurine", "id": "cavaleiro", "who": "knight", "feetY": 328, "scale": 2, "shade": MESA_COR,
                                            "states": [{"atSec": 0, "action": "walk", "x": 30, "toX": 200}, {"atSec": 2.4, "action": "stand"},
                                                       {"atSec": d(t_ridiculo) + 0.3, "action": "stumble"},
                                                       {"atSec": d(t_ridiculo) + 1.0, "action": "stand"}],
                                            "fadeAtSec": d(t_ridiculo) + 1.6}])

    dois = stage([MESA_FUNDO, {"kind": "figurine", "id": "cavaleiro", "who": "knight", "feetY": 324, "scale": 4, "shade": MESA_COR,
                               "states": [{"atSec": 0, "action": "stand", "x": 200}]},
                  {"kind": "light_circle", "id": "luz", "x": 440, "y": 322, "radius": 34, "dim": 0.3, "floor": "#0e0b10", "color": "#f2e0b0", "steps": 1},
                  {"kind": "actor", "id": "principe", "assetId": "principe", "feetY": 324, "poses": [{"atSec": 0, "pose": "stand", "x": 440}]}])
    o_idiota = perto(folha(titulo_="O IDIOTA", revealAtSec=0.3, revealSec=0.15))
    marcas = [
        ("s04-1-maquiavel", 0.0, preso),
        ("s04-1-retrato", s04_rosto, cansado, 2.0),
        ("s04-2-carta", r.p("S04", 2), carta_1513),
        ("s05-1-livro", ini["S05"], principe_de_pe),
        ("s05-2-pressa", r.p("S05", 2), pressa),
        ("s05-3-dedicatoria", r.p("S05", 3), dedicatoria),
        ("s05-4-olha", r.p("S05", 4), olha),
        ("s06-1-abre", ini["S06"], abre),
        ("s06-2-frase", frase_ini, frase),
        ("s06-3-titulo", r.p("S06", 3), kw("S06", 3)),
        ("s07-1-pagina", ini["S07"], volta),
        ("s07-2-aprender", r.p("S07", 2), aprender),
        ("s07-3-titulo", r.p("S07", 3), kw("S07", 3)),
        ("s08-1-fechado", ini["S08"], fechado),
        ("s08-1-xix", round(ini["S08"] + 1.2, 2), xix),
        ("s08-2-relance", r.p("S08", 2), relance, 2.0),
        ("s09-1-maikov", ini["S09"], maikov),
        ("s09-2-data", r.p("S09", 2), titulo("1867-1868, Genebra")),  # o `stamp` da S09.2; hífen no lugar do meia-risca (sem glifo)
        ("s09-3-titulo", r.p("S09", 3), kw("S09", 3)),
        # S10.1–S10.2: desvio, sem o caderno e sem o risco por cima; a silhueta fica no palco da mesa.
        ("s10-1-silhueta", ini["S10"], silhueta),
        ("s10-3-principe", r.p("S10", 3), bom),
        ("s10-4-titulo", r.p("S10", 4), kw("S10", 4)),
        ("s11-1-sobrinha", ini["S11"], sobrinha),
        ("s11-2-cavaleiro", r.p("S11", 2), cavaleiro),
        ("s12-1-dois", ini["S12"], dois),
        ("s12-2-titulo", r.p("S12", 2), kw("S12", 2)),
        ("s12-3-o-idiota", r.p("S12", 3), o_idiota),
    ]
    return fila(marcas, r.fim), r.fim


def retomada() -> tuple[list[dict], float]:
    """S13–S16: o medo, a roleta (plano B), as parcelas, o livro que vira e os três retratos."""
    r = Relogio(["S13", "S14", "S15", "S16"])
    ini = r.ini
    # S13.1: a carta de março sobre a mesa, com a vela em flicker ao lado.
    # A carta à esquerda e a mesa à direita, com a luz da vela menor: a luz da vela clareia por cima de tudo, a folha também.
    marco = stage([*mesa("xix", vela=[{"atSec": 0, "state": "flicker"}], x=470, glow=80),
                   folha(titulo_="A MÁIKOV, MARÇO 1868", carta=True, x=150, y=170, width=150, revealAtSec=0.3, revealSec=0.15)])
    medo = retrato("dostoievski_rosto", [{"atSec": 0, "expression": "tired"}])
    aperto = stage(mesa("xix", vela=[{"atSec": 0, "state": "flicker"}]))
    imatura = perto(folha(paragraphs=[3, 2]))
    # P16 (S14.3): a roleta pequena gira ao lado da folha e para em degraus; câmera 2× na roleta. Fica na ponta da
    # mesa: em 430 ela cobria o tinteiro e a pena.
    roleta = stage(mesa("xix", vela=[{"atSec": 0, "state": "flicker"}],
                        extras=[{"kind": "roulette", "id": "roleta", "x": 462, "y": 240, "radius": 22, "spins": [{"atSec": 0.2, "spinSec": 1.8}]}]),
                   camera=[zoom(2, "roleta")])
    parcelas = perto(*[folha(f"parcela{k}", x=300 + 10 * k, y=172 + 4 * k, width=190, offAtSec=round(0.6 * (k + 1), 2)) for k in range(3)])
    parcelas["layers"].insert(1, folha("proxima", x=330, y=188, width=190, revealAtSec=BRANCA))  # a de baixo, sem linhas, fica
    treme = stage(mesa("xix", vela=[{"atSec": 0, "state": "flicker"}]), camera=[zoom(2, "mesa.vela")])
    # S16.1: o plano pede o livro "sem título à vista"; a capa vai lisa (ver aberto_fechado).
    vira = stage(mesa("xix", extras=[tomo(None, IDIOTA_COR, [{"atSec": 0, "state": "turning"}], x=300)]), camera=[zoom(2, "livro")])
    neve = stage([{"kind": "train_field", "train": {"atSec": 60}}], paleta="morning")
    neve["registers"] = [{"atSec": 0, "register": "world"}, {"atSec": 0.1, "register": "book"}]
    tres = stage([{"kind": "flat", "color": "#141018", "low": "#0e0b12"},
                  {"kind": "portrait", "assetId": "maquiavel_rosto", "x": 58,
                   "expressions": [{"atSec": 0, "expression": "neutral"}, {"atSec": 1.2, "expression": "thoughtful"}]},
                  {"kind": "portrait", "assetId": "protagonista_rosto", "x": 160, "expressions": [{"atSec": 0, "expression": "thoughtful"}]},
                  {"kind": "portrait", "assetId": "dostoievski_rosto", "x": 262, "expressions": [{"atSec": 0, "expression": "tired"}]}],
                 grade=[320, 180])
    marcas = [
        ("s13-1-carta", 0.0, marco),
        ("s13-2-retrato", r.p("S13", 2), medo),
        ("s13-3-titulo", r.p("S13", 3), kw("S13", 3)),
        ("s14-1-mesa", ini["S14"], aperto),
        ("s14-2-folha", r.p("S14", 2), imatura),
        ("s14-3-vela", r.p("S14", 3), roleta),
        ("s15-1-parcelas", ini["S15"], parcelas, 2.0),
        ("s15-2-vela", r.p("S15", 2), treme),
        ("s16-1-livro", ini["S16"], vira),
        ("s16-2-neve", r.p("S16", 2), neve),
        # O título da S16.4 (43 letras) leva ~3,1 s só para ser digitado e não pode passar para o lote seguinte (a
        # faixa nova entra no trem da S17.1): os retratos e o título entram ~0,6 s antes das âncoras.
        ("s16-3-retratos", round(r.p("S16", 3) - 0.6, 2), tres),
        ("s16-4-titulo", round(r.fim - 3.6, 2), kw("S16", 4), 3.6),
    ]
    return fila(marcas, r.fim), r.fim


def livro() -> tuple[list[dict], float]:
    """S17–S26: o romance no registro `book` (trem de manhã, salão à noite); a S18.1 volta à mesa (registro normal)."""
    ids = [f"S{n:02d}" for n in range(17, 27)]
    r = Relogio(ids)
    ini = r.ini
    trem = stage([{"kind": "train_field", "train": {"atSec": 0.2, "crossSec": 4.6, "cars": 3}}], paleta="morning", livro=True)
    vagao_ator = {"kind": "actor", "id": "principe", "assetId": "principe", "seatY": 300, "poses": [{"atSec": 0, "pose": "sit", "x": 440}]}

    def vagao(t0: float) -> dict:
        return stage([{"kind": "train_car", "speed": 6}, vagao_ator], paleta="morning", livro=True,
                     camera=[zoom(1), zoom(2, "principe", rel(t0)(r.p("S17", 3)))])

    # S17.4: desvio, sem a mala no colo (não existe na folha); a paisagem mais devagar.
    devagar = stage([{"kind": "train_car", "speed": 3}, vagao_ator], paleta="morning", livro=True)
    # S18.1: desvio, a chama não cresce (o `glow` é fixo); a vela passa de flicker a lit.
    ideal = stage(mesa("xix", quem="dostoievski", vela=[{"atSec": 0, "state": "flicker"}, {"atSec": 1.0, "state": "lit"}]))
    entra = stage([{"kind": "salon", "chair": {"x": 150}}, circulo(atSec=1.5),
                   principe([{"atSec": 0, "pose": "walk", "x": 230, "toX": 330}, {"atSec": 1.4, "pose": "stand", "x": 330}])],
                  livro=True)
    t_vira = r.p("S19", 2)

    def volta_se(t0: float) -> dict:
        d = rel(t0)
        a = d(t_vira)
        # S19.1, P17: o título O IDIOTA em bitmap no alto do salão, até as silhuetas virarem. S19.2: desvio, ele fica
        # `stand`, sem mãos abertas.
        return stage([{"kind": "salon", "chair": {"x": 150}}, circulo(steps=1),
                      {"kind": "text", "id": "titulo", "x": 320, "y": 24, "align": "center",
                       "items": [{"text": "O IDIOTA", "marks": [{"atSec": 0, "state": "off"}, {"atSec": 0.3, "state": "on"},
                                                               {"atSec": round(a, 2), "state": "off"}]}]},
                      gente("cartola", "man_hat", 120, [{"atSec": a, "pose": "turn"}], feet=318),
                      gente("rapaz", "youth", 220, [{"atSec": a + 0.4, "pose": "turn"}], feet=324),
                      gente("senhora", "woman", 540, [{"atSec": a + 0.8, "pose": "turn"}], flip=True, feet=318),
                      gente("senhor", "man", 440, [{"atSec": a + 1.2, "pose": "turn"}], flip=True, feet=324),
                      principe()], livro=True)

    t_idiota, t_tocados = r.p("S20", 2), r.p("S20", 3)

    def desprezo(t0: float) -> dict:
        d = rel(t0)
        a, b = d(t_idiota), d(t_tocados)
        perto_, longe = b + 0.6, b + 1.4  # o círculo chega a 120 (rapaz e senhor) e depois a 230 (os outros)
        return stage([{"kind": "salon", "chair": {"x": 150}},
                      circulo(steps=1, sizes=[{"atSec": round(b, 2), "radius": 50}, {"atSec": round(perto_, 2), "radius": 120},
                                              {"atSec": round(longe, 2), "radius": 230}]),
                      gente("cartola", "man_hat", 120, [{"atSec": 0, "pose": "turn"}, {"atSec": round(longe + 0.3, 2), "light": "lit"}], feet=318),
                      gente("rapaz", "youth", 220, [{"atSec": 0, "pose": "turn"}, {"atSec": round(perto_ + 0.3, 2), "light": "lit"}], feet=324),
                      gente("senhora", "woman", 540, [{"atSec": 0, "pose": "turn"}, {"atSec": round(longe + 0.3, 2), "light": "lit"}], flip=True, feet=318),
                      gente("senhor", "man", 440, [{"atSec": 0, "pose": "turn"}, {"atSec": round(perto_ + 0.3, 2), "light": "lit"}], flip=True, feet=324),
                      principe(),
                      balao("IDIOTA", "cartola", round(a, 2), round(b, 2)),
                      balao("IDIOTA", "senhora", round(a + 0.6, 2), round(b, 2)),
                      balao("IDIOTA", "rapaz", round(a + 1.2, 2), round(b, 2))], livro=True)

    t_engana = r.p("S21", 2)

    def inocencia(t0: float) -> dict:
        d = rel(t0)
        e = d(t_engana)
        # S21.2: desvio, sem a carta escondida (não há pose); o outro fica de costas para o príncipe.
        return stage([{"kind": "salon", "chair": {"x": 150}},
                      circulo(steps=1, sizes=[{"atSec": 0.5, "radius": 120}, {"atSec": round(e, 2), "radius": 140}]),
                      gente("rapaz", "youth", 230, [{"atSec": 0, "pose": "laugh"}, {"atSec": 1.1, "light": "lit"}], feet=324),
                      gente("outro", "man", 450, [{"atSec": round(e + 0.6, 2), "light": "lit"}], feet=324),
                      principe(), balao("HA", "rapaz", 0.2, round(e + 1.5, 2))], livro=True)

    t_meio, t_tapa = r.p("S22", 2), r.p("S22", 3)

    def irma(t0: float) -> dict:
        d = rel(t0)
        a, b = d(t_meio), d(t_tapa)
        # S22.3: o "!" sobre ele no corte; o homem já parado (sem gesto de bater). Desvio: a cabeça não gira (não há pose).
        return stage([{"kind": "salon", "chair": {"x": 60}},
                      circulo(atSec=2.0, radius=40, x=340),
                      {**circulo(atSec=round(a, 2), radius=40, x=460), "id": "luz_irma"},
                      gente("homem", "man", 220, feet=324),
                      gente("irma", "woman", 460, flip=True, feet=318),
                      principe([{"atSec": 0, "pose": "walk", "x": 700, "toX": 340}, {"atSec": 1.9, "pose": "stand", "x": 340}]),
                      balao("!", "principe", round(b, 2), round(b + 2.5, 2))], livro=True)

    t_falsa, t_pazes = r.p("S23", 2), r.p("S23", 3)

    def rapazes(t0: float) -> dict:
        d = rel(t0)
        a, b = d(t_falsa), d(t_pazes)
        chega = round(b + 1.0, 2)
        jovens = [("j1", 170, False), ("j2", 235, False), ("j3", 425, True), ("j4", 490, True)]
        # S23.2: desvio, a folha aparece e some, sem o X.
        return stage([{"kind": "salon", "chair": {"x": 60}},
                      circulo(steps=1, sizes=[{"atSec": round(b + 0.3, 2), "radius": 175}]),
                      *[gente(j, "youth", x, [{"atSec": 0.4, "pose": "reach"}] if j == "j3" else [], flip=f, feet=324)
                        for j, x, f in jovens],
                      *[{"kind": "period_figure", "id": f"{j}_luz", "who": "youth", "feetY": 324, **({"flip": True} if f else {}),
                         "states": [{"atSec": 0, "x": x, "pose": "stand", "light": "lit"}], "atSec": chega} for j, x, f in jovens],
                      principe([{"atSec": 0, "pose": "stand", "x": 330}, {"atSec": round(b, 2), "pose": "walk", "toX": 360},
                                {"atSec": round(b + 0.8, 2), "pose": "stand", "x": 360}]),
                      {"kind": "page", "id": "alegacao", "x": 330, "y": 200, "width": 44, "atSec": round(a, 2), "offAtSec": round(b, 2)}],
                     livro=True)

    # S24: a silhueta feminina à parte, em meia-luz, com o "!". Desvio: sem braços cruzados. O círculo não encolhe.
    furia = stage([{"kind": "salon", "chair": {"x": 60}}, circulo(steps=1, radius=175),
                   gente("aglaia", "woman", 570, [{"atSec": 0, "light": "dim", "pose": "turn"}], flip=True, feet=318),
                   principe(), balao("!", "aglaia", 0.3, 2.6)], livro=True)
    t_escolhe, t_critica = r.p("S25", 2), r.p("S25", 3)

    def dividido(t0: float) -> dict:
        d = rel(t0)
        a = d(t_escolhe)
        return stage([{"kind": "salon", "chair": {"x": 60}}, circulo(steps=1, radius=120),
                      gente("aglaia", "woman", 200, [{"atSec": round(a + 0.8, 2), "pose": "walk", "toX": -60, "flip": True}], feet=318),
                      gente("sofre", "woman", 470, [{"atSec": 0, "pose": "bow"}], flip=True, feet=318),
                      principe([{"atSec": 0, "pose": "stand", "x": 330}, {"atSec": round(a, 2), "pose": "walk", "toX": 410},
                                {"atSec": round(a + 1.2, 2), "pose": "stand", "x": 410}])], livro=True)

    def rompe(t0: float) -> dict:
        return stage([{"kind": "salon", "chair": {"x": 60}},
                      {**circulo(steps=1, radius=120, x=410), "sizes": [{"atSec": 1.0, "radius": 80}, {"atSec": 1.8, "radius": 45}]},
                      gente("cartola", "man_hat", 140, [{"atSec": 0, "pose": "turn"}, {"atSec": 0.6, "flip": True, "pose": "walk", "toX": 40},
                                                        {"atSec": 2.4, "pose": "stand"}], feet=318),
                      gente("senhor", "man", 250, [{"atSec": 0, "pose": "turn"}, {"atSec": 0.9, "flip": True, "pose": "walk", "toX": 150},
                                                   {"atSec": 2.6, "pose": "stand"}], feet=324),
                      gente("senhora", "woman", 580, [{"atSec": 0, "pose": "turn"}, {"atSec": 0.7, "flip": False, "pose": "walk", "toX": 640},
                                                      {"atSec": 2.4, "pose": "stand"}], flip=True, feet=318),
                      gente("sofre", "woman", 470, [{"atSec": 0, "pose": "bow"}], flip=True, feet=318),
                      principe(x=410)], livro=True)

    t_tragedia = r.p("S26", 2)

    def casamento(t0: float) -> dict:
        d = rel(t0)
        return stage([{"kind": "salon", "chair": {"x": 300}, "door": [{"atSec": 0, "state": "closed"}, {"atSec": 0.4, "state": "open"}],
                       "dimAtSec": d(t_tragedia) + 0.3},
                      gente("noiva", "woman", 430, [{"atSec": 0.6, "pose": "walk", "toX": 560}, {"atSec": 2.0, "pose": "stand"}], feet=318,
                            offAtSec=2.2),
                      gente("outro", "man", 380, [{"atSec": 0.8, "pose": "walk", "toX": 560}, {"atSec": 2.4, "pose": "stand"}], feet=324,
                            offAtSec=2.6)], livro=True)

    vazio = stage([{"kind": "salon", "chair": {"x": 300}, "dimAtSec": 0}, {"kind": "actor", "assetId": "principe_vazio", "id": "principe",
                                                                          "seatY": 300, "poses": [{"atSec": 0, "pose": "sit", "x": 330}]}], livro=True)
    t_volta = r.p("S26", 4)
    janela_vazia = round(r.fim - 1.6, 2)  # o trem volta e corta para a janela vazia no último segundo e meio
    volta = stage([{"kind": "train_field", "train": {"atSec": 0.1, "crossSec": 3.0, "dir": "left", "cars": 3}}], paleta="morning", livro=True)
    vagao_vazio = stage([{"kind": "train_car", "speed": 6}], paleta="morning", livro=True)
    marcas = [
        ("s17-1-trem", 0.0, trem),
        ("s17-2-vagao", r.p("S17", 2), vagao),
        ("s17-4-devagar", r.p("S17", 4), devagar),
        ("s18-1-mesa", ini["S18"], ideal),
        ("s18-2-salao", r.p("S18", 2), entra),
        ("s19-1-salao", ini["S19"], volta_se),
        ("s19-3-titulo", r.p("S19", 3), kw("S19", 3)),
        ("s20-1-salao", ini["S20"], desprezo),
        ("s21-1-salao", ini["S21"], inocencia),
        ("s21-3-titulo", r.p("S21", 3), kw("S21", 3)),
        ("s22-1-salao", ini["S22"], irma),
        ("s23-1-salao", ini["S23"], rapazes),
        ("s24-1-salao", ini["S24"], furia),
        ("s25-1-salao", ini["S25"], dividido),
        ("s25-3-salao", t_critica, rompe),
        ("s26-1-porta", ini["S26"], casamento),
        ("s26-3-vazio", r.p("S26", 3), vazio),
        ("s26-4-trem", t_volta, volta),
        ("s26-4-janela", max(janela_vazia, round(t_volta + 1.0, 2)), vagao_vazio),
    ]
    return fila(marcas, r.fim), r.fim


def painel() -> tuple[list[dict], float]:
    """S27–S39: a pesquisa no painel (balança, prédio por andar) e o caso de Grant sem figura (janelas)."""
    ids = [f"S{n:02d}" for n in range(27, 40)]
    r = Relogio(ids)
    ini = r.ini
    fecha_t = round((r.p("S27", 1) + r.p("S27", 2)) / 2 - r.ini["S27"], 2)
    fecha = stage(mesa("xix", extras=[*aberto_fechado(max(0.8, fecha_t))]),
                  livro=True, camera=[zoom(2, "mesa.tampo")])
    vazio = stage([PAINEL])  # S27.2: desvio, sem a régua; a linha do chão faz esse papel
    looks = [("a", {"top": "#6a7fa8"}), ("b", {"top": "#a8706a"}), ("c", {"top": "#7fa86a"})]

    def grupos(at_grupo: float = 0.6) -> list[dict]:
        out = []
        for g, cx in enumerate((170, 320, 470)):
            for k, dx in enumerate((-26, 0, 26)):
                look, cores = looks[(g + k) % 3]
                out.append({"kind": "person", "id": f"p{g}{k}", "look": look, "x": cx + dx, "feet": 318, "colors": cores,
                            **({"atSec": round(at_grupo * g, 2)} if at_grupo else {})})
        return out

    # S28.1: desvio, pessoas no lugar das pilhas de fichas; a quantidade de bonecos não representa número.
    bases = stage([PAINEL, *grupos()])
    # S28.2: plano B do próprio plano (`headline`), e não o `number`: com `from` igual ao valor, o hodômetro do kit mostra
    # dígitos errados na primeira metade da rolagem (o defeito visto no episódio 1, F66 lá).
    quinhentos = titulo("500 a 2.000", "2.000")
    # S28.3–S29.1, P16 (opcional): a moeda ao lado de um boneco só (câmera 3×) e, na S29.1, a seta curta para baixo
    # ao lado da moeda. Desvio: sem a linha entre a pessoa e a moeda (não há peça de linha).
    moeda = {"kind": "prop", "id": "moeda", "what": "coin", "x": 362, "y": 300, "atSec": 0.4}
    um = stage([PAINEL, *grupos(0), moeda], camera=[zoom(3, "p11")])
    um_parado = stage([PAINEL, *grupos(0), {**moeda, "atSec": 0}, {"kind": "prop", "id": "seta", "what": "arrow", "dir": "down", "x": 388, "y": 300, "atSec": 0.4}],
                      camera=[zoom(3, "p11")])
    ponto = stage(mesa("renaissance", vela=[{"atSec": 0, "state": "flicker"}, {"atSec": 0.3, "state": "lit"}, {"atSec": 1.3, "state": "flicker"}]))
    t_menos = r.p("S30", 2)

    def candidatos(t0: float) -> dict:
        d = rel(t0)
        # P20 (S30.2): um degrau baixo sobe sob o Caio, que fica um degrau acima (o mesmo Caio, trocado no corte, com os
        # pés no tampo); a Ana continua no chão. Sem número e sem seta.
        m = d(t_menos)
        return stage([PAINEL, figurante("ana", 260),
                      {"kind": "step", "id": "degrau", "x": 400, "y": 298, "width": 70, "color": "#2a2838", "atSec": m},
                      figurante("caio", 400, offAtSec=m), figurante("caio", 400, pid="caio_alto", feetY=298, atSec=round(m + 0.45, 2)),
                      {"kind": "page", "id": "ficha_ana", "x": 205, "y": 250, "width": 40, "paragraphs": [3]},
                      {"kind": "page", "id": "ficha_caio", "x": 455, "y": 250, "width": 40, "paragraphs": [3]}])

    # P17 (S31.1): a lista do traço em bitmap (as seis palavras da claim F10 da S31); em "altruísmo", só ALTRUÍSMO e
    # COMPLACÊNCIA ficam acesas, as outras vão para a meia-luz.
    t_altru = r.em("S31", "altruísmo")

    def traco(t0: float) -> dict:
        a = rel(t0)(t_altru)
        palavras = ("CONFIANÇA", "FRANQUEZA", "ALTRUÍSMO", "COMPLACÊNCIA", "MODÉSTIA", "TERNURA")
        return stage([PAINEL, {"kind": "text", "id": "traco", "x": 320, "y": 70, "align": "center",
                               "items": [{"text": w} if w in ("ALTRUÍSMO", "COMPLACÊNCIA") else
                                         {"text": w, "marks": [{"atSec": round(a, 2), "state": "dim"}]} for w in palavras]}])

    def balanca(estados: list[dict], luzes: list[float] | None = None) -> dict:
        b = {"kind": "balance", "id": "balanca", "x": 320, "y": 320, "left": {"coins": 6}, "right": {"figure": True}, "states": estados}
        if luzes:
            b["lights"] = [{"atSec": round(t, 2), "pan": "right"} for t in luzes]
        return stage([PAINEL, b])

    nivelada = balanca([{"atSec": 0, "tilt": "level"}, {"atSec": 0, "tilt": "level"}])
    cede = balanca([{"atSec": 0, "tilt": "level"}, {"atSec": 0, "tilt": "level"}, {"atSec": 0.6, "tilt": "right"}])
    t_satisf, t_lacos, t_estresse = r.em("S32", "satisfação"), r.em("S32", "laços"), r.em("S32", "menos estresse")

    def outra_medida(t0: float) -> dict:
        d = rel(t0)
        # P18 (S32.3–S32.4): uma luz acende no prato da figura em cada palavra (satisfação, laços, estresse); a balança
        # não se mexe e as moedas ficam onde estão.
        return balanca([{"atSec": 0, "tilt": "right"}, {"atSec": 0, "tilt": "right"}, {"atSec": 0.4, "tilt": "level"}],
                       [d(t_satisf), d(t_lacos), d(t_estresse)])

    apagado = predio({"floors": []})
    grant = titulo("Adam Grant, psicólogo organizacional", "Adam Grant")  # o cartão do plano S33.1
    t_toma, t_troca = r.em("S33", "quem toma"), r.em("S33", "quem troca")

    def estilos(t0: float) -> dict:
        d = rel(t0)
        # S33.2: desvio, sem os gestos (mão aberta, fechada, trocando), que não existem; a voz diz quem é quem.
        return stage([PAINEL, figurante("ana", 220, atSec=0.2), figurante("caio", 320, atSec=d(t_toma)), figurante("duda", 420, atSec=d(t_troca))])

    t_pontas = r.p("S34", 2)

    def sobe34(t0: float) -> dict:
        d = rel(t0)
        passo = round(max(0.4, (d(t_pontas) - 0.2) / 4), 2)
        return predio({"floors": []}, camera=sobe(0.0, passo))

    pontas = predio({"floors": [0, 6]})
    metade = stage(mesa("renaissance", glow=70, vela=[{"atSec": 0, "state": "flicker"}]))
    t_colega, t_sai = r.p("S35", 2), r.p("S35", 3)

    def consultor(t0: float) -> dict:
        d = rel(t0)
        # PLANO B: P23 (recomendado no plano). S35: sem silhueta na janela, mesmo com heroShape/heroFloor 0 no kit: o consultor é o térreo aceso, o colega o andar 1.
        return predio({"floors": [0, 6], "floorMarks": [{"atSec": d(t_colega) + 0.3, "floor": 1, "state": "on"},
                                                         {"atSec": d(t_sai) + 0.5, "floor": 1, "state": "off"}]},
                      camera=[zoom(3, "predio.andar0")])

    t_leva = r.p("S36", 2)

    def volta(t0: float) -> dict:
        d = rel(t0)
        return predio({"floors": [0, 6], "floorMarks": [{"atSec": 0.3, "floor": 1, "state": "on"}, {"atSec": d(t_leva) + 0.4, "floor": 0, "state": "dim"}]},
                      camera=[zoom(3, "predio.andar0")])

    t_receita = r.p("S37", 2)

    def topo(t0: float) -> dict:
        d = rel(t0)
        a = d(t_receita)
        passo = round(max(0.3, (a - 0.6) / 4), 2)
        return predio({"floors": [0, 1], "floorMarks": [{"atSec": 0, "floor": 0, "state": "dim"}, {"atSec": 0.3, "floor": 1, "state": "off"},
                                                         {"atSec": round(a + 0.4, 2), "floor": 6, "state": "on"}]},
                      camera=[zoom(3, "predio.andar0"), *sobe(0.5, passo), zoom(1, at=a)])

    t_risco = r.p("S38", 2)

    def esgota(t0: float) -> dict:
        d = rel(t0)
        a = d(t_risco)
        falha = [{"atSec": round(a + 0.4 * k, 2), "floor": 0, "state": ("off", "dim")[k % 2]} for k in range(6)]
        return predio({"floors": [0, 6], "floorMarks": [{"atSec": 0.5, "floor": 0, "state": "dim"}, *falha]},
                      camera=[zoom(2, "predio.andar0")])

    # S38.4: desvio, a "segunda silhueta" é uma figurante com rosto (não é pessoa real), num círculo que não muda.
    cuida = stage([PAINEL, {"kind": "light_circle", "id": "luz", "x": 320, "y": 318, "radius": 46, "dim": 0.45, "floor": "#14121c",
                            "color": "#f2e0b0", "steps": 1},
                   figurante("duda", 320)])
    # S39.1: desvio, sem o círculo em volta da janela (o círculo é de chão); o térreo se firma.
    firma = predio({"floors": [0, 6], "floorMarks": [{"atSec": 0, "floor": 0, "state": "dim"}, {"atSec": 0.5, "floor": 0, "state": "on"}]},
                   camera=[zoom(2, "predio.andar0")])

    def disponivel(t0: float, fim_cena: float) -> dict:
        n = max(3, int((fim_cena - t0 - 0.2) / 0.4))
        nomes, xs = ("ana", "caio", "duda"), (250, 395, 300)
        gente_ = [figurante(nomes[k % 3], xs[k % 3], pid=f"f{k}", atSec=round(0.2 + 0.4 * k, 2), offAtSec=round(0.2 + 0.4 * k + 0.6, 2))
                  for k in range(n)]
        return stage([PAINEL, {"kind": "door", "id": "porta", "x": 320, "y": 320, "height": 150, "shade": PAINEL_COR,
                               "states": [{"atSec": 0, "state": "ajar"}, {"atSec": 0, "state": "ajar"}], "beamTo": {"x": 300, "y": 340}},
                      *gente_])

    marcas = [
        ("s27-1-livro", 0.0, fecha),
        ("s27-2-painel", r.p("S27", 2), vazio),
        ("s28-1-bases", ini["S28"], bases),
        ("s28-2-numero", r.p("S28", 2), quinhentos),
        ("s28-3-um", r.p("S28", 3), um),
        ("s29-1-um", ini["S29"], um_parado),
        ("s29-2-titulo", r.p("S29", 2), kw("S29", 2)),
        ("s29-3-vela", r.p("S29", 3), ponto, 1.5),
        ("s30-1-candidatos", ini["S30"], candidatos),
        ("s31-1-traco", ini["S31"], traco),
        ("s31-2-balanca", r.p("S31", 2), nivelada),
        ("s31-3-titulo", r.p("S31", 3), kw("S31", 3)),
        ("s31-4-balanca", r.p("S31", 4), cede),
        ("s32-1-balanca", ini["S32"], outra_medida),
        ("s33-1-predio", ini["S33"], apagado, 1.5),
        ("s33-1-grant", round(ini["S33"] + 1.5, 2), grant),
        ("s33-2-estilos", r.p("S33", 2), estilos),
        ("s34-1-sobe", ini["S34"], sobe34),
        ("s34-2-pontas", t_pontas, pontas),
        ("s34-3-titulo", r.p("S34", 3), kw("S34", 3)),
        ("s34-4-vela", r.p("S34", 4), metade),
        ("s35-1-consultor", ini["S35"], consultor),
        ("s36-1-volta", ini["S36"], volta),
        ("s37-1-topo", ini["S37"], topo),
        ("s37-3-titulo", r.p("S37", 3), kw("S37", 3)),
        ("s38-1-esgota", ini["S38"], esgota),
        ("s38-3-titulo", r.p("S38", 3), kw("S38", 3)),
        ("s38-4-cuida", r.p("S38", 4), cuida),
        ("s39-1-firma", ini["S39"], firma),
        ("s39-2-titulo", r.p("S39", 2), kw("S39", 2)),
        ("s39-3-porta", r.p("S39", 3), lambda t0: disponivel(t0, r.fim)),
    ]
    return fila(marcas, r.fim), r.fim


def virada() -> tuple[list[dict], float]:
    """S40–S46: o mesmo pedido, o close, o salão de novo; as frases do dono (S41, S42, S46) em silêncio e sem texto."""
    ids = [f"S{n:02d}" for n in range(40, 47)]
    r = Relogio(ids)
    ini = r.ini
    pedido = stage([{"kind": "office", "id": "sala"}, {**RELOGIO, "time": "17:40"}, ela_sentada(), mesa_dela(), beto(), pode_deixar(0.3, 60)],
                   paleta="sun")
    pedido["layers"][-1].pop("offAtSec")
    pensa = close_dela([{"atSec": 0, "expression": "thoughtful"}], "sun")
    t_mulher = r.p("S40", 4)

    def lembra(t0: float) -> dict:
        d = rel(t0)
        jovens = [("j1", 170, False), ("j2", 235, False), ("j3", 425, True), ("j4", 490, True)]
        chega = 1.2
        return stage([{"kind": "salon", "chair": {"x": 60}},
                      circulo(steps=1, sizes=[{"atSec": 0.4, "radius": 120}, {"atSec": 0.9, "radius": 175}]),
                      *[gente(j, "youth", x, [{"atSec": chega, "light": "lit"}], flip=f, feet=324) for j, x, f in jovens],
                      gente("aglaia", "woman", 590, [{"atSec": 0, "light": "dim", "pose": "turn"}], flip=True, feet=318, atSec=d(t_mulher)),
                      principe()], livro=True)

    t_mal = r.p("S41", 3)

    def leitura(t0: float) -> dict:
        d = rel(t0)
        # P19 (S41.3): o balão vazio sobe ao lado dela, fica ~1 s e some; o retrato segue pensativo.
        cena = close_dela([{"atSec": 0, "expression": "thoughtful"}], "sun")
        cena["layers"].append({"kind": "balloon", "id": "vazio", "text": "", "x": 40, "y": 32,
                               "atSec": round(d(t_mal) + 0.2, 2), "offAtSec": round(d(t_mal) + 1.3, 2)})
        return cena

    # S42 (frase do dono): a mesa do XIX SEM Dostoiévski; a vela acende do fiapo de fumaça e firma; folha em branco.
    biblico = stage(mesa("xix", vela=[{"atSec": 0, "state": "out"}, {"atSec": 1.0, "state": "lit"}],
                         extras=[folha("branca", x=372, y=212, width=40, height=36, revealAtSec=BRANCA)]),
                    camera=[zoom(3, "mesa.vela")])
    t_verso = r.p("S43", 2)

    def mateus(t0: float) -> dict:
        d = rel(t0)
        v = d(t_verso)
        # S43: a folha de perto (desvio: o título de 54 letras não se lê com a câmera 2× numa folha da mesa).
        # P21 (S43.2): o verso e, no carimbo, a atribuição do roteiro (Mateus 5, Tradução Brasileira).
        return perto(folha("linhas", width=230, paragraphs=[4, 4], revealAtSec=0.4, revealSec=0.3, offAtSec=v),
                     folha("verso", titulo_="AMAI OS VOSSOS INIMIGOS E ORAI PELOS QUE VOS PERSEGUEM", carimbo="MATEUS 5, TRADUÇÃO BRASILEIRA",
                           width=230, paragraphs=[4, 4], atSec=v))

    sobrinha_mesa = stage(mesa("xix", quem="dostoievski"))
    # S44.2: o círculo de luz atrás da carta (o círculo pinta o chão: por cima, cobriria a folha) cresce em degraus.
    luz_carta = stage([MESA_FUNDO, {"kind": "light_circle", "id": "luz", "x": 320, "y": 300, "radius": 60, "dim": 0.5, "floor": "#0e0b10",
                                    "color": "#f2b060", "atSec": 0.2, "sizes": [{"atSec": 1.2, "radius": 140}, {"atSec": 2.4, "radius": 230}]},
                       folha(titulo_="À SOBRINHA", carta=True, y=170, width=180, paragraphs=[3, 4, 3])])
    cansado = retrato("dostoievski_rosto", [{"atSec": 0, "expression": "tired"}])
    fecha = stage(mesa("xix", extras=[*aberto_fechado(1.2)]),
                  camera=[zoom(2, "mesa.tampo")])
    # P15 (S45.3): os olhos fechados, parados.
    fechados = retrato("dostoievski_rosto", [{"atSec": 0, "expression": "closed"}])
    t_eeu = round(ini["S46"] - 0.9, 2)  # "E eu?" é o fim da S45 (o segundo exato sai do Whisper na montagem)

    def favorito(t0: float) -> dict:
        d = rel(t0)
        # S45.5: a vela apaga em "E eu?" (o último segundo da cena). Desvio: a luz do escritório vem no corte.
        return stage(mesa("xix", vela=[{"atSec": 0, "state": "lit"}, {"atSec": d(t_eeu), "state": "out"}],
                          extras=[tomo("O IDIOTA", IDIOTA_COR, [{"atSec": 0, "state": "closed"}], x=300)]))

    t_firma = round(r.fim - 1.0, 2)

    def confissao(t0: float) -> dict:
        d = rel(t0)
        # S46 (frase do dono): a luz da tela oscila e para ~1 s antes do fim (um segundo retrato, sem `phone`).
        cena = close_dela([{"atSec": 0, "expression": "neutral"}], "night", offAtSec=d(t_firma))
        cena["layers"].append({"kind": "portrait", "id": "ela_firme", "assetId": "protagonista_rosto",
                               "expressions": [{"atSec": 0, "expression": "neutral"}], "atSec": d(t_firma)})
        return cena

    marcas = [
        ("s40-1-pedido", 0.0, pedido),
        ("s40-2-rosto", r.p("S40", 2), pensa),
        ("s40-3-salao", r.p("S40", 3), lembra),
        ("s41-1-rosto", ini["S41"], leitura),
        ("s42-1-vela", ini["S42"], biblico),
        ("s43-1-mateus", ini["S43"], mateus),
        ("s44-1-mesa", ini["S44"], sobrinha_mesa),
        ("s44-2-carta", r.p("S44", 2), luz_carta),
        ("s44-3-titulo", r.p("S44", 3), kw("S44", 3)),
        ("s45-1-retrato", ini["S45"], cansado),
        ("s45-2-fecha", r.p("S45", 2), fecha),
        ("s45-3-retrato", r.p("S45", 3), fechados),
        ("s45-4-titulo", r.p("S45", 4), kw("S45", 4)),
        ("s45-5-vela", r.p("S45", 5), favorito),
        ("s46-1-rosto", ini["S46"], confissao),
    ]
    return fila(marcas, r.fim), r.fim


def fecho() -> tuple[list[dict], float]:
    """S47–S52 e a cauda: o livro abre, o preço do príncipe encosta no dela, o prédio, o livro na mesa dela, a manhã e
    a tela final (a janela dela no andar 4, entre as duas pontas acesas)."""
    ids = [f"S{n:02d}" for n in range(47, 53)]
    r = Relogio(ids)
    ini = r.ini
    cauda = json.loads((EP / "music.json").read_text(encoding="utf-8")).get("end_tail_ms", 0) / 1000
    fim = round(r.fim + cauda, 3)
    abre = stage(mesa("xix", extras=[tomo("O IDIOTA", IDIOTA_COR, [{"atSec": 0, "state": "closed"}, {"atSec": 0.5, "state": "open"}], x=300)]),
                 camera=[zoom(2, "livro")])
    janela = {"kind": "actor", "id": "principe", "assetId": "principe", "seatY": 300, "poses": [{"atSec": 0, "pose": "sit", "x": 440}]}
    trem = stage([{"kind": "train_car", "speed": 6}, janela], paleta="morning", livro=True)
    vazia = stage([{"kind": "train_car", "speed": 6}], paleta="morning", livro=True)
    # PLANO B: P24 (recomendado no plano). S48.2: corte casado, sem o registerSplit do kit: ela em pé junto da janela grande, perto do lugar do príncipe no vagão.
    ela_janela = stage([{"kind": "office", "dark": TODAS}, {"kind": "actor", "id": "prota", "assetId": "protagonista", "feetY": 330,
                                                            "poses": [{"atSec": 0, "pose": "stand", "x": 400}]}])
    t_tocados = r.p("S48", 4)

    def salao(t0: float) -> dict:
        d = rel(t0)
        b = d(t_tocados)
        perto_, longe = b + 0.5, b + 1.2
        return stage([{"kind": "salon", "chair": {"x": 150}},
                      circulo(steps=1, sizes=[{"atSec": round(b, 2), "radius": 50}, {"atSec": round(perto_, 2), "radius": 120},
                                              {"atSec": round(longe, 2), "radius": 230}]),
                      gente("cartola", "man_hat", 120, [{"atSec": 0, "pose": "turn"}, {"atSec": round(longe + 0.3, 2), "light": "lit"}], feet=318),
                      gente("rapaz", "youth", 220, [{"atSec": 0, "pose": "turn"}, {"atSec": round(perto_ + 0.3, 2), "light": "lit"}], feet=324),
                      gente("senhora", "woman", 540, [{"atSec": 0, "pose": "turn"}, {"atSec": round(longe + 0.3, 2), "light": "lit"}], flip=True, feet=318),
                      gente("senhor", "man", 440, [{"atSec": 0, "pose": "turn"}, {"atSec": round(perto_ + 0.3, 2), "light": "lit"}], flip=True, feet=324),
                      principe(),
                      balao("IDIOTA", "cartola", 0.2, round(b, 2)), balao("IDIOTA", "senhora", 0.8, round(b, 2)),
                      balao("IDIOTA", "rapaz", 1.4, round(b, 2))], livro=True)

    sozinha = stage([{"kind": "office", "dark": TODAS}, ela_sentada(), mesa_dela()])
    t_nem, t_quando, t_melhora = r.p("S50", 2), r.p("S50", 3), r.p("S50", 4)

    def grant(t0: float) -> dict:
        d = rel(t0)
        return predio({"floors": [0], "floorMarks": [{"atSec": d(t_nem) + 0.2, "floor": 6, "state": "dim"},
                                                      {"atSec": d(t_quando) + 0.5, "floor": 6, "state": "on"},
                                                      {"atSec": d(t_melhora) + 0.4, "floor": 5, "state": "on"}]},
                      camera=[zoom(2, "predio.andar0"), zoom(1, at=d(t_nem)), zoom(2, "predio.andar6", d(t_quando))])

    t_apaga = 1.8

    def livro_xix(t0: float) -> dict:
        return stage(mesa("xix", vela=[{"atSec": 0, "state": "lit"}, {"atSec": t_apaga, "state": "out"}],
                          extras=[tomo("O IDIOTA", IDIOTA_COR, [{"atSec": 0, "state": "closed"}], look="standing", x=400, y=232)]))

    # S51.2–S51.3: o mesmo livro na mesa dela (a prova `livro-escritorio`), o escritório escuro, a luminária acesa.
    livro_dela = stage([{"kind": "office", "dark": TODAS}, {"kind": "desk", "id": "mesa", "x": 360, "y": 250, "width": 300},
                        {"kind": "tome", "id": "livro", "x": 262, "y": 254, "look": "lying", "width": 64, "height": 90, "title": "O IDIOTA",
                         "color": IDIOTA_COR, "states": [{"atSec": 0, "state": "closed"}]}], camera=[zoom(2, "mesa")])
    manha = stage([{"kind": "office", "dark": TODAS}, ela_sentada(), mesa_dela(),
                   {"kind": "tome", "id": "livro", "x": 214, "y": 254, "look": "lying", "width": 64, "height": 90, "title": "O IDIOTA",
                    "color": IDIOTA_COR, "states": [{"atSec": 0, "state": "closed"}]}], paleta="morning")

    def tela_final(t0: float) -> dict:
        # A janela dela (andar 4) acesa e com a silhueta em pé: o andar 4 em meia-luz (com `floors` sem o 4, a janela
        # dela apagaria). Luz da manhã em 8 degraus longos, que cobrem a cauda.
        return {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": "dawn"}, {"atSec": 1.0, "palette": "morning"}],
                "paletteSteps": 8, "paletteStepSec": 1.5,
                "camera": [zoom(3, "predio.janela"), zoom(2, "predio.janela", 0.4), zoom(1, at=0.8)],
                "layers": [{"kind": "building", "id": "predio", "placement": 0.28, "hero": "window", "clouds": True,
                            "lights": {"floors": [0, 6], "floorMarks": [{"atSec": 0, "floor": 4, "state": "dim"}]}},
                           {"kind": "sun", "x": 0.07, "y": 0.2, "radius": 0.09, "riseAtSec": 0.2, "riseSec": 2},
                           {"kind": "slot", "x": 0.5, "y": 0.13, "size": 0.44, "atSec": 0.1}]}

    marcas = [
        ("s47-1-abre", 0.0, abre),
        ("s48-1-trem", ini["S48"], trem),
        ("s48-2-janela", r.p("S48", 2), vazia, 1.2),
        ("s48-2-ela", round(r.p("S48", 2) + 1.2, 2), ela_janela),
        ("s48-3-salao", r.p("S48", 3), salao),
        ("s49-1-mesa", ini["S49"], sozinha),
        ("s49-2-titulo", r.p("S49", 2), kw("S49", 2)),
        ("s50-1-predio", ini["S50"], grant),
        ("s51-1-livro", ini["S51"], livro_xix, 2.4),
        ("s51-2-mesa-dela", r.p("S51", 2), livro_dela),
        ("s52-1-manha", ini["S52"], manha),
        ("s52-2-titulo", r.p("S52", 2), kw("S52", 2)),
        ("s52-3-tela-final", r.p("S52", 3), tela_final),
    ]
    return em_quadros(fila(marcas, fim), fim), fim


LOTES = {"abertura": abertura, "bloco1": bloco1, "retomada": retomada, "livro": livro, "painel": painel, "virada": virada, "fecho": fecho}
# Títulos longos (até 50 letras) cabem em até 3 linhas com a letra pequena; a abertura fica no tamanho padrão.
ESTILO = {lote: {"styleOverrides": {"size": "small"}} for lote in LOTES if lote != "abertura"}


def montar(lote: str) -> None:
    cenas, fim = LOTES[lote]()
    if lote != "fecho":
        cenas = em_quadros(cenas, fim)
    out = EP / "kit" / "lotes" / lote
    out.mkdir(parents=True, exist_ok=True)
    content = {"version": 2, "format": "landscape-hd", "fps": 30, "style": "pixel-art", "assets": ASSETS, **ESTILO.get(lote, {}), "scenes": cenas}
    (out / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    t, linhas = 0.0, []
    for c in cenas:
        linhas.append(f"{t:7.2f}s  {c['id']}  ({c['durationSec']:.2f} s)")
        t += c["durationSec"]
    linhas.append(f"total {t:.2f} s (voz {fim:.2f} s)")
    (out / "planos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"== {lote}: {len(cenas)} cenas do kit, {t:.2f} s")


def main() -> None:
    alvo = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for lote in (LOTES if alvo == "todos" else [alvo]):
        montar(lote)


if __name__ == "__main__":
    main()
